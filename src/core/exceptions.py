"""
Custom exception handler for consistent error responses
"""
from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError
from django.http import Http404
from django.core.exceptions import PermissionDenied
import logging

logger = logging.getLogger('django')


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns consistent error responses
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    # Log the exception
    logger.error(f"Exception: {exc}", exc_info=True)
    
    if response is not None:
        # Customize the response data
        custom_response_data = {
            'error': True,
            'message': str(exc),
            'details': response.data if response.data else None,
        }
        
        response.data = custom_response_data
    
    return response


def get_error_response(message, errors=None, status_code=400):
    """
    Helper function to generate consistent error responses
    """
    return {
        'error': True,
        'message': message,
        'details': errors,
    }


def get_success_response(message, data=None):
    """
    Helper function to generate consistent success responses
    """
    return {
        'success': True,
        'message': message,
        'data': data,
    }
