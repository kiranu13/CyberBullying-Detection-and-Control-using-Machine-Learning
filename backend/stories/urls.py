"""
URL routing for stories app.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.StoryListView.as_view(), name='story_list'),
    path('create/', views.StoryCreateView.as_view(), name='story_create'),
]

