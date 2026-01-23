"""
Authentication views with security controls
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from django.contrib.auth import get_user_model
from django.conf import settings
from django.utils import timezone
from datetime import timedelta

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    EmailVerificationSerializer,
    ForgotPasswordSerializer,
    ResetPasswordSerializer,
)
from audit_logs.services import AuditLogService
from core.utils import generate_token, get_client_ip, send_email

User = get_user_model()


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    Register a new user account
    Sends email verification
    """
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    # Create user
    user = serializer.save()
    
    # Generate email verification token
    token = generate_token()
    user.email_verification_token = token
    user.email_verification_sent_at = timezone.now()
    user.save(update_fields=['email_verification_token', 'email_verification_sent_at'])
    
    # Send verification email
    # TODO: Implement actual email sending
    verification_link = f"{request.build_absolute_uri('/api/v1/auth/verify-email/')}?token={token}"
    
    # Log the action
    AuditLogService.log_from_request(
        request,
        action='USER_REGISTERED',
        resource_type='User',
        resource_id=user.id,
        details={'email': user.email}
    )
    
    return Response({
        'success': True,
        'message': 'Registration successful. Please check your email to verify your account.',
        'data': {
            'email': user.email,
            'verification_link': verification_link,  # Remove in production
        }
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Login user and return JWT tokens
    Implements account lockout and failed login tracking
    """
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    email = serializer.validated_data['email']
    password = serializer.validated_data['password']
    
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        AuditLogService.log_from_request(
            request,
            action='LOGIN_FAILED',
            resource_type='User',
            details={'email': email, 'reason': 'user_not_found'}
        )
        return Response({
            'error': True,
            'message': 'Invalid credentials'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Check if account is locked
    if user.is_account_locked:
        AuditLogService.log_from_request(
            request,
            action='LOGIN_FAILED',
            resource_type='User',
            resource_id=user.id,
            details={'email': email, 'reason': 'account_locked'}
        )
        return Response({
            'error': True,
            'message': 'Account is locked. Please try again later.'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Check if account is active
    if not user.is_active:
        AuditLogService.log_from_request(
            request,
            action='LOGIN_FAILED',
            resource_type='User',
            resource_id=user.id,
            details={'email': email, 'reason': 'account_inactive'}
        )
        return Response({
            'error': True,
            'message': 'Account is inactive'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Verify password
    if not user.check_password(password):
        user.increment_failed_login()
        
        # Lock account if too many failed attempts
        if user.failed_login_attempts >= settings.ACCOUNT_LOCKOUT_ATTEMPTS:
            user.lock_account(settings.ACCOUNT_LOCKOUT_DURATION)
            message = 'Account has been locked due to too many failed login attempts'
        else:
            attempts_remaining = settings.ACCOUNT_LOCKOUT_ATTEMPTS - user.failed_login_attempts
            message = f'Invalid credentials. {attempts_remaining} attempts remaining.'
        
        AuditLogService.log_from_request(
            request,
            action='LOGIN_FAILED',
            resource_type='User',
            resource_id=user.id,
            details={'email': email, 'reason': 'invalid_password', 'attempts': user.failed_login_attempts}
        )
        
        return Response({
            'error': True,
            'message': message
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Check if email is verified
    if not user.is_verified:
        return Response({
            'error': True,
            'message': 'Please verify your email before logging in'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Successful login - reset failed attempts
    user.reset_failed_login()
    user.update_last_login_ip(get_client_ip(request))
    
    # Generate tokens
    refresh = RefreshToken.for_user(user)
    
    AuditLogService.log_from_request(
        request,
        action='LOGIN_SUCCESS',
        resource_type='User',
        resource_id=user.id,
        details={'email': email}
    )
    
    return Response({
        'success': True,
        'message': 'Login successful',
        'data': {
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id': str(user.id),
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            }
        }
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """
    Logout user and blacklist refresh token
    """
    try:
        refresh_token = request.data.get('refresh')
        
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        
        AuditLogService.log_from_request(
            request,
            action='LOGOUT',
            resource_type='User',
            resource_id=request.user.id
        )
        
        return Response({
            'success': True,
            'message': 'Logout successful'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': True,
            'message': 'Invalid token'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_email(request):
    """
    Verify user email with token
    """
    serializer = EmailVerificationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    token = serializer.validated_data['token']
    
    try:
        user = User.objects.get(email_verification_token=token)
        
        # Check if token is expired (24 hours)
        if user.email_verification_sent_at:
            expiry_time = user.email_verification_sent_at + timedelta(hours=24)
            if timezone.now() > expiry_time:
                return Response({
                    'error': True,
                    'message': 'Verification token has expired'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify email
        user.is_verified = True
        user.email_verification_token = None
        user.email_verification_sent_at = None
        user.save(update_fields=['is_verified', 'email_verification_token', 'email_verification_sent_at'])
        
        AuditLogService.log_from_request(
            request,
            action='EMAIL_VERIFIED',
            resource_type='User',
            resource_id=user.id
        )
        
        return Response({
            'success': True,
            'message': 'Email verified successfully'
        }, status=status.HTTP_200_OK)
    
    except User.DoesNotExist:
        return Response({
            'error': True,
            'message': 'Invalid verification token'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def forgot_password(request):
    """
    Send password reset email
    """
    serializer = ForgotPasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    email = serializer.validated_data['email']
    
    try:
        user = User.objects.get(email=email)
        
        # Generate reset token
        token = generate_token()
        user.password_reset_token = token
        user.password_reset_sent_at = timezone.now()
        user.save(update_fields=['password_reset_token', 'password_reset_sent_at'])
        
        # Send reset email
        # TODO: Implement actual email sending
        reset_link = f"{request.build_absolute_uri('/api/v1/auth/reset-password/')}?token={token}"
        
        AuditLogService.log_from_request(
            request,
            action='PASSWORD_RESET_REQUESTED',
            resource_type='User',
            resource_id=user.id
        )
        
        return Response({
            'success': True,
            'message': 'Password reset link sent to your email',
            'data': {
                'reset_link': reset_link,  # Remove in production
            }
        }, status=status.HTTP_200_OK)
    
    except User.DoesNotExist:
        # Don't reveal if email exists
        return Response({
            'success': True,
            'message': 'If an account exists with that email, a password reset link has been sent'
        }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    """
    Reset password with token
    """
    serializer = ResetPasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    token = serializer.validated_data['token']
    password = serializer.validated_data['password']
    
    try:
        user = User.objects.get(password_reset_token=token)
        
        # Check if token is expired (1 hour)
        if user.password_reset_sent_at:
            expiry_time = user.password_reset_sent_at + timedelta(hours=1)
            if timezone.now() > expiry_time:
                return Response({
                    'error': True,
                    'message': 'Reset token has expired'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # Reset password
        user.set_password(password)
        user.password_reset_token = None
        user.password_reset_sent_at = None
        user.password_changed_at = timezone.now()
        user.save(update_fields=['password', 'password_reset_token', 'password_reset_sent_at', 'password_changed_at'])
        
        AuditLogService.log_from_request(
            request,
            action='PASSWORD_RESET',
            resource_type='User',
            resource_id=user.id
        )
        
        return Response({
            'success': True,
            'message': 'Password reset successfully'
        }, status=status.HTTP_200_OK)
    
    except User.DoesNotExist:
        return Response({
            'error': True,
            'message': 'Invalid reset token'
        }, status=status.HTTP_400_BAD_REQUEST)
