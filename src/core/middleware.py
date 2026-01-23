"""
Custom middleware for security and logging
"""
import logging
from django.core.cache import cache
from django.http import JsonResponse
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger('django.security')


class RequestLoggingMiddleware:
    """Middleware to log all requests"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Log request
        logger.info(
            f"Request: {request.method} {request.path} from {self.get_client_ip(request)}"
        )
        
        response = self.get_response(request)
        
        # Log response status
        logger.info(
            f"Response: {request.method} {request.path} - Status {response.status_code}"
        )
        
        return response
    
    @staticmethod
    def get_client_ip(request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class RateLimitMiddleware:
    """Middleware for rate limiting authentication endpoints"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limit_paths = [
            '/api/v1/auth/login/',
            '/api/v1/auth/register/',
            '/api/v1/auth/forgot-password/',
            '/api/v1/auth/reset-password/',
        ]
    
    def __call__(self, request):
        # Check if path should be rate limited
        if any(request.path.startswith(path) for path in self.rate_limit_paths):
            ip = self.get_client_ip(request)
            cache_key = f"rate_limit:{ip}:{request.path}"
            
            # Get current count
            attempts = cache.get(cache_key, 0)
            
            # Check if rate limit exceeded
            max_attempts = getattr(settings, 'RATE_LIMIT_AUTH_ATTEMPTS', 5)
            if attempts >= max_attempts:
                logger.warning(
                    f"Rate limit exceeded for {ip} on {request.path}"
                )
                return JsonResponse(
                    {
                        'error': 'Rate limit exceeded',
                        'message': 'Too many requests. Please try again later.',
                    },
                    status=429
                )
            
            # Increment counter
            window = getattr(settings, 'RATE_LIMIT_AUTH_WINDOW', 300)
            cache.set(cache_key, attempts + 1, window)
        
        response = self.get_response(request)
        return response
    
    @staticmethod
    def get_client_ip(request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class AdminIPAllowlistMiddleware:
    """Middleware to restrict admin access by IP"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check if accessing admin
        if request.path.startswith('/admin/'):
            allowed_ips = getattr(settings, 'ADMIN_IP_ALLOWLIST', [])
            
            # If allowlist is empty, allow all (for development)
            if allowed_ips:
                client_ip = self.get_client_ip(request)
                
                if client_ip not in allowed_ips:
                    logger.warning(
                        f"Unauthorized admin access attempt from {client_ip}"
                    )
                    return JsonResponse(
                        {
                            'error': 'Forbidden',
                            'message': 'Access denied',
                        },
                        status=403
                    )
        
        response = self.get_response(request)
        return response
    
    @staticmethod
    def get_client_ip(request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
