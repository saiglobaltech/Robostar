"""
Payment serializers
"""
from rest_framework import serializers
from .models import Payment, Refund


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for payments"""
    
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id',
            'transaction_id',
            'order',
            'order_number',
            'user',
            'user_email',
            'amount',
            'payment_method',
            'status',
            'gateway',
            'gateway_transaction_id',
            'initiated_at',
            'completed_at',
            'failed_at',
            'failure_reason',
        ]
        read_only_fields = [
            'id',
            'transaction_id',
            'status',
            'gateway_transaction_id',
            'initiated_at',
            'completed_at',
            'failed_at',
        ]


class PaymentCreateSerializer(serializers.Serializer):
    """Serializer for creating payments"""
    
    order_id = serializers.UUIDField(required=True)
    payment_method = serializers.ChoiceField(choices=Payment.payment_method.field.choices, required=True)
    idempotency_key = serializers.CharField(required=True, max_length=100)


class RefundSerializer(serializers.ModelSerializer):
    """Serializer for refunds"""
    
    payment_transaction_id = serializers.CharField(source='payment.transaction_id', read_only=True)
    initiated_by_email = serializers.EmailField(source='initiated_by.email', read_only=True)
    
    class Meta:
        model = Refund
        fields = [
            'id',
            'refund_id',
            'payment',
            'payment_transaction_id',
            'amount',
            'reason',
            'status',
            'gateway_refund_id',
            'initiated_by',
            'initiated_by_email',
            'created_at',
            'completed_at',
        ]
        read_only_fields = [
            'id',
            'refund_id',
            'status',
            'gateway_refund_id',
            'created_at',
            'completed_at',
        ]


class RefundCreateSerializer(serializers.Serializer):
    """Serializer for creating refunds"""
    
    payment_id = serializers.UUIDField(required=True)
    amount = serializers.DecimalField(required=True, max_digits=10, decimal_places=2, min_value=0)
    reason = serializers.CharField(required=True)
