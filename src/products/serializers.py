"""
Product serializers
"""
from rest_framework import serializers
from .models import Product, ProductCategory


class ProductCategorySerializer(serializers.ModelSerializer):
    """Serializer for product categories"""
    
    class Meta:
        model = ProductCategory
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class ProductSerializer(serializers.ModelSerializer):
    """Serializer for products"""
    
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_on_sale = serializers.BooleanField(read_only=True)
    discount_percentage = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id',
            'sku',
            'name',
            'slug',
            'description',
            'short_description',
            'category',
            'category_name',
            'price',
            'compare_at_price',
            'is_on_sale',
            'discount_percentage',
            'image_url',
            'additional_images',
            'is_active',
            'is_featured',
            'meta_title',
            'meta_description',
            'attributes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product lists"""
    
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_on_sale = serializers.BooleanField(read_only=True)
    discount_percentage = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id',
            'sku',
            'name',
            'slug',
            'short_description',
            'category_name',
            'price',
            'compare_at_price',
            'is_on_sale',
            'discount_percentage',
            'image_url',
            'is_featured',
        ]
