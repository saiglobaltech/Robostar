"""
Views for user management
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils import timezone

from .serializers import (
    UserSerializer,
    UserProfileUpdateSerializer,
    AdminUserSerializer,
    ChangePasswordSerializer
)
from core.permissions import IsAdmin, IsOwnerOrAdmin

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for user management
    - Customers can view/update their own profile
    - Admins can view/update all users
    """
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return UserProfileUpdateSerializer
        elif self.request.user.is_admin():
            return AdminUserSerializer
        return UserSerializer
    
    def get_queryset(self):
        """Filter queryset based on user role"""
        if self.request.user.is_admin():
            return User.objects.all()
        # Regular users can only see themselves
        return User.objects.filter(id=self.request.user.id)
    
    def get_permissions(self):
        """Set permissions based on action"""
        if self.action in ['list', 'destroy']:
            permission_classes = [IsAuthenticated, IsAdmin]
        elif self.action in ['retrieve', 'update', 'partial_update']:
            permission_classes = [IsAuthenticated, IsOwnerOrAdmin]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user profile"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def change_password(self, request):
        """Change user password"""
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        
        # Verify old password
        if not user.check_password(serializer.validated_data['old_password']):
            return Response(
                {'old_password': 'Incorrect password'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate new password
        try:
            validate_password(serializer.validated_data['new_password'], user)
        except ValidationError as e:
            return Response(
                {'new_password': list(e.messages)},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Set new password
        user.set_password(serializer.validated_data['new_password'])
        user.password_changed_at = timezone.now()
        user.save(update_fields=['password', 'password_changed_at'])
        
        return Response(
            {'message': 'Password changed successfully'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsAdmin])
    def unlock_account(self, request, pk=None):
        """Admin action to unlock a user account"""
        user = self.get_object()
        user.reset_failed_login()
        
        return Response(
            {'message': f'Account {user.email} has been unlocked'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsAdmin])
    def deactivate(self, request, pk=None):
        """Admin action to deactivate a user account"""
        user = self.get_object()
        
        if user.is_admin():
            return Response(
                {'error': 'Cannot deactivate admin accounts'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.is_active = False
        user.save(update_fields=['is_active'])
        
        return Response(
            {'message': f'Account {user.email} has been deactivated'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsAdmin])
    def activate(self, request, pk=None):
        """Admin action to activate a user account"""
        user = self.get_object()
        user.is_active = True
        user.save(update_fields=['is_active'])
        
        return Response(
            {'message': f'Account {user.email} has been activated'},
            status=status.HTTP_200_OK
        )
