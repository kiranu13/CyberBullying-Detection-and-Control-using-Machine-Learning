from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
    )
    harassment_strikes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username

    @property
    def strikes(self):
        return self.harassment_strikes

    def can_comment(self):
        return self.harassment_strikes < 5

    def increment_strike(self):
        self.harassment_strikes += 1
        self.save(update_fields=['harassment_strikes'])

    def decrement_strike(self):
        if self.harassment_strikes > 0:
            self.harassment_strikes -= 1
            self.save(update_fields=['harassment_strikes'])

    def block_account(self):
        """Disable the account so the user can no longer log in."""
        if self.is_active:
            self.is_active = False
            self.save(update_fields=['is_active'])


class Follow(models.Model):
    follower = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='following_relationships',
    )
    following = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='follower_relationships',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['follower', 'following']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.follower.username} follows {self.following.username}'
