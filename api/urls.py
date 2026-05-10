from django.urls import path
from . import views

urlpatterns = [
    path('photos/', views.PhotoListAPI.as_view(), name='api_photos'),
    path('photos/<int:pk>/', views.PhotoDetailAPI.as_view(), name='api_photo_detail'),
    path('photos/<int:pk>/comments/', views.PhotoCommentsAPI.as_view(), name='api_comments'),
    path('photos/<int:pk>/rate/', views.RatePhotoAPI.as_view(), name='api_rate'),
    path('search/', views.SearchAPI.as_view(), name='api_search'),
    path('stats/', views.StatsAPI.as_view(), name='api_stats'),
]
