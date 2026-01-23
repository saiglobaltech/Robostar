"""
Tests for authentication service
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import User, UserRole


class RegisterAPITest(APITestCase):
    """Test user registration endpoint"""
    
    def test_register_success(self):
        """Test successful user registration"""
        data = {
            'email': 'newuser@test.com',
            'password': 'SecurePass123!',
            'password_confirm': 'SecurePass123!',
            'first_name': 'Test',
            'last_name': 'User',
            'phone_number': '+919876543210'
        }
        response = self.client.post(reverse('auth:register'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_register_password_mismatch(self):
        """Test registration fails with password mismatch"""
        data = {
            'email': 'newuser@test.com',
            'password': 'SecurePass123!',
            'password_confirm': 'DifferentPass123!',
            'first_name': 'Test',
            'last_name': 'User'
        }
        response = self.client.post(reverse('auth:register'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginAPITest(APITestCase):
    """Test user login endpoint"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@test.com',
            password='testpass123',
            role=UserRole.CUSTOMER
        )
    
    def test_login_success(self):
        """Test successful login"""
        data = {'email': 'test@test.com', 'password': 'testpass123'}
        response = self.client.post(reverse('auth:login'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_login_invalid_credentials(self):
        """Test login fails with invalid credentials"""
        data = {'email': 'test@test.com', 'password': 'wrongpassword'}
        response = self.client.post(reverse('auth:login'), data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class TokenRefreshAPITest(APITestCase):
    """Test token refresh endpoint"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@test.com',
            password='testpass123'
        )
        self.refresh = RefreshToken.for_user(self.user)
    
    def test_token_refresh_success(self):
        """Test successful token refresh"""
        data = {'refresh': str(self.refresh)}
        response = self.client.post(reverse('auth:token_refresh'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
