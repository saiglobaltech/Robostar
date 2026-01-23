"""
RoboSTAR URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.http import JsonResponse
from rest_framework import permissions
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

def api_root(request):
    """API root endpoint"""
    return JsonResponse({
        'message': 'Welcome to RoboSTAR API',
        'version': '1.0.0',
        'endpoints': {
            'admin': '/admin/',
            'docs': '/api/docs/',
            'schema': '/api/schema/',
            'health': '/health/',
            'auth': '/api/v1/auth/',
            'users': '/api/v1/users/',
            'products': '/api/v1/products/',
            'inventory': '/api/v1/inventory/',
            'orders': '/api/v1/orders/',
            'payments': '/api/v1/payments/',
            'dashboard': '/api/v1/admin-dashboard/',
        }
    })

urlpatterns = [
    # Root
    path('', api_root, name='api-root'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API v1
    path('api/v1/auth/', include('auth_service.urls')),
    path('api/v1/users/', include('users.urls')),
    path('api/v1/products/', include('products.urls')),
    path('api/v1/inventory/', include('inventory.urls')),
    path('api/v1/orders/', include('orders.urls')),
    path('api/v1/payments/', include('payments.urls')),
    path('api/v1/admin-dashboard/', include('admin_dashboard.urls')),
    
    # Health check
    path('health/', include('core.urls')),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

# Customize admin site
admin.site.site_header = "RoboSTAR Admin"
admin.site.site_title = "RoboSTAR Admin Portal"
admin.site.index_title = "Welcome to RoboSTAR Administration"
