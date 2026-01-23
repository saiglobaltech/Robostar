"""
Product views with RBAC
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q, F

from .models import Product, ProductCategory
from .serializers import (
    ProductSerializer,
    ProductListSerializer,
    ProductCategorySerializer,
)
from core.permissions import IsAdmin, ReadOnly
from audit_logs.services import AuditLogService


class ProductCategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for product categories
    - Public read access
    - Admin-only write access
    """
    queryset = ProductCategory.objects.filter(is_active=True)
    serializer_class = ProductCategorySerializer
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    
    def get_permissions(self):
        """Public read, admin write"""
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated, IsAdmin]
        return [permission() for permission in permission_classes]
    
    def perform_create(self, serializer):
        """Log category creation"""
        category = serializer.save()
        AuditLogService.log_from_request(
            self.request,
            action='CATEGORY_CREATED',
            resource_type='ProductCategory',
            resource_id=category.id,
            details={'name': category.name}
        )
    
    def perform_update(self, serializer):
        """Log category update"""
        category = serializer.save()
        AuditLogService.log_from_request(
            self.request,
            action='CATEGORY_UPDATED',
            resource_type='ProductCategory',
            resource_id=category.id,
            details={'name': category.name}
        )


class ProductViewSet(viewsets.ModelViewSet):
    """
    ViewSet for products
    - Public read access for active products
    - Admin-only write access
    """
    queryset = Product.objects.filter(is_deleted=False)
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'sku', 'description']
    ordering_fields = ['name', 'price', 'created_at']
    lookup_field = 'slug'
    
    def get_serializer_class(self):
        """Use lightweight serializer for list view"""
        if self.action == 'list':
            return ProductListSerializer
        return ProductSerializer
    
    def get_queryset(self):
        """Filter queryset based on user role"""
        queryset = super().get_queryset()
        
        # Non-admin users only see active products
        if not (self.request.user.is_authenticated and self.request.user.is_admin()):
            queryset = queryset.filter(is_active=True)
        
        # Filter by category
        category_slug = self.request.query_params.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Filter by featured
        featured = self.request.query_params.get('featured')
        if featured == 'true':
            queryset = queryset.filter(is_featured=True)
        
        # Filter by on sale
        on_sale = self.request.query_params.get('on_sale')
        if on_sale == 'true':
            queryset = queryset.filter(
                compare_at_price__isnull=False,
                compare_at_price__gt=F('price')
            )
        
        return queryset
    
    def get_permissions(self):
        """Public read, admin write"""
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated, IsAdmin]
        return [permission() for permission in permission_classes]
    
    def perform_create(self, serializer):
        """Log product creation"""
        product = serializer.save()
        AuditLogService.log_from_request(
            self.request,
            action='PRODUCT_CREATED',
            resource_type='Product',
            resource_id=product.id,
            details={'sku': product.sku, 'name': product.name}
        )
    
    def perform_update(self, serializer):
        """Log product update"""
        product = serializer.save()
        AuditLogService.log_from_request(
            self.request,
            action='PRODUCT_UPDATED',
            resource_type='Product',
            resource_id=product.id,
            details={'sku': product.sku, 'name': product.name}
        )
    
    def perform_destroy(self, instance):
        """Soft delete product"""
        instance.soft_delete()
        AuditLogService.log_from_request(
            self.request,
            action='PRODUCT_DELETED',
            resource_type='Product',
            resource_id=instance.id,
            details={'sku': instance.sku, 'name': instance.name}
        )
