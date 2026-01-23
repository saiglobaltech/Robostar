"""
Tests for order management
"""
from django.test import TestCase
from decimal import Decimal

from orders.models import Order, OrderItem, OrderStatus
from products.models import Product, ProductCategory
from users.models import User, UserRole


class OrderModelTest(TestCase):
    """Test order model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='customer@test.com',
            password='testpass123',
            role=UserRole.CUSTOMER
        )
        self.category = ProductCategory.objects.create(name='Test Category')
        self.product = Product.objects.create(
            sku='TEST001',
            name='Test Product',
            category=self.category,
            price=Decimal('1000.00')
        )
    
    def test_create_order(self):
        """Test creating an order"""
        order = Order.objects.create(
            user=self.user,
            customer_email=self.user.email,
            customer_phone='+919876543210',
            status=OrderStatus.PENDING
        )
        self.assertIsNotNone(order.order_number)
        self.assertEqual(order.status, OrderStatus.PENDING)
    
    def test_order_total_calculation(self):
        """Test order total is calculated correctly"""
        order = Order.objects.create(
            user=self.user,
            customer_email=self.user.email,
            status=OrderStatus.PENDING,
            subtotal=Decimal('1000.00'),
            tax=Decimal('180.00'),
            shipping=Decimal('50.00')
        )
        self.assertEqual(order.total, Decimal('1230.00'))


class OrderItemTest(TestCase):
    """Test order item model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='customer@test.com',
            password='testpass123'
        )
        self.category = ProductCategory.objects.create(name='Test Category')
        self.product = Product.objects.create(
            sku='TEST001',
            name='Test Product',
            category=self.category,
            price=Decimal('1000.00')
        )
        self.order = Order.objects.create(
            user=self.user,
            customer_email=self.user.email,
            status=OrderStatus.PENDING
        )
    
    def test_create_order_item(self):
        """Test creating order item"""
        item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            product_name=self.product.name,
            product_sku=self.product.sku,
            unit_price=self.product.price,
            quantity=2
        )
        self.assertEqual(item.total_price, Decimal('2000.00'))
