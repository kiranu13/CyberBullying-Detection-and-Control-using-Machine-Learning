"""
URL routing for posts app.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.PostListView.as_view(), name='post_list'),
    path('explore/', views.explore_view, name='explore'),
    path('hashtags/', views.hashtag_search_view, name='hashtag_search'),
    path('saved/', views.SavedPostsView.as_view(), name='saved_posts'),
    path('create/', views.PostCreateView.as_view(), name='post_create'),
    path('<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),
    path('<int:post_id>/delete/', views.delete_post_view, name='post_delete'),
    path('<int:post_id>/like/', views.toggle_like_view, name='toggle_like'),
    path('<int:post_id>/save/', views.toggle_save_view, name='toggle_save'),
    path('user/<int:user_id>/', views.UserPostsView.as_view(), name='user_posts'),
]
