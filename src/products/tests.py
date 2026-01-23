"""
Tests for product management
"""
from django.test import TestCase
from decimal import Decimal

from products.models import Product, ProductCategory
from users.models import User, UserRole


class ProductCategoryTest(TestCase):
    """Test product category model"""
    
    def test_create_category(self):
        """Test creating product category"""
        category = ProductCategory.objects.create(
            name='Wellness Products',
            description='Health and wellness items'
        )
        self.assertEqual(category.name, 'Wellness Products')
        self.assertTrue(category.is_active)
    
    def test_category_slug_auto_generated(self):
        """Test category slug is auto-generated"""
        category = ProductCategory.objects.create(
            name='Ayurvedic Herbs'
        )
        self.assertEqual(category.slug, 'ayurvedic-herbs')


class ProductModelTest(TestCase):
    """Test product model"""
    
    def setUp(self):
        self.category = ProductCategory.objects.create(
            name='Test Category'
        )
    
    def test_create_product(self):
        """Test creating product"""
        product = Product.objects.create(
            sku='HERB001',
            name='Ashwagandha Powder',
            category=self.category,
            price=Decimal('499.00'),
            description='Premium quality Ashwagandha'
        )
        self.assertEqual(product.sku, 'HERB001')
        self.assertTrue(product.is_active)
        self.assertFalse(product.is_deleted)
    
    def test_product_slug_auto_generated(self):
        """Test product slug is auto-generated"""
        product = Product.objects.create(
            sku='HERB001',
            name='Ashwagandha Powder',
            category=self.category,
            price=Decimal('499.00')
        )
        self.assertEqual(product.slug, 'ashwagandha-powder')
    
    def test_soft_delete_product(self):
        """Test soft deleting product"""
        product = Product.objects.create(
            sku='HERB001',
            name='Test Product',
            category=self.category,
            price=Decimal('499.00')
        )
        product.soft_delete()
        product.refresh_from_db()
        self.assertTrue(product.is_deleted)
        self.assertIsNotNone(product.deleted_at)
