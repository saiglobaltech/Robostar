"""
Payment models - append-only for security
"""
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from core.models import UUIDModel, TimeStampedModel
from orders.models import Order


class PaymentStatus(models.TextChoices):
    """Payment status choices"""
    PENDING = 'PENDING', 'Pending'
    PROCESSING = 'PROCESSING', 'Processing'
    COMPLETED = 'COMPLETED', 'Completed'
    FAILED = 'FAILED', 'Failed'
    REFUNDED = 'REFUNDED', 'Refunded'
    CANCELLED = 'CANCELLED', 'Cancelled'


class PaymentMethod(models.TextChoices):
    """Payment method choices"""
    CREDIT_CARD = 'CREDIT_CARD', 'Credit Card'
    DEBIT_CARD = 'DEBIT_CARD', 'Debit Card'
    UPI = 'UPI', 'UPI'
    NET_BANKING = 'NET_BANKING', 'Net Banking'
    WALLET = 'WALLET', 'Wallet'
    COD = 'COD', 'Cash on Delivery'


class Payment(UUIDModel, TimeStampedModel):
    """
    Payment model - append-only, immutable after creation
    """
    
    # Transaction identification
    transaction_id = models.CharField(max_length=100, unique=True, db_index=True)
    
    # Order reference
    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name='payments'
    )
    
    # User
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='payments'
    )
    
    # Payment details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices
    )
    
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        db_index=True
    )
    
    # Gateway details
    gateway = models.CharField(max_length=50, blank=True)  # Razorpay, Stripe, etc.
    gateway_transaction_id = models.CharField(max_length=200, blank=True)
    gateway_response = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    initiated_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)
    
    # Failure details
    failure_reason = models.TextField(blank=True)
    
    # Idempotency
    idempotency_key = models.CharField(max_length=100, unique=True, db_index=True)
    
    class Meta:
        db_table = 'payments'
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['transaction_id', 'status']),
            models.Index(fields=['order', 'status']),
            models.Index(fields=['user', 'created_at']),
        ]
    
    def __str__(self):
        return f"Payment {self.transaction_id} - {self.status}"
    
    def save(self, *args, **kwargs):
        """Generate transaction ID if not exists"""
        if not self.transaction_id:
            self.transaction_id = self.generate_transaction_id()
        
        # Prevent modification after creation (append-only)
        if self.pk:
            raise ValueError("Payment records cannot be modified")
        
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_transaction_id():
        """Generate unique transaction ID"""
        import uuid
        import datetime
        timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        unique_part = uuid.uuid4().hex[:8].upper()
        return f"TXN-{timestamp}-{unique_part}"
    
    def delete(self, *args, **kwargs):
        """Prevent deletion of payment records"""
        raise ValueError("Payment records cannot be deleted")


class Refund(UUIDModel, TimeStampedModel):
    """
    Refund model - append-only
    """
    
    # Refund identification
    refund_id = models.CharField(max_length=100, unique=True, db_index=True)
    
    # Original payment
    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name='refunds'
    )
    
    # Refund details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    
    reason = models.TextField()
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('PROCESSING', 'Processing'),
            ('COMPLETED', 'Completed'),
            ('FAILED', 'Failed'),
        ],
        default='PENDING'
    )
    
    # Gateway details
    gateway_refund_id = models.CharField(max_length=200, blank=True)
    gateway_response = models.JSONField(default=dict, blank=True)
    
    # Who initiated
    initiated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='initiated_refunds'
    )
    
    # Timestamps
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'refunds'
        verbose_name = 'Refund'
        verbose_name_plural = 'Refunds'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Refund {self.refund_id} - {self.amount}"
    
    def save(self, *args, **kwargs):
        """Generate refund ID if not exists"""
        if not self.refund_id:
            self.refund_id = self.generate_refund_id()
        
        # Prevent modification after creation
        if self.pk:
            raise ValueError("Refund records cannot be modified")
        
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_refund_id():
        """Generate unique refund ID"""
        import uuid
        import datetime
        timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        unique_part = uuid.uuid4().hex[:8].upper()
        return f"REF-{timestamp}-{unique_part}"
    
    def delete(self, *args, **kwargs):
        """Prevent deletion of refund records"""
        raise ValueError("Refund records cannot be deleted")
