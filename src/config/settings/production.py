"""
Production settings
"""
from .base import *

DEBUG = False

# Security Settings
SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=True, cast=bool)
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True

# Admin security
ADMIN_IP_ALLOWLIST = config('ADMIN_IP_ALLOWLIST', default='', cast=Csv())

# Logging - Ensure all security events are logged
LOGGING['handlers']['file']['level'] = 'ERROR'
LOGGING['loggers']['django']['level'] = 'WARNING'
LOGGING['loggers']['django.security']['level'] = 'INFO'

# Database connection pooling is already configured in base.py
# Ensure connection health checks are enabled
DATABASES['default']['CONN_HEALTH_CHECKS'] = True
