"""
Admin configuration for orders
"""
from django.contrib import admin
from .models import Order, OrderItem, OrderStatusHistory


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'product_name', 'product_sku', 'unit_price', 'quantity', 'total_price']
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for orders"""
    
    list_display = [
        'order_number',
        'user',
        'status',
        'total',
        'created_at',
    ]
    
    list_filter = ['status', 'created_at']
    search_fields = ['order_number', 'user__email', 'customer_email']
    readonly_fields = [
        'id',
        'order_number',
        'user',
        'subtotal',
        'tax',
        'shipping',
        'discount',
        'total',
        'created_at',
        'updated_at',
        'confirmed_at',
        'shipped_at',
        'delivered_at',
        'cancelled_at',
    ]
    
    inlines = [OrderItemInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'user', 'status')
        }),
        ('Pricing', {
            'fields': ('subtotal', 'tax', 'shipping', 'discount', 'total')
        }),
        ('Addresses', {
            'fields': ('shipping_address', 'billing_address')
        }),
        ('Contact', {
            'fields': ('customer_email', 'customer_phone')
        }),
        ('Notes', {
            'fields': ('customer_notes', 'admin_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'confirmed_at', 'shipped_at', 'delivered_at', 'cancelled_at')
        }),
    )


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    """Read-only admin for order status history"""
    
    list_display = ['order', 'from_status', 'to_status', 'changed_by', 'created_at']
    list_filter = ['from_status', 'to_status', 'created_at']
    search_fields = ['order__order_number', 'changed_by__email']
    readonly_fields = ['order', 'from_status', 'to_status', 'changed_by', 'notes', 'created_at']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
