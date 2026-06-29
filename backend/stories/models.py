"""
Story models for InstaGuardian.

Stories are temporary posts that expire after 24 hours.
"""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class Story(models.Model):
    """
    Story model representing a temporary image or video story.
    
    Stories auto-expire after 24 hours.
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='stories',
        help_text="User who created the story"
    )
    
    image = models.ImageField(
        upload_to='stories/',
        blank=True,
        null=True,
        help_text="Story image file"
    )

    video = models.FileField(
        upload_to='stories/videos/',
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['mp4', 'mov', 'avi', 'mkv', 'webm']
            )
        ],
        help_text="Story video file"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Stories'
    
    def __str__(self):
        return f"Story by {self.user.username} - {self.created_at}"

    def clean(self):
        super().clean()
        has_image = bool(self.image)
        has_video = bool(self.video)

        if has_image == has_video:
            raise ValidationError('A story must contain exactly one image or one video.')
    
    @property
    def is_expired(self):
        """Check if story has expired (24 hours)."""
        return timezone.now() - self.created_at > timedelta(hours=24)

    @property
    def media_type(self):
        return 'video' if self.video else 'image'

    @property
    def media_url(self):
        if self.video:
            return self.video.url
        if self.image:
            return self.image.url
        return None
    
    @classmethod
    def get_active_stories(cls):
        """Get all non-expired stories."""
        cutoff_time = timezone.now() - timedelta(hours=24)
        return cls.objects.filter(created_at__gt=cutoff_time)
