"""
URL configuration for auth_service app
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    register,
    login,
    logout,
    verify_email,
    forgot_password,
    reset_password,
)

urlpatterns = [
    path('register/', register, name='register'),
    path('login/', login, name='login'),
    path('logout/', logout, name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('verify-email/', verify_email, name='verify_email'),
    path('forgot-password/', forgot_password, name='forgot_password'),
    path('reset-password/', reset_password, name='reset_password'),
]
