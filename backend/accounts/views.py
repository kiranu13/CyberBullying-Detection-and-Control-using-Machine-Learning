"""
Views for user authentication and profile management.
"""

from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import login, logout
from .models import User, Follow
from .serializers import (
    UserRegistrationSerializer,
    UserProfileUpdateSerializer,
    UserSerializer,
    LoginSerializer,
    FollowUserSerializer,
)


class RegisterView(generics.CreateAPIView):
    """
    User registration endpoint.
    
    POST /api/auth/register/
    Creates a new user account.
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Log the user in after registration
        login(request, user)
        
        return Response({
            'user': UserSerializer(user, context={'request': request}).data,
            'message': 'User registered successfully.'
        }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_view(request):
    """
    User login endpoint.
    
    POST /api/auth/login/
    Authenticates user and creates session.
    """
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        return Response({
            'user': UserSerializer(user, context={'request': request}).data,
            'message': 'Login successful.'
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    """
    User logout endpoint.
    
    POST /api/auth/logout/
    Logs out the current user.
    """
    logout(request)
    return Response({'message': 'Logout successful.'}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def current_user_view(request):
    """
    Get current authenticated user.
    
    GET /api/auth/me/
    Returns the currently logged-in user's data.
    """
    serializer = UserSerializer(request.user, context={'request': request})
    return Response(serializer.data)


@api_view(['PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_profile_view(request):
    """
    Update the current authenticated user's profile.

    PATCH /api/auth/profile/
    """
    serializer = UserProfileUpdateSerializer(
        request.user,
        data=request.data,
        partial=True,
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()

    response_serializer = UserSerializer(
        request.user,
        context={'request': request},
    )
    return Response(response_serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_profile_view(request, user_id):
    """
    Get user profile by ID.
    
    GET /api/auth/users/{user_id}/
    Returns public profile information for a user.
    """
    try:
        user = User.objects.get(id=user_id)
        serializer = UserSerializer(user, context={'request': request})
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def search_users_view(request):
    """
    Search users by username.
    
    GET /api/auth/search/?q=username
    Returns list of users matching the search query.
    """
    query = request.GET.get('q', '')
    if not query:
        return Response(
            {'error': 'Query parameter "q" is required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    users = User.objects.filter(username__icontains=query)[:20]
    serializer = UserSerializer(users, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['POST', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def toggle_follow_view(request, user_id):
    """
    Follow or unfollow a user.

    POST /api/auth/users/{user_id}/follow/
    DELETE /api/auth/users/{user_id}/follow/
    """
    if request.user.id == user_id:
        return Response(
            {'error': 'You cannot follow yourself.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        target_user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

    existing_follow = Follow.objects.filter(
        follower=request.user,
        following=target_user,
    ).first()

    if request.method == 'DELETE':
        if existing_follow:
            existing_follow.delete()
        return Response({
            'following': False,
            'followers_count': target_user.follower_relationships.count(),
            'following_count': request.user.following_relationships.count(),
        }, status=status.HTTP_200_OK)

    if existing_follow:
        existing_follow.delete()
        return Response({
            'following': False,
            'followers_count': target_user.follower_relationships.count(),
            'following_count': request.user.following_relationships.count(),
        }, status=status.HTTP_200_OK)

    Follow.objects.create(
        follower=request.user,
        following=target_user,
    )
    return Response({
        'following': True,
        'followers_count': target_user.follower_relationships.count(),
        'following_count': request.user.following_relationships.count(),
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def followers_list_view(request, user_id):
    """
    Get all followers for a user.

    GET /api/auth/users/{user_id}/followers/
    """
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

    followers = User.objects.filter(
        following_relationships__following=user
    ).distinct()
    serializer = FollowUserSerializer(followers, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def following_list_view(request, user_id):
    """
    Get all accounts a user is following.

    GET /api/auth/users/{user_id}/following/
    """
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

    following = User.objects.filter(
        follower_relationships__follower=user
    ).distinct()
    serializer = FollowUserSerializer(following, many=True, context={'request': request})
    return Response(serializer.data)
