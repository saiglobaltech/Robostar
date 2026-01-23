"""
Service for creating audit logs
"""
import logging
from django.conf import settings
from .models import AuditLog

logger = logging.getLogger('audit_logs')


class AuditLogService:
    """Service for creating and querying audit logs"""
    
    @staticmethod
    def log_action(actor, action, resource_type, resource_id=None, details=None,
                   ip_address=None, user_agent=None, request_path=None, request_method=None):
        """
        Create an audit log entry
        
        Args:
            actor: User who performed the action
            action: Action performed (e.g., 'LOGIN', 'ORDER_CREATED', 'PRODUCT_UPDATED')
            resource_type: Type of resource affected (e.g., 'User', 'Order', 'Product')
            resource_id: ID of the resource
            details: Additional details as dictionary
            ip_address: IP address of the request
            user_agent: User agent string
            request_path: Request path
            request_method: HTTP method
        """
        try:
            log_entry = AuditLog.objects.create(
                actor=actor,
                actor_email=actor.email if actor else 'system',
                actor_ip=ip_address,
                action=action,
                resource_type=resource_type,
                resource_id=str(resource_id) if resource_id else None,
                details=details or {},
                user_agent=user_agent or '',
                request_path=request_path or '',
                request_method=request_method or '',
            )
            
            logger.info(
                f"Audit: {action} by {actor.email if actor else 'system'} "
                f"on {resource_type} {resource_id or ''}"
            )
            
            return log_entry
        except Exception as e:
            logger.error(f"Failed to create audit log: {e}")
            return None
    
    @staticmethod
    def log_from_request(request, action, resource_type, resource_id=None, details=None):
        """
        Create an audit log entry from a Django request object
        
        Args:
            request: Django request object
            action: Action performed
            resource_type: Type of resource affected
            resource_id: ID of the resource
            details: Additional details
        """
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        request_path = request.path
        request_method = request.method
        
        return AuditLogService.log_action(
            actor=request.user if request.user.is_authenticated else None,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent,
            request_path=request_path,
            request_method=request_method,
        )


def get_client_ip(request):
    """Get client IP from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
