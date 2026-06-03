from django.contrib.gis.db import models
from django.contrib.auth.models import User


class Route(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Fácil'),
        ('medium', 'Media'),
        ('hard', 'Difícil'),
        ('expert', 'Experto'),
    ]

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='routes')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')

    # GPX file
    gpx_file = models.FileField(upload_to='gpx/')

    # Geodjango fields (extracted from GPX)
    track = models.LineStringField(null=True, blank=True)
    start_point = models.PointField(null=True, blank=True)
    end_point = models.PointField(null=True, blank=True)

    # Stats
    distance_km = models.FloatField(default=0)
    elevation_gain_m = models.FloatField(default=0)
    elevation_loss_m = models.FloatField(default=0)
    max_elevation_m = models.FloatField(default=0)
    min_elevation_m = models.FloatField(default=0)
    estimated_duration_min = models.PositiveIntegerField(default=0)

    # Metadata
    is_public = models.BooleanField(default=True)
    cover_image = models.ImageField(upload_to='route_covers/', null=True, blank=True)
    tags = models.CharField(max_length=200, blank=True, help_text='Etiquetas separadas por comas')
    likes_count = models.PositiveIntegerField(default=0)
    downloads_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'route')

    def __str__(self):
        return f'{self.user.username} → {self.route.title}'


class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='comments')
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user.username} en {self.route.title}'
