"""
Signals for users app
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from audit_logs.services import AuditLogService

User = get_user_model()


@receiver(post_save, sender=User)
def log_user_creation(sender, instance, created, **kwargs):
    """Log user creation events"""
    if created:
        AuditLogService.log_action(
            actor=instance,
            action='USER_CREATED',
            resource_type='User',
            resource_id=str(instance.id),
            details={'email': instance.email, 'role': instance.role}
        )
