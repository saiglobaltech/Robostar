"""
Tests for core utilities and middleware
"""
from django.test import TestCase, RequestFactory
from django.contrib.auth.models import AnonymousUser
from unittest.mock import Mock, patch

from core.middleware import RequestLoggingMiddleware
from users.models import User, UserRole


class RequestLoggingMiddlewareTest(TestCase):
    """Test request logging middleware"""
    
    def setUp(self):
        self.factory = RequestFactory()
        self.middleware = RequestLoggingMiddleware(get_response=Mock())
        self.user = User.objects.create_user(
            email='test@test.com',
            password='testpass123'
        )
    
    def test_middleware_logs_authenticated_request(self):
        """Test middleware logs request for authenticated user"""
        request = self.factory.get('/api/test/')
        request.user = self.user
        
        with patch('audit_logs.services.AuditLogService.log_request'):
            self.middleware(request)
    
    def test_middleware_handles_anonymous_request(self):
        """Test middleware handles anonymous user request"""
        request = self.factory.get('/api/test/')
        request.user = AnonymousUser()
        
        # Should not raise exception
        self.middleware(request)
