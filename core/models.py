from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    ROLE_CREATOR = 'creator'
    ROLE_CONSUMER = 'consumer'
    ROLE_CHOICES = [
        (ROLE_CREATOR, 'Creator'),
        (ROLE_CONSUMER, 'Consumer'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CONSUMER)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_creator(self):
        return self.role == self.ROLE_CREATOR

    def is_consumer(self):
        return self.role == self.ROLE_CONSUMER

    def __str__(self):
        return f"{self.username} ({self.role})"


class Photo(models.Model):
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='photos')
    title = models.CharField(max_length=255)
    caption = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    people_present = models.CharField(max_length=500, blank=True, help_text='Comma-separated names')
    image = models.ImageField(upload_to='photos/%Y/%m/')
    tags = models.CharField(max_length=500, blank=True, help_text='Comma-separated tags')
    is_public = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Azure Blob Storage URL (if using Azure)
    azure_blob_url = models.URLField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def average_rating(self):
        ratings = self.ratings.all()
        if ratings.exists():
            return round(sum(r.value for r in ratings) / ratings.count(), 1)
        return 0

    def rating_count(self):
        return self.ratings.count()

    def get_tags_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    def get_people_list(self):
        return [p.strip() for p in self.people_present.split(',') if p.strip()]

    def get_image_url(self):
        if self.azure_blob_url:
            return self.azure_blob_url
        if self.image:
            return self.image.url
        return ''


class Comment(models.Model):
    photo = models.ForeignKey(Photo, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.author.username} on {self.photo.title}"


class Rating(models.Model):
    photo = models.ForeignKey(Photo, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    value = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('photo', 'user')

    def __str__(self):
        return f"{self.user.username} rated {self.photo.title}: {self.value}/5"
