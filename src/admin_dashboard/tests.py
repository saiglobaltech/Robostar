"""
Tests for admin dashboard
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status

from users.models import User, UserRole
from orders.models import Order, OrderStatus
from products.models import Product, ProductCategory


class DashboardStatsAPITest(APITestCase):
    """Test dashboard statistics endpoint"""
    
    def setUp(self):
        # Create admin user
        self.admin_user = User.objects.create_user(
            email='admin@test.com',
            password='testpass123',
            role=UserRole.ADMIN
        )
        
        # Create regular user
        self.user = User.objects.create_user(
            email='user@test.com',
            password='testpass123',
            role=UserRole.CUSTOMER
        )
        
        # Create test category and product
        self.category = ProductCategory.objects.create(name='Test Category')
        self.product = Product.objects.create(
            sku='TEST001',
            name='Test Product',
            category=self.category,
            price=1000.00
        )
    
    def test_dashboard_stats_admin_access(self):
        """Test admin can access dashboard stats"""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(reverse('admin_dashboard:stats'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_orders', response.data)
        self.assertIn('total_revenue', response.data)
    
    def test_dashboard_stats_non_admin_denied(self):
        """Test non-admin cannot access dashboard stats"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse('admin_dashboard:stats'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_dashboard_stats_unauthenticated_denied(self):
        """Test unauthenticated user cannot access dashboard stats"""
        response = self.client.get(reverse('admin_dashboard:stats'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
