from django.views import View
from django.http import JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q, Avg
from core.models import Photo, Comment, Rating
import json


class PhotoListAPI(View):
    def get(self, request):
        photos = Photo.objects.filter(is_public=True).select_related('creator')
        q = request.GET.get('q', '')
        if q:
            photos = photos.filter(Q(title__icontains=q) | Q(tags__icontains=q))

        data = [{
            'id': p.pk, 'title': p.title, 'caption': p.caption,
            'creator': p.creator.username, 'location': p.location,
            'tags': p.get_tags_list(), 'image_url': p.get_image_url(),
            'avg_rating': p.average_rating(), 'view_count': p.view_count,
            'comment_count': p.comments.count(),
            'created_at': p.created_at.isoformat(),
        } for p in photos[:20]]
        return JsonResponse({'photos': data, 'total': photos.count()})


class PhotoDetailAPI(View):
    def get(self, request, pk):
        try:
            photo = Photo.objects.get(pk=pk, is_public=True)
        except Photo.DoesNotExist:
            return JsonResponse({'error': 'Not found'}, status=404)

        return JsonResponse({
            'id': photo.pk, 'title': photo.title, 'caption': photo.caption,
            'creator': photo.creator.username, 'location': photo.location,
            'people_present': photo.get_people_list(), 'tags': photo.get_tags_list(),
            'image_url': photo.get_image_url(), 'avg_rating': photo.average_rating(),
            'rating_count': photo.rating_count(), 'view_count': photo.view_count,
            'created_at': photo.created_at.isoformat(),
        })


class PhotoCommentsAPI(View):
    def get(self, request, pk):
        comments = Comment.objects.filter(photo_id=pk).select_related('author')
        data = [{
            'id': c.pk, 'author': c.author.username,
            'text': c.text, 'created_at': c.created_at.isoformat()
        } for c in comments]
        return JsonResponse({'comments': data})


@method_decorator(csrf_exempt, name='dispatch')
class RatePhotoAPI(LoginRequiredMixin, View):
    def post(self, request, pk):
        try:
            body = json.loads(request.body)
            value = int(body.get('value', 0))
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({'error': 'Invalid data'}, status=400)

        if not 1 <= value <= 5:
            return JsonResponse({'error': 'Rating must be 1-5'}, status=400)

        try:
            photo = Photo.objects.get(pk=pk)
        except Photo.DoesNotExist:
            return JsonResponse({'error': 'Not found'}, status=404)

        Rating.objects.update_or_create(
            photo=photo, user=request.user, defaults={'value': value}
        )
        return JsonResponse({'avg': photo.average_rating(), 'count': photo.rating_count()})


class SearchAPI(View):
    def get(self, request):
        q = request.GET.get('q', '').strip()
        if len(q) < 2:
            return JsonResponse({'results': []})

        photos = Photo.objects.filter(is_public=True).filter(
            Q(title__icontains=q) | Q(caption__icontains=q) |
            Q(tags__icontains=q) | Q(location__icontains=q) |
            Q(people_present__icontains=q)
        )[:8]

        results = [{
            'id': p.pk, 'title': p.title, 'creator': p.creator.username,
            'location': p.location, 'image_url': p.get_image_url(),
            'url': f'/photo/{p.pk}/',
        } for p in photos]
        return JsonResponse({'results': results, 'query': q})


class StatsAPI(View):
    def get(self, request):
        from core.models import User
        return JsonResponse({
            'total_photos': Photo.objects.filter(is_public=True).count(),
            'total_creators': User.objects.filter(role='creator').count(),
            'total_consumers': User.objects.filter(role='consumer').count(),
            'total_comments': Comment.objects.count(),
        })
