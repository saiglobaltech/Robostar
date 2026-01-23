"""
Custom permissions for RBAC
"""
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Permission class for Admin users"""
    
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_admin()
        )


class IsOperations(BasePermission):
    """Permission class for Operations users"""
    
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            (request.user.is_operations() or request.user.is_admin())
        )


class IsCustomer(BasePermission):
    """Permission class for Customer users"""
    
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_customer()
        )


class IsOwner(BasePermission):
    """Permission class to check if user is the owner of the object"""
    
    def has_object_permission(self, request, view, obj):
        # Assume obj has a 'user' field
        return obj.user == request.user


class IsOwnerOrAdmin(BasePermission):
    """Permission class to check if user is owner or admin"""
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin():
            return True
        
        # Check if object is the user themselves (for user profile)
        if hasattr(obj, 'id') and obj.id == request.user.id:
            return True
        
        # Check if object has a user field
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False


class ReadOnly(BasePermission):
    """Permission class for read-only access"""
    
    def has_permission(self, request, view):
        return request.method in ['GET', 'HEAD', 'OPTIONS']


class IsVerified(BasePermission):
    """Permission class to check if user email is verified"""
    
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_verified
        )
