"""
Serializers for user authentication and profile management.
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Follow
from instaguardian.utils import extract_hashtags


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    Handles password hashing and user creation.
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        label='Confirm Password'
    )
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'password2', 'bio', 'profile_picture']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True}
        }
    
    def validate(self, attrs):
        """Validate that passwords match."""
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        """Create and return a new user with hashed password."""
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for editing the authenticated user's profile.
    """

    class Meta:
        model = User
        fields = ['username', 'email', 'bio', 'profile_picture']


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile data.
    Used for displaying user information.
    """
    can_comment = serializers.SerializerMethodField()
    bio_hashtags = serializers.SerializerMethodField()
    posts_count = serializers.SerializerMethodField()
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()
    is_self = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'bio', 'profile_picture',
            'bio_hashtags', 'harassment_strikes', 'can_comment', 'created_at',
            'is_staff', 'is_superuser', 'posts_count', 'followers_count',
            'following_count', 'is_following', 'is_self'
        ]
        read_only_fields = ['id', 'harassment_strikes', 'created_at', 'is_staff', 'is_superuser']
    
    def get_can_comment(self, obj):
        """Return whether user can comment."""
        return obj.can_comment()

    def get_bio_hashtags(self, obj):
        return extract_hashtags(obj.bio)

    def get_posts_count(self, obj):
        return obj.posts.count()

    def get_followers_count(self, obj):
        return obj.follower_relationships.count()

    def get_following_count(self, obj):
        return obj.following_relationships.count()

    def get_is_following(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        if request.user.id == obj.id:
            return False
        return Follow.objects.filter(follower=request.user, following=obj).exists()

    def get_is_self(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return request.user.id == obj.id


class FollowUserSerializer(serializers.ModelSerializer):
    is_following = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'bio', 'profile_picture', 'is_following']

    def get_is_following(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        if request.user.id == obj.id:
            return False
        return Follow.objects.filter(follower=request.user, following=obj).exists()


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    Validates credentials and returns user data.
    """
    username = serializers.CharField(required=True)
    password = serializers.CharField(
        required=True,
        style={'input_type': 'password'},
        write_only=True
    )
    
    def validate(self, attrs):
        """Validate user credentials."""
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials.')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include "username" and "password".')
        
        return attrs
