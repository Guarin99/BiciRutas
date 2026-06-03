from django.contrib import admin
from .models import Route, Like, Comment


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'difficulty', 'distance_km', 'is_public', 'likes_count', 'created_at']
    list_filter = ['difficulty', 'is_public']
    search_fields = ['title', 'author__username', 'tags']


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'route', 'created_at']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'route', 'created_at']
    search_fields = ['body', 'user__username']
