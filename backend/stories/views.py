"""
Views for story management.
"""

from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Story
from .serializers import StorySerializer, StoryCreateSerializer


class StoryCreateView(generics.CreateAPIView):
    """
    Create a new story.
    
    POST /api/stories/create/
    Requires authentication.
    """
    queryset = Story.objects.all()
    serializer_class = StoryCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        response_serializer = StorySerializer(serializer.instance, context={'request': request})
        headers = self.get_success_headers(response_serializer.data)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class StoryListView(generics.ListAPIView):
    """
    List all active (non-expired) stories.
    
    GET /api/stories/
    Returns stories ordered by creation date (newest first).
    Only shows stories from the last 24 hours.
    """
    serializer_class = StorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Return only active (non-expired) stories."""
        return Story.get_active_stories()
