"""
Tests for audit logs
"""
from django.test import TestCase
from audit_logs.models import AuditLog, AuditLogAction
from audit_logs.services import AuditLogService
from users.models import User, UserRole


class AuditLogModelTest(TestCase):
    """Test audit log model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@test.com',
            password='testpass123'
        )
    
    def test_create_audit_log(self):
        """Test creating audit log entry"""
        log = AuditLog.objects.create(
            user=self.user,
            action=AuditLogAction.USER_LOGIN,
            resource_type='User',
            resource_id=str(self.user.id),
            ip_address='127.0.0.1'
        )
        self.assertEqual(log.user, self.user)
        self.assertEqual(log.action, AuditLogAction.USER_LOGIN)


class AuditLogServiceTest(TestCase):
    """Test audit log service"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@test.com',
            password='testpass123'
        )
        self.service = AuditLogService()
    
    def test_log_action(self):
        """Test logging an action"""
        log = self.service.log_action(
            user=self.user,
            action=AuditLogAction.USER_LOGIN,
            resource_type='User',
            resource_id=str(self.user.id),
            ip_address='127.0.0.1'
        )
        self.assertIsNotNone(log)
        self.assertEqual(log.user, self.user)
