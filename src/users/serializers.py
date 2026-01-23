"""
Serializers for User model
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Standard user serializer for safe user data exposure"""
    
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'full_name',
            'phone_number',
            'role',
            'is_active',
            'is_verified',
            'date_joined',
        ]
        read_only_fields = [
            'id',
            'email',
            'role',
            'is_active',
            'is_verified',
            'date_joined',
        ]


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for user profile updates"""
    
    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'phone_number',
        ]


class AdminUserSerializer(serializers.ModelSerializer):
    """Admin serializer with extended fields"""
    
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    is_account_locked = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'full_name',
            'phone_number',
            'role',
            'is_active',
            'is_verified',
            'is_staff',
            'last_login',
            'last_login_ip',
            'failed_login_attempts',
            'account_locked_until',
            'is_account_locked',
            'date_joined',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'last_login',
            'last_login_ip',
            'failed_login_attempts',
            'account_locked_until',
            'date_joined',
            'updated_at',
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change"""
    
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True)
    confirm_password = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': 'Passwords do not match'
            })
        
        if attrs['old_password'] == attrs['new_password']:
            raise serializers.ValidationError({
                'new_password': 'New password must be different from old password'
            })
        
        return attrs
