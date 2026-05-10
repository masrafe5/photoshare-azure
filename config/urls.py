from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve

from core import views as core_views


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', core_views.index, name='index'),

    path('login/', core_views.login_view, name='login'),
    path('logout/', core_views.logout_view, name='logout'),
    path('register/', core_views.register_view, name='register'),

    path('creator/', core_views.creator_dashboard, name='creator_dashboard'),
    path('consumer/', core_views.consumer_dashboard, name='consumer_dashboard'),

    path('photo/<int:pk>/', core_views.photo_detail, name='photo_detail'),
    path('photo/<int:pk>/comment/', core_views.add_comment, name='add_comment'),
    path('photo/<int:pk>/rate/', core_views.rate_photo, name='rate_photo'),

    path('search/', core_views.search_photos, name='search_photos'),

    path('api/', include('api.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {
        'document_root': settings.MEDIA_ROOT,
    }),
]