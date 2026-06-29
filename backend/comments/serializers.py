"""
Serializers for comment management and reporting.
"""

from django.db import transaction
from rest_framework import serializers
from .models import Comment, CommentReport
from accounts.serializers import UserSerializer


class CommentSerializer(serializers.ModelSerializer):
    """
    Serializer for Comment model.
    Includes user information and report count.
    """
    user = UserSerializer(read_only=True)
    report_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = [
            'id', 'post', 'user', 'text', 'is_toxic', 'toxicity_score',
            'severity', 'created_at', 'updated_at', 'report_count'
        ]
        read_only_fields = [
            'id', 'user', 'is_toxic', 'toxicity_score', 'severity',
            'created_at', 'updated_at'
        ]
    
    def get_report_count(self, obj):
        """Return the number of reports on this comment."""
        return obj.reports.count()


class CommentCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating a new comment.
    AI moderation is handled in the view.
    """
    class Meta:
        model = Comment
        fields = ['text', 'post']
    
    def create(self, validated_data):
        """Create a new comment for the current user."""
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class CommentReportSerializer(serializers.ModelSerializer):
    """
    Serializer for CommentReport model.
    Handles cases where comment may be null (deleted).
    """
    reported_by = UserSerializer(read_only=True)
    comment = CommentSerializer(read_only=True, allow_null=True)
    
    class Meta:
        model = CommentReport
        fields = [
            'id', 'comment', 'reported_by', 'reason', 'status',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'reported_by', 'status', 'created_at', 'updated_at']


class CommentReportCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating a new comment report.
    """
    class Meta:
        model = CommentReport
        fields = ['comment', 'reason']

    def validate_comment(self, value):
        """Prevent users from reporting their own comments."""
        request = self.context['request']
        if value.user_id == request.user.id:
            raise serializers.ValidationError('You cannot report your own comment.')
        return value
    
    def create(self, validated_data):
        """
        Create a new report for the current user.

        When a comment receives reports from two distinct users, the
        comment owner's account is automatically blocked.
        """
        validated_data['reported_by'] = self.context['request'].user

        with transaction.atomic():
            report = super().create(validated_data)
            comment = report.comment

            if comment is not None and comment.reports.count() >= 2:
                comment.user.block_account()

        return report
