"""
URL routing for comments app.
"""

from django.urls import path
from . import views, admin_views

urlpatterns = [
    path('', views.CommentListView.as_view(), name='comment_list'),
    path('create/', views.CommentCreateView.as_view(), name='comment_create'),
    path('<int:comment_id>/delete/', views.delete_comment_view, name='comment_delete'),
    path('<int:comment_id>/admin/', views.admin_delete_comment_view, name='admin_delete_comment'),
    path('report/', views.CommentReportCreateView.as_view(), name='comment_report_create'),
    path('reports/', views.CommentReportListView.as_view(), name='comment_report_list'),
    path('reports/<int:report_id>/review/', views.admin_review_report_view, name='admin_review_report'),
    path('admin/dashboard/', admin_views.admin_dashboard_view, name='admin_dashboard'),
]

