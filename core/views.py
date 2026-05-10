from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from .models import User, Photo, Comment, Rating
from .forms import LoginForm, ConsumerRegisterForm, PhotoUploadForm, CommentForm, SearchForm
from .storage import upload_to_azure


def index(request):
    if request.user.is_authenticated:
        if request.user.is_creator():
            return redirect('creator_dashboard')
        return redirect('consumer_dashboard')
    photos = Photo.objects.filter(is_public=True).select_related('creator')[:12]
    return render(request, 'core/index.html', {'photos': photos})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        next_url = request.GET.get('next')
        if next_url:
            return redirect(next_url)
        if user.is_creator():
            return redirect('creator_dashboard')
        return redirect('consumer_dashboard')
    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    form = ConsumerRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Welcome to PhotoShare, {user.username}!')
        return redirect('consumer_dashboard')
    return render(request, 'core/register.html', {'form': form})


@login_required
def creator_dashboard(request):
    if not request.user.is_creator():
        messages.error(request, 'Access denied. Creator accounts only.')
        return redirect('consumer_dashboard')

    form = PhotoUploadForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        photo = form.save(commit=False)
        photo.creator = request.user

        # Try Azure upload
        image_file = request.FILES.get('image')
        if image_file:
            azure_url = upload_to_azure(image_file)
            if azure_url:
                photo.azure_blob_url = azure_url

        photo.save()
        messages.success(request, f'"{photo.title}" uploaded successfully!')
        return redirect('creator_dashboard')

    photos = request.user.photos.all()
    paginator = Paginator(photos, 12)
    page = request.GET.get('page', 1)
    photos_page = paginator.get_page(page)

    stats = {
        'total_photos': photos.count(),
        'total_views': sum(p.view_count for p in photos),
        'total_comments': Comment.objects.filter(photo__creator=request.user).count(),
        'avg_rating': photos.aggregate(avg=Avg('ratings__value'))['avg'] or 0,
    }

    return render(request, 'core/creator_dashboard.html', {
        'form': form,
        'photos': photos_page,
        'stats': stats,
    })


@login_required
def consumer_dashboard(request):
    form = SearchForm(request.GET or None)
    photos = Photo.objects.filter(is_public=True).select_related('creator')

    q = request.GET.get('q', '').strip()
    location = request.GET.get('location', '').strip()
    sort = request.GET.get('sort', 'newest')

    if q:
        photos = photos.filter(
            Q(title__icontains=q) |
            Q(caption__icontains=q) |
            Q(tags__icontains=q) |
            Q(location__icontains=q) |
            Q(people_present__icontains=q) |
            Q(creator__username__icontains=q)
        )
    if location:
        photos = photos.filter(location__icontains=location)

    if sort == 'oldest':
        photos = photos.order_by('created_at')
    elif sort == 'top_rated':
        photos = photos.annotate(avg_r=Avg('ratings__value')).order_by('-avg_r')
    elif sort == 'most_viewed':
        photos = photos.order_by('-view_count')
    else:
        photos = photos.order_by('-created_at')

    paginator = Paginator(photos, 12)
    page = request.GET.get('page', 1)
    photos_page = paginator.get_page(page)

    return render(request, 'core/consumer_dashboard.html', {
        'form': form,
        'photos': photos_page,
        'query': q,
        'total': photos.count(),
    })


@login_required
def photo_detail(request, pk):
    photo = get_object_or_404(Photo, pk=pk)
    if not photo.is_public and photo.creator != request.user:
        messages.error(request, 'This photo is private.')
        return redirect('consumer_dashboard')

    photo.view_count += 1
    photo.save(update_fields=['view_count'])

    comment_form = CommentForm()
    user_rating = None
    if request.user.is_authenticated:
        try:
            user_rating = Rating.objects.get(photo=photo, user=request.user).value
        except Rating.DoesNotExist:
            pass

    comments = photo.comments.select_related('author').all()

    return render(request, 'core/photo_detail.html', {
        'photo': photo,
        'comment_form': comment_form,
        'comments': comments,
        'user_rating': user_rating,
    })


@login_required
@require_POST
def add_comment(request, pk):
    photo = get_object_or_404(Photo, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.photo = photo
        comment.author = request.user
        comment.save()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'comment': {
                    'author': comment.author.username,
                    'text': comment.text,
                    'created_at': comment.created_at.strftime('%b %d, %Y'),
                }
            })
        messages.success(request, 'Comment added!')
    return redirect('photo_detail', pk=pk)


@login_required
@require_POST
def rate_photo(request, pk):
    photo = get_object_or_404(Photo, pk=pk)
    value = int(request.POST.get('value', 0))
    if 1 <= value <= 5:
        rating, created = Rating.objects.update_or_create(
            photo=photo, user=request.user,
            defaults={'value': value}
        )
        return JsonResponse({
            'success': True,
            'avg': photo.average_rating(),
            'count': photo.rating_count(),
        })
    return JsonResponse({'success': False}, status=400)


def search_photos(request):
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse({'results': []})

    photos = Photo.objects.filter(
        is_public=True
    ).filter(
        Q(title__icontains=q) |
        Q(caption__icontains=q) |
        Q(tags__icontains=q) |
        Q(location__icontains=q)
    )[:10]

    results = [{
        'id': p.pk,
        'title': p.title,
        'creator': p.creator.username,
        'location': p.location,
        'url': f'/photo/{p.pk}/',
        'image_url': p.get_image_url(),
    } for p in photos]

    return JsonResponse({'results': results})
