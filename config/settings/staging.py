"""
Staging settings - similar to production but with some debug features
"""
from .production import *

DEBUG = False

# Allow slightly more permissive settings for testing
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='staging.robostar.in', cast=Csv())

# Email backend - can use console or real SMTP
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.console.EmailBackend')

# Logging - More verbose for staging
LOGGING['loggers']['django']['level'] = 'INFO'
