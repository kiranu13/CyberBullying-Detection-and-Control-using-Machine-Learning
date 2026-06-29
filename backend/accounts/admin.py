"""
Admin configuration for accounts app.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Follow


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for User model."""
    list_display = ['username', 'email', 'harassment_strikes', 'can_comment', 'is_staff', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'harassment_strikes']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('InstaGuardian Fields', {
            'fields': ('harassment_strikes', 'bio', 'profile_picture')
        }),
    )


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ['id', 'follower', 'following', 'created_at']
    search_fields = ['follower__username', 'following__username']
    list_filter = ['created_at']
