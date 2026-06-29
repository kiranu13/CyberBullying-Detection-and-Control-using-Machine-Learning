"""
Post models for InstaGuardian.

This module defines the Post model for user-generated media posts.
"""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.conf import settings


class Post(models.Model):
    """
    Post model representing a media post.
    
    Users can upload an image or a video with optional captions.
    Posts are displayed in the feed and on user profiles.
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts',
        help_text="User who created the post"
    )
    
    image = models.ImageField(
        upload_to='posts/',
        blank=True,
        null=True,
        help_text="Post image file"
    )

    video = models.FileField(
        upload_to='posts/videos/',
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['mp4', 'mov', 'avi', 'mkv', 'webm']
            )
        ],
        help_text="Post video file"
    )
    
    caption = models.TextField(
        max_length=1000,
        blank=True,
        help_text="Optional caption for the post"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Post by {self.user.username} - {self.created_at}"

    def clean(self):
        super().clean()
        has_image = bool(self.image)
        has_video = bool(self.video)

        if has_image == has_video:
            raise ValidationError('A post must contain exactly one image or one video.')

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


class Like(models.Model):
    """
    Like model representing a user's like on a post.
    
    Each user can like a post only once.
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='likes',
        help_text="User who liked the post"
    )
    
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='likes',
        help_text="Post that was liked"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'post']  # One like per user per post
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} liked post {self.post.id}"


class Save(models.Model):
    """
    Save model representing a user's saved post.

    Each user can save a post only once.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='saved_posts',
        help_text="User who saved the post"
    )

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='saves',
        help_text="Post that was saved"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'post']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} saved post {self.post.id}"
