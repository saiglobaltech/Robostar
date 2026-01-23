"""
Inventory serializers
"""
from rest_framework import serializers
from .models import Inventory, InventoryTransaction


class InventorySerializer(serializers.ModelSerializer):
    """Serializer for inventory"""
    
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    available_quantity = serializers.IntegerField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Inventory
        fields = [
            'id',
            'product',
            'product_sku',
            'product_name',
            'quantity',
            'reserved_quantity',
            'available_quantity',
            'low_stock_threshold',
            'is_low_stock',
            'is_in_stock',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'reserved_quantity', 'created_at', 'updated_at']


class InventoryUpdateSerializer(serializers.Serializer):
    """Serializer for inventory updates"""
    
    quantity = serializers.IntegerField(required=True, min_value=1)
    notes = serializers.CharField(required=False, allow_blank=True)


class InventoryTransactionSerializer(serializers.ModelSerializer):
    """Serializer for inventory transactions"""
    
    product_sku = serializers.CharField(source='inventory.product.sku', read_only=True)
    performed_by_email = serializers.EmailField(source='performed_by.email', read_only=True)
    
    class Meta:
        model = InventoryTransaction
        fields = [
            'id',
            'inventory',
            'product_sku',
            'transaction_type',
            'quantity',
            'quantity_before',
            'quantity_after',
            'reserved_before',
            'reserved_after',
            'reference_id',
            'reference_type',
            'performed_by',
            'performed_by_email',
            'notes',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']
