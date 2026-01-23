"""
Admin configuration for audit logs
"""
from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Read-only admin for audit logs"""
    
    list_display = [
        'timestamp',
        'actor_email',
        'action',
        'resource_type',
        'resource_id',
        'actor_ip',
    ]
    
    list_filter = [
        'action',
        'resource_type',
        'timestamp',
    ]
    
    search_fields = [
        'actor_email',
        'action',
        'resource_type',
        'resource_id',
        'actor_ip',
    ]
    
    readonly_fields = [
        'id',
        'actor',
        'actor_email',
        'actor_ip',
        'action',
        'resource_type',
        'resource_id',
        'details',
        'timestamp',
        'user_agent',
        'request_path',
        'request_method',
    ]
    
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        """Prevent manual creation of audit logs"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Prevent modification of audit logs"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of audit logs"""
        return False
