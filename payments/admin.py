"""
Admin configuration for payments
"""
from django.contrib import admin
from .models import Payment, Refund


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Read-only admin for payments"""
    
    list_display = [
        'transaction_id',
        'order',
        'user',
        'amount',
        'payment_method',
        'status',
        'initiated_at',
    ]
    
    list_filter = ['status', 'payment_method', 'gateway', 'initiated_at']
    search_fields = ['transaction_id', 'order__order_number', 'user__email', 'gateway_transaction_id']
    readonly_fields = [
        'id',
        'transaction_id',
        'order',
        'user',
        'amount',
        'payment_method',
        'status',
        'gateway',
        'gateway_transaction_id',
        'gateway_response',
        'initiated_at',
        'completed_at',
        'failed_at',
        'failure_reason',
        'idempotency_key',
    ]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    """Read-only admin for refunds"""
    
    list_display = [
        'refund_id',
        'payment',
        'amount',
        'status',
        'initiated_by',
        'created_at',
    ]
    
    list_filter = ['status', 'created_at']
    search_fields = ['refund_id', 'payment__transaction_id', 'gateway_refund_id']
    readonly_fields = [
        'id',
        'refund_id',
        'payment',
        'amount',
        'reason',
        'status',
        'gateway_refund_id',
        'gateway_response',
        'initiated_by',
        'created_at',
        'completed_at',
    ]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
