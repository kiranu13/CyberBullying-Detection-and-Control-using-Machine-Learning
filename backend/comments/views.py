"""
Views for comment management with AI moderation.
"""

from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.conf import settings
from .models import Comment, CommentReport
from .serializers import (
    CommentSerializer,
    CommentCreateSerializer,
    CommentReportSerializer,
    CommentReportCreateSerializer
)
from ml_inference.services import analyze_comment_toxicity


class CommentCreateView(generics.CreateAPIView):
    """
    Create a new comment with AI moderation.
    
    POST /api/comments/
    Requires authentication.
    User must have can_comment() == True.
    """
    queryset = Comment.objects.all()
    serializer_class = CommentCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        # Check if user can comment
        if not request.user.can_comment():
            return Response(
                {'error': 'You have exceeded the maximum harassment strikes. You cannot comment.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Analyze comment toxicity using AI
        comment_text = serializer.validated_data['text']
        toxicity_result = analyze_comment_toxicity(comment_text)
        
        # Create comment with AI results
        comment = serializer.save(
            user=request.user,
            is_toxic=toxicity_result['is_toxic'],
            toxicity_score=toxicity_result['toxicity_score'],
            severity=toxicity_result['severity']
        )
        
        # If toxic, increment user's harassment strike
        if toxicity_result['is_toxic']:
            request.user.increment_strike()
        
        return Response(
            {
                'comment': CommentSerializer(comment).data,
                'toxicity_analysis': toxicity_result,
                'message': 'Comment created successfully.'
            },
            status=status.HTTP_201_CREATED
        )


class CommentListView(generics.ListAPIView):
    """
    List comments for a specific post.
    
    GET /api/comments/?post_id={post_id}
    """
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        post_id = self.request.query_params.get('post_id')
        if post_id:
            return Comment.objects.filter(post_id=post_id)
        return Comment.objects.none()


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_comment_view(request, comment_id):
    """
    Delete a comment.
    
    DELETE /api/comments/{comment_id}/
    Only the comment owner can delete their comment.
    If the comment was toxic, decrement user's strike.
    """
    try:
        comment = Comment.objects.get(id=comment_id)
        
        if comment.user != request.user:
            return Response(
                {'error': 'You do not have permission to delete this comment.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # If comment was toxic, decrement strike when user deletes it
        was_toxic = comment.is_toxic
        comment.delete()
        
        if was_toxic:
            request.user.decrement_strike()
        
        return Response({'message': 'Comment deleted successfully.'}, status=status.HTTP_200_OK)
    except Comment.DoesNotExist:
        return Response(
            {'error': 'Comment not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


class CommentReportCreateView(generics.CreateAPIView):
    """
    Report a comment.
    
    POST /api/comments/report/
    Users can report comments for review.
    """
    queryset = CommentReport.objects.all()
    serializer_class = CommentReportCreateSerializer
    permission_classes = [permissions.IsAuthenticated]


class CommentReportListView(generics.ListAPIView):
    """
    List all comment reports (admin only).
    
    GET /api/comments/reports/
    """
    queryset = CommentReport.objects.all()
    serializer_class = CommentReportSerializer
    permission_classes = [permissions.IsAdminUser]


@api_view(['PATCH'])
@permission_classes([permissions.IsAdminUser])
def admin_review_report_view(request, report_id):
    """
    Admin review of a comment report.
    
    PATCH /api/comments/reports/{report_id}/review/
    Body: {"action": "accept" | "reject" | "delete"}
    
    IMPORTANT: Reports are NEVER deleted, only status is updated.
    """
    try:
        report = CommentReport.objects.get(id=report_id)
        action = request.data.get('action')
        
        if action == 'accept':
            report.status = 'ACCEPTED'
            report.save()
            return Response({
                'message': 'Report accepted.',
                'report': CommentReportSerializer(report).data
            })
        elif action == 'reject':
            report.status = 'REJECTED'
            report.save()
            return Response({
                'message': 'Report rejected.',
                'report': CommentReportSerializer(report).data
            })
        elif action == 'delete':
            # Delete the comment, but keep the report
            report.comment.delete()
            report.status = 'DELETED'
            report.save()
            return Response({
                'message': 'Comment deleted. Report status updated.',
                'report': CommentReportSerializer(report).data
            })
        else:
            return Response(
                {'error': 'Invalid action. Use "accept", "reject", or "delete".'},
                status=status.HTTP_400_BAD_REQUEST
            )
    except CommentReport.DoesNotExist:
        return Response(
            {'error': 'Report not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([permissions.IsAdminUser])
def admin_delete_comment_view(request, comment_id):
    """
    Admin delete a comment directly.
    
    DELETE /api/comments/{comment_id}/admin/
    Admin can delete any comment. Strike is NOT decremented.
    """
    try:
        comment = Comment.objects.get(id=comment_id)
        comment.delete()
        return Response({'message': 'Comment deleted by admin.'}, status=status.HTTP_200_OK)
    except Comment.DoesNotExist:
        return Response(
            {'error': 'Comment not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

