"""
URL routing for accounts app.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('me/', views.current_user_view, name='current_user'),
    path('profile/', views.update_profile_view, name='update_profile'),
    path('users/<int:user_id>/', views.user_profile_view, name='user_profile'),
    path('users/<int:user_id>/follow/', views.toggle_follow_view, name='toggle_follow'),
    path('users/<int:user_id>/followers/', views.followers_list_view, name='followers_list'),
    path('users/<int:user_id>/following/', views.following_list_view, name='following_list'),
    path('search/', views.search_users_view, name='search_users'),
]
