# problems/urls.py
from django.urls import path
from .views import (
    # Authentication
    UserRegistrationView,
    UserLoginView,
    UserLogoutView,
    
    # Problems
    ProblemListView,
    ProblemDetailView,
    
    # Submissions
    SubmissionCreateView,
    SubmissionListView,
    SubmissionDetailView,
    
    # Dashboard & Leaderboard
    DashboardView,
    LeaderboardView,
    
    # Health check
    HealthCheckView,
)

urlpatterns = [
    # Health check
    path('health/', HealthCheckView.as_view(), name='health-check'),
    
    # Authentication endpoints
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('login/', UserLoginView.as_view(), name='user-login'),
    path('logout/', UserLogoutView.as_view(), name='user-logout'),
    
    # Problem endpoints
    path('problems/', ProblemListView.as_view(), name='problem-list'),
    path('problems/<int:id>/', ProblemDetailView.as_view(), name='problem-detail'),
    
    # Submission endpoints
    path('submit/', SubmissionCreateView.as_view(), name='submission-create'),
    path('submissions/', SubmissionListView.as_view(), name='submission-list'),
    path('submissions/<int:pk>/', SubmissionDetailView.as_view(), name='submission-detail'),
    
    # Dashboard & Leaderboard
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('leaderboard/', LeaderboardView.as_view(), name='leaderboard'),
]