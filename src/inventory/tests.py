"""
Tests for inventory management
"""
from django.test import TestCase
from decimal import Decimal

from inventory.models import Inventory, InventoryTransaction, TransactionType
from products.models import Product, ProductCategory
from users.models import User, UserRole


class InventoryModelTest(TestCase):
    """Test inventory model"""
    
    def setUp(self):
        self.category = ProductCategory.objects.create(name='Test Category')
        self.product = Product.objects.create(
            sku='TEST001',
            name='Test Product',
            category=self.category,
            price=Decimal('1000.00')
        )
    
    def test_create_inventory(self):
        """Test creating inventory record"""
        inventory = Inventory.objects.create(
            product=self.product,
            quantity=100,
            reorder_level=20
        )
        self.assertEqual(inventory.quantity, 100)
        self.assertEqual(inventory.available_quantity, 100)
    
    def test_inventory_is_low_stock(self):
        """Test low stock detection"""
        inventory = Inventory.objects.create(
            product=self.product,
            quantity=15,
            reorder_level=20
        )
        self.assertTrue(inventory.is_low_stock())


class InventoryTransactionTest(TestCase):
    """Test inventory transactions"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='admin@test.com',
            password='testpass123',
            role=UserRole.ADMIN
        )
        self.category = ProductCategory.objects.create(name='Test Category')
        self.product = Product.objects.create(
            sku='TEST001',
            name='Test Product',
            category=self.category,
            price=Decimal('1000.00')
        )
        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity=100
        )
    
    def test_create_transaction(self):
        """Test creating inventory transaction"""
        transaction = InventoryTransaction.objects.create(
            inventory=self.inventory,
            transaction_type=TransactionType.PURCHASE,
            quantity=50,
            performed_by=self.user,
            notes='Stock replenishment'
        )
        self.assertEqual(transaction.quantity, 50)
        self.assertEqual(transaction.transaction_type, TransactionType.PURCHASE)
