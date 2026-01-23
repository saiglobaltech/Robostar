"""
Audit Log Model - Immutable audit trail
"""
import uuid
from django.db import models
from django.conf import settings


class AuditLog(models.Model):
    """
    Immutable audit log for all critical actions
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Who performed the action
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='audit_logs'
    )
    actor_email = models.EmailField()  # Store email for reference even if user is deleted
    actor_ip = models.GenericIPAddressField(null=True, blank=True)
    
    # What action was performed
    action = models.CharField(max_length=100, db_index=True)
    
    # What resource was affected
    resource_type = models.CharField(max_length=100, db_index=True)
    resource_id = models.CharField(max_length=255, null=True, blank=True)
    
    # Additional details (JSON)
    details = models.JSONField(default=dict, blank=True)
    
    # When
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    # Request metadata
    user_agent = models.TextField(blank=True)
    request_path = models.CharField(max_length=500, blank=True)
    request_method = models.CharField(max_length=10, blank=True)
    
    class Meta:
        db_table = 'audit_logs'
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['resource_type', 'timestamp']),
            models.Index(fields=['actor', 'timestamp']),
        ]
        # Make audit logs immutable
        permissions = [
            ('view_audit_log', 'Can view audit log'),
        ]
    
    def __str__(self):
        return f"{self.actor_email} - {self.action} - {self.timestamp}"
    
    def save(self, *args, **kwargs):
        """Override save to make logs append-only"""
        if self.pk:
            raise ValueError("Audit logs cannot be modified")
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        """Prevent deletion of audit logs"""
        raise ValueError("Audit logs cannot be deleted")
