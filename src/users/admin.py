"""
Admin configuration for users app
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom admin for User model"""
    
    list_display = [
        'email',
        'first_name',
        'last_name',
        'role',
        'is_active',
        'is_verified',
        'is_staff',
        'date_joined',
        'last_login',
    ]
    
    list_filter = [
        'role',
        'is_active',
        'is_verified',
        'is_staff',
        'is_superuser',
        'date_joined',
    ]
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'phone_number')}),
        (_('Permissions'), {
            'fields': ('role', 'is_active', 'is_verified', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Security'), {
            'fields': ('last_login_ip', 'failed_login_attempts', 'account_locked_until'),
        }),
        (_('Important dates'), {
            'fields': ('last_login', 'date_joined', 'password_changed_at'),
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'role', 'first_name', 'last_name'),
        }),
    )
    
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-date_joined']
    filter_horizontal = ['groups', 'user_permissions']
    readonly_fields = ['date_joined', 'last_login', 'password_changed_at']
    
    def get_readonly_fields(self, request, obj=None):
        """Make certain fields readonly for existing users"""
        if obj:  # editing an existing object
            return self.readonly_fields + ['email']
        return self.readonly_fields
