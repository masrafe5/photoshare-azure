from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.db.models import Avg, Count
from .models import User, Photo, Comment, Rating


admin.site.site_header = "📸 PhotoShare Admin"
admin.site.site_title = "PhotoShare"
admin.site.index_title = "Content Management"


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role_badge', 'photo_count', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    fieldsets = UserAdmin.fieldsets + (
        ('PhotoShare Profile', {
            'fields': ('role', 'bio', 'avatar', 'website', 'location'),
            'classes': ('wide',),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role', {
            'fields': ('role',),
        }),
    )

    def role_badge(self, obj):
        color = '#6366f1' if obj.role == 'creator' else '#10b981'
        return format_html(
            '<span style="background:{};color:white;padding:3px 10px;border-radius:12px;font-size:11px;font-weight:600">{}</span>',
            color, obj.role.upper()
        )
    role_badge.short_description = 'Role'

    def photo_count(self, obj):
        count = obj.photos.count()
        return format_html('<strong style="color:#6366f1">{}</strong>', count)
    photo_count.short_description = 'Photos'


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ('author', 'text', 'created_at')
    can_delete = True


class RatingInline(admin.TabularInline):
    model = Rating
    extra = 0
    readonly_fields = ('user', 'value', 'created_at')
    can_delete = True


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ('thumbnail_preview', 'title', 'creator', 'avg_rating_display',
                    'view_count', 'comment_count', 'is_public', 'created_at')
    list_filter = ('is_public', 'created_at', 'creator')
    search_fields = ('title', 'caption', 'location', 'tags', 'people_present')
    readonly_fields = ('view_count', 'created_at', 'updated_at', 'image_preview',
                       'avg_rating_display', 'comment_count')
    inlines = [CommentInline, RatingInline]
    ordering = ('-created_at',)
    list_per_page = 20

    fieldsets = (
        ('Photo Details', {
            'fields': ('title', 'caption', 'image', 'image_preview', 'azure_blob_url'),
        }),
        ('Metadata', {
            'fields': ('location', 'people_present', 'tags'),
        }),
        ('Settings', {
            'fields': ('creator', 'is_public'),
        }),
        ('Stats', {
            'fields': ('view_count', 'avg_rating_display', 'comment_count', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def thumbnail_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width:60px;height:60px;object-fit:cover;border-radius:8px;" />',
                obj.image.url
            )
        return '—'
    thumbnail_preview.short_description = 'Preview'

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width:400px;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,0.1);" />',
                obj.image.url
            )
        return 'No image'
    image_preview.short_description = 'Preview'

    def avg_rating_display(self, obj):
        avg = obj.average_rating()
        stars = '★' * int(avg) + '☆' * (5 - int(avg))
        return format_html(
            '<span style="color:#f59e0b;font-size:14px">{}</span> <span style="color:#6b7280">({}/5)</span>',
            stars, avg
        )
    avg_rating_display.short_description = 'Rating'

    def comment_count(self, obj):
        return obj.comments.count()
    comment_count.short_description = 'Comments'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'photo_link', 'short_text', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('author__username', 'photo__title', 'text')
    readonly_fields = ('created_at',)

    def photo_link(self, obj):
        return format_html('<a href="/admin/core/photo/{}/change/">{}</a>', obj.photo.pk, obj.photo.title)
    photo_link.short_description = 'Photo'

    def short_text(self, obj):
        return obj.text[:80] + '...' if len(obj.text) > 80 else obj.text
    short_text.short_description = 'Comment'


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('user', 'photo', 'stars_display', 'created_at')
    list_filter = ('value', 'created_at')
    search_fields = ('user__username', 'photo__title')

    def stars_display(self, obj):
        stars = '★' * obj.value + '☆' * (5 - obj.value)
        return format_html('<span style="color:#f59e0b;font-size:16px">{}</span>', stars)
    stars_display.short_description = 'Rating'
