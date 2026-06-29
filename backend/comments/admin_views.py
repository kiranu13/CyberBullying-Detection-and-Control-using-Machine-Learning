"""
Admin dashboard views for InstaGuardian.

Provides statistics and moderation capabilities for administrators.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import permissions
from .models import Comment, CommentReport


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def admin_dashboard_view(request):
    """
    Admin dashboard statistics.
    
    GET /api/comments/admin/dashboard/
    Returns:
    - Total comments
    - Total SAFE comments
    - Total TOXIC comments
    - Total reported comments
    """
    total_comments = Comment.objects.count()
    safe_comments = Comment.objects.filter(is_toxic=False).count()
    toxic_comments = Comment.objects.filter(is_toxic=True).count()
    total_reports = CommentReport.objects.count()
    
    return Response({
        'total_comments': total_comments,
        'safe_comments': safe_comments,
        'toxic_comments': toxic_comments,
        'total_reports': total_reports,
    })

