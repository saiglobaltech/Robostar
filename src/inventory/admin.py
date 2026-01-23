"""
Admin configuration for inventory
"""
from django.contrib import admin
from .models import Inventory, InventoryTransaction


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    """Admin for inventory"""
    
    list_display = [
        'product',
        'quantity',
        'reserved_quantity',
        'available_quantity',
        'low_stock_threshold',
        'is_low_stock',
        'is_in_stock',
        'updated_at',
    ]
    
    list_filter = ['created_at', 'updated_at']
    search_fields = ['product__sku', 'product__name']
    readonly_fields = ['id', 'created_at', 'updated_at', 'available_quantity', 'is_low_stock', 'is_in_stock']
    
    def available_quantity(self, obj):
        return obj.available_quantity
    
    def is_low_stock(self, obj):
        return obj.is_low_stock
    is_low_stock.boolean = True
    
    def is_in_stock(self, obj):
        return obj.is_in_stock
    is_in_stock.boolean = True


@admin.register(InventoryTransaction)
class InventoryTransactionAdmin(admin.ModelAdmin):
    """Read-only admin for inventory transactions"""
    
    list_display = [
        'created_at',
        'inventory',
        'transaction_type',
        'quantity',
        'performed_by',
    ]
    
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['inventory__product__sku', 'reference_id', 'performed_by__email']
    readonly_fields = [
        'id',
        'inventory',
        'transaction_type',
        'quantity',
        'quantity_before',
        'quantity_after',
        'reserved_before',
        'reserved_after',
        'reference_id',
        'reference_type',
        'performed_by',
        'notes',
        'created_at',
    ]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
