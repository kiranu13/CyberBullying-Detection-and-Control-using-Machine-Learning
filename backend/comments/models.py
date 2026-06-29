"""
Comment models for InstaGuardian.

This module defines Comment and CommentReport models with AI moderation.
"""

from django.db import models
from django.conf import settings


class Comment(models.Model):
    """
    Comment model representing a comment on a post.
    
    Comments are analyzed using AI for toxicity.
    Toxic comments increment the user's harassment_strikes.
    """
    
    post = models.ForeignKey(
        'posts.Post',
        on_delete=models.CASCADE,
        related_name='comments',
        help_text="Post this comment belongs to"
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments',
        help_text="User who created the comment"
    )
    
    text = models.TextField(
        max_length=500,
        help_text="Comment text content"
    )
    
    # AI moderation results
    is_toxic = models.BooleanField(
        default=False,
        help_text="Whether AI detected this comment as toxic"
    )
    
    toxicity_score = models.FloatField(
        default=0.0,
        help_text="AI confidence score (0.0 to 1.0) for toxicity"
    )
    
    severity = models.CharField(
        max_length=10,
        choices=[
            ('LOW', 'Low'),
            ('MEDIUM', 'Medium'),
            ('HIGH', 'High'),
        ],
        default='LOW',
        help_text="Severity level based on toxicity score"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Comment by {self.user.username} on post {self.post.id}"


class CommentReport(models.Model):
    """
    CommentReport model for user-reported comments.
    
    Reports are NEVER deleted - only status is updated.
    This ensures audit trail and accountability.
    """
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('DELETED', 'Deleted'),
    ]
    
    comment = models.ForeignKey(
        Comment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports',
        help_text="Reported comment (may be null if comment was deleted)"
    )
    
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reported_comments',
        help_text="User who reported the comment"
    )
    
    reason = models.TextField(
        max_length=500,
        help_text="Reason for reporting"
    )
    
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING',
        help_text="Report status (never deleted, only status updated)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        # Prevent duplicate reports from same user on same comment
        unique_together = ['comment', 'reported_by']
    
    def __str__(self):
        return f"Report on comment {self.comment.id} by {self.reported_by.username}"

