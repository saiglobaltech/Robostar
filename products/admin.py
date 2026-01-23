"""
Admin configuration for products
"""
from django.contrib import admin
from .models import Product, ProductCategory


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    """Admin for product categories"""
    
    list_display = ['name', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin for products"""
    
    list_display = [
        'sku',
        'name',
        'category',
        'price',
        'is_active',
        'is_featured',
        'is_deleted',
        'created_at',
    ]
    
    list_filter = [
        'is_active',
        'is_featured',
        'is_deleted',
        'category',
        'created_at',
    ]
    
    search_fields = ['sku', 'name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['id', 'created_at', 'updated_at', 'deleted_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('sku', 'name', 'slug', 'category', 'description', 'short_description')
        }),
        ('Pricing', {
            'fields': ('price', 'compare_at_price')
        }),
        ('Media', {
            'fields': ('image_url', 'additional_images')
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured', 'is_deleted', 'deleted_at')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description')
        }),
        ('Additional', {
            'fields': ('attributes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
