"""
Views for post management.
"""

from collections import OrderedDict

from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Post, Like, Save
from .serializers import PostSerializer, PostCreateSerializer
from instaguardian.utils import extract_hashtags


def _normalize_hashtag_query(raw_query):
    query = (raw_query or '').strip().lower()
    if query.startswith('#'):
        query = query[1:]
    return query


def _build_hashtag_results(posts, query=''):
    normalized_query = _normalize_hashtag_query(query)
    hashtag_map = OrderedDict()

    for post in posts:
        hashtags = extract_hashtags(post.caption)
        if not hashtags:
            continue

        for hashtag in hashtags:
            normalized_hashtag = hashtag.lower()
            if normalized_query and not normalized_hashtag[1:].startswith(normalized_query):
                continue

            entry = hashtag_map.setdefault(
                normalized_hashtag,
                {
                    'tag': hashtag,
                    'posts_count': 0,
                    'sample_post_id': post.id,
                }
            )
            entry['posts_count'] += 1

    return sorted(
        hashtag_map.values(),
        key=lambda item: (-item['posts_count'], item['tag'].lower())
    )


class PostCreateView(generics.CreateAPIView):
    """
    Create a new post.
    
    POST /api/posts/create/
    Requires authentication.
    """
    queryset = Post.objects.all()
    serializer_class = PostCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        # Return full post data using PostSerializer
        post = serializer.instance
        response_serializer = PostSerializer(post, context={'request': request})
        headers = self.get_success_headers(response_serializer.data)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class PostListView(generics.ListAPIView):
    """
    List all posts (feed).
    
    GET /api/posts/
    Returns posts ordered by creation date (newest first).
    """
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_context(self):
        """Add request to serializer context for is_liked field."""
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class PostDetailView(generics.RetrieveAPIView):
    """
    Get a specific post by ID.
    
    GET /api/posts/{id}/
    """
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_context(self):
        """Add request to serializer context for is_liked field."""
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class UserPostsView(generics.ListAPIView):
    """
    Get all posts by a specific user.
    
    GET /api/posts/user/{user_id}/
    """
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user_id = self.kwargs['user_id']
        return Post.objects.filter(user_id=user_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class SavedPostsView(generics.ListAPIView):
    """
    Get all posts saved by the current user.

    GET /api/posts/saved/
    """
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Post.objects.filter(saves__user=self.request.user).distinct()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def hashtag_search_view(request):
    """
    Search hashtags directly from current post captions.

    GET /api/posts/hashtags/?q=travel
    """
    query = request.query_params.get('q', '')
    posts = Post.objects.exclude(caption='').select_related('user')
    hashtags = _build_hashtag_results(posts, query=query)
    return Response(hashtags[:20], status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def explore_view(request):
    """
    Explore recent posts and matching hashtags.

    GET /api/posts/explore/?q=travel
    """
    query = request.query_params.get('q', '')
    normalized_query = _normalize_hashtag_query(query)

    recent_posts = Post.objects.select_related('user').all()
    hashtags = _build_hashtag_results(recent_posts[:100], query=query)

    if normalized_query:
        matching_posts = []
        for post in recent_posts:
            hashtags_in_post = [tag.lower()[1:] for tag in extract_hashtags(post.caption)]
            if any(tag.startswith(normalized_query) for tag in hashtags_in_post):
                matching_posts.append(post)
            if len(matching_posts) >= 24:
                break
    else:
        matching_posts = list(recent_posts[:24])

    serialized_posts = PostSerializer(
        matching_posts,
        many=True,
        context={'request': request}
    ).data

    return Response(
        {
            'hashtags': hashtags[:12],
            'posts': serialized_posts,
        },
        status=status.HTTP_200_OK
    )


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_post_view(request, post_id):
    """
    Delete a post.
    
    DELETE /api/posts/{post_id}/
    Only the post owner can delete their post.
    """
    try:
        post = Post.objects.get(id=post_id)
        if post.user != request.user:
            return Response(
                {'error': 'You do not have permission to delete this post.'},
                status=status.HTTP_403_FORBIDDEN
            )
        post.delete()
        return Response({'message': 'Post deleted successfully.'}, status=status.HTTP_200_OK)
    except Post.DoesNotExist:
        return Response(
            {'error': 'Post not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def toggle_like_view(request, post_id):
    """
    Toggle like on a post.
    
    POST /api/posts/{post_id}/like/ - Like the post
    DELETE /api/posts/{post_id}/like/ - Unlike the post
    """
    try:
        post = Post.objects.get(id=post_id)
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        
        if request.method == 'DELETE' or not created:
            # Unlike: delete the like if it exists
            like.delete()
            return Response({
                'liked': False,
                'likes_count': post.likes.count()
            }, status=status.HTTP_200_OK)
        else:
            # Like: already created above
            return Response({
                'liked': True,
                'likes_count': post.likes.count()
            }, status=status.HTTP_201_CREATED)
    except Post.DoesNotExist:
        return Response(
            {'error': 'Post not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def toggle_save_view(request, post_id):
    """
    Toggle save on a post.

    POST /api/posts/{post_id}/save/ - Save the post
    DELETE /api/posts/{post_id}/save/ - Unsave the post
    """
    try:
        post = Post.objects.get(id=post_id)
        existing_save = Save.objects.filter(user=request.user, post=post).first()

        if request.method == 'DELETE':
            if existing_save:
                existing_save.delete()
            return Response({
                'saved': False,
                'saves_count': post.saves.count()
            }, status=status.HTTP_200_OK)

        if existing_save:
            existing_save.delete()
            return Response({
                'saved': False,
                'saves_count': post.saves.count()
            }, status=status.HTTP_200_OK)

        Save.objects.create(user=request.user, post=post)
        return Response({
            'saved': True,
            'saves_count': post.saves.count()
        }, status=status.HTTP_201_CREATED)
    except Post.DoesNotExist:
        return Response(
            {'error': 'Post not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
