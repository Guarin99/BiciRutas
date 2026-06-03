from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'location', 'total_distance_km', 'total_activities', 'created_at']
    search_fields = ['user__username', 'user__email', 'location']
