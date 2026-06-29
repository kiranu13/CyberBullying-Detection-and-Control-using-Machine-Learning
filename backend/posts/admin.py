"""
Admin configuration for posts app.
"""

from django.contrib import admin
from .models import Post, Save


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Admin interface for Post model."""
    list_display = ['id', 'user', 'media_type', 'caption', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'caption']


@admin.register(Save)
class SaveAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'post', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'post__caption']
