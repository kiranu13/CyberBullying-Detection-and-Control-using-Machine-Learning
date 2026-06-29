"""
Admin configuration for stories app.
"""

from django.contrib import admin
from .models import Story


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    """Admin interface for Story model."""
    list_display = ['id', 'user', 'media_type', 'created_at', 'is_expired']
    list_filter = ['created_at']
    search_fields = ['user__username']
