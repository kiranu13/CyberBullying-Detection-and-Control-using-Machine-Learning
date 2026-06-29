"""
Serializers for post management.
"""

from rest_framework import serializers
from .models import Post
from accounts.serializers import UserSerializer
from instaguardian.utils import extract_hashtags


class PostSerializer(serializers.ModelSerializer):
    """
    Serializer for Post model.
    Includes user information, comment count, and like information.
    """
    user = UserSerializer(read_only=True)
    comment_count = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()
    saves_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    is_saved = serializers.SerializerMethodField()
    media_type = serializers.ReadOnlyField()
    media_url = serializers.ReadOnlyField()
    hashtags = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = [
            'id',
            'user',
            'image',
            'video',
            'media_type',
            'media_url',
            'caption',
            'hashtags',
            'created_at',
            'updated_at',
            'comment_count',
            'likes_count',
            'is_liked',
            'saves_count',
            'is_saved',
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def get_comment_count(self, obj):
        """Return the number of comments on this post."""
        return obj.comments.count()
    
    def get_likes_count(self, obj):
        """Return the number of likes on this post."""
        return obj.likes.count()

    def get_saves_count(self, obj):
        """Return the number of saves on this post."""
        return obj.saves.count()
    
    def get_is_liked(self, obj):
        """Return whether the current user has liked this post."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_is_saved(self, obj):
        """Return whether the current user has saved this post."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.saves.filter(user=request.user).exists()
        return False

    def get_hashtags(self, obj):
        return extract_hashtags(obj.caption)


class PostCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating a new post.
    """
    class Meta:
        model = Post
        fields = ['image', 'video', 'caption']

    def validate(self, attrs):
        image = attrs.get('image')
        video = attrs.get('video')

        if bool(image) == bool(video):
            raise serializers.ValidationError(
                'Please upload either one image or one video.'
            )

        return attrs
    
    def create(self, validated_data):
        """Create a new post for the current user."""
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
