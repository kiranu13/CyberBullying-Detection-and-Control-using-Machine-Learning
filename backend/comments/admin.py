"""
Admin configuration for comments app.
"""

from django.contrib import admin
from .models import Comment, CommentReport


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin interface for Comment model."""
    list_display = ['id', 'user', 'post', 'text', 'is_toxic', 'severity', 'created_at']
    list_filter = ['is_toxic', 'severity', 'created_at']
    search_fields = ['user__username', 'text']


@admin.register(CommentReport)
class CommentReportAdmin(admin.ModelAdmin):
    """Admin interface for CommentReport model."""
    list_display = ['id', 'comment', 'reported_by', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['comment__text', 'reported_by__username', 'reason']

