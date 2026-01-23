"""
Inventory models with race condition protection
"""
from django.db import models, transaction
from django.core.validators import MinValueValidator
from core.models import UUIDModel, TimeStampedModel
from products.models import Product


class Inventory(UUIDModel, TimeStampedModel):
    """
    Inventory model with concurrency control
    """
    
    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name='inventory'
    )
    
    # Stock levels
    quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    reserved_quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    
    # Thresholds
    low_stock_threshold = models.IntegerField(default=10)
    
    class Meta:
        db_table = 'inventory'
        verbose_name = 'Inventory'
        verbose_name_plural = 'Inventories'
    
    def __str__(self):
        return f"{self.product.sku} - Stock: {self.available_quantity}"
    
    @property
    def available_quantity(self):
        """Get available quantity (not reserved)"""
        return self.quantity - self.reserved_quantity
    
    @property
    def is_low_stock(self):
        """Check if stock is low"""
        return self.available_quantity <= self.low_stock_threshold
    
    @property
    def is_in_stock(self):
        """Check if product is in stock"""
        return self.available_quantity > 0
    
    @transaction.atomic
    def reserve_stock(self, quantity):
        """
        Reserve stock for order
        Uses select_for_update to prevent race conditions
        """
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        # Lock the row for update
        inventory = Inventory.objects.select_for_update().get(pk=self.pk)
        
        if inventory.available_quantity < quantity:
            raise ValueError(f"Insufficient stock. Available: {inventory.available_quantity}")
        
        inventory.reserved_quantity += quantity
        inventory.save(update_fields=['reserved_quantity'])
        
        return True
    
    @transaction.atomic
    def release_stock(self, quantity):
        """
        Release reserved stock (e.g., when order is cancelled)
        """
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        inventory = Inventory.objects.select_for_update().get(pk=self.pk)
        
        if inventory.reserved_quantity < quantity:
            raise ValueError(f"Cannot release more than reserved: {inventory.reserved_quantity}")
        
        inventory.reserved_quantity -= quantity
        inventory.save(update_fields=['reserved_quantity'])
        
        return True
    
    @transaction.atomic
    def confirm_stock(self, quantity):
        """
        Confirm stock removal (e.g., when order is shipped)
        Reduces both quantity and reserved_quantity
        """
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        inventory = Inventory.objects.select_for_update().get(pk=self.pk)
        
        if inventory.reserved_quantity < quantity:
            raise ValueError(f"Cannot confirm more than reserved: {inventory.reserved_quantity}")
        
        if inventory.quantity < quantity:
            raise ValueError(f"Insufficient total stock: {inventory.quantity}")
        
        inventory.quantity -= quantity
        inventory.reserved_quantity -= quantity
        inventory.save(update_fields=['quantity', 'reserved_quantity'])
        
        return True
    
    @transaction.atomic
    def add_stock(self, quantity):
        """
        Add stock to inventory
        """
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        inventory = Inventory.objects.select_for_update().get(pk=self.pk)
        inventory.quantity += quantity
        inventory.save(update_fields=['quantity'])
        
        return True


class InventoryTransaction(UUIDModel, TimeStampedModel):
    """
    Track all inventory changes for audit trail
    """
    
    TRANSACTION_TYPES = [
        ('ADD', 'Stock Added'),
        ('REMOVE', 'Stock Removed'),
        ('RESERVE', 'Stock Reserved'),
        ('RELEASE', 'Stock Released'),
        ('CONFIRM', 'Stock Confirmed'),
        ('ADJUST', 'Stock Adjusted'),
    ]
    
    inventory = models.ForeignKey(
        Inventory,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    quantity = models.IntegerField()
    
    # Before and after quantities for audit
    quantity_before = models.IntegerField()
    quantity_after = models.IntegerField()
    reserved_before = models.IntegerField()
    reserved_after = models.IntegerField()
    
    # Reference to order if applicable
    reference_id = models.CharField(max_length=255, blank=True)
    reference_type = models.CharField(max_length=100, blank=True)
    
    # Who made the change
    performed_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='inventory_transactions'
    )
    
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'inventory_transactions'
        verbose_name = 'Inventory Transaction'
        verbose_name_plural = 'Inventory Transactions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['inventory', 'created_at']),
            models.Index(fields=['transaction_type', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.transaction_type} - {self.quantity} units - {self.created_at}"
