"""
Order serializers
"""
from rest_framework import serializers
from .models import Order, OrderItem, OrderStatusHistory
from products.models import Product


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for order items"""
    
    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product',
            'product_name',
            'product_sku',
            'product_image',
            'unit_price',
            'quantity',
            'total_price',
        ]
        read_only_fields = ['id', 'total_price']


class OrderItemCreateSerializer(serializers.Serializer):
    """Serializer for creating order items"""
    
    product_id = serializers.UUIDField(required=True)
    quantity = serializers.IntegerField(required=True, min_value=1)


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for orders"""
    
    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id',
            'order_number',
            'user',
            'user_email',
            'status',
            'subtotal',
            'tax',
            'shipping',
            'discount',
            'total',
            'shipping_address',
            'billing_address',
            'customer_email',
            'customer_phone',
            'customer_notes',
            'admin_notes',
            'items',
            'created_at',
            'confirmed_at',
            'shipped_at',
            'delivered_at',
            'cancelled_at',
        ]
        read_only_fields = [
            'id',
            'order_number',
            'user',
            'subtotal',
            'tax',
            'total',
            'created_at',
            'confirmed_at',
            'shipped_at',
            'delivered_at',
            'cancelled_at',
        ]


class OrderCreateSerializer(serializers.Serializer):
    """Serializer for creating orders"""
    
    items = OrderItemCreateSerializer(many=True, required=True)
    shipping_address = serializers.JSONField(required=True)
    billing_address = serializers.JSONField(required=True)
    customer_notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_items(self, value):
        """Validate that items list is not empty"""
        if not value:
            raise serializers.ValidationError("Order must have at least one item")
        return value


class OrderStatusUpdateSerializer(serializers.Serializer):
    """Serializer for updating order status"""
    
    status = serializers.ChoiceField(choices=OrderStatusHistory.from_status.field.choices, required=True)
    notes = serializers.CharField(required=False, allow_blank=True)


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    """Serializer for order status history"""
    
    changed_by_email = serializers.EmailField(source='changed_by.email', read_only=True)
    
    class Meta:
        model = OrderStatusHistory
        fields = [
            'id',
            'from_status',
            'to_status',
            'changed_by',
            'changed_by_email',
            'notes',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']
