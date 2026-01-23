"""
Tests for user management
"""
from django.test import TestCase
from django.core.exceptions import ValidationError

from users.models import User, UserRole
from users.validators import validate_indian_phone


class UserModelTest(TestCase):
    """Test user model"""
    
    def test_create_user(self):
        """Test creating a regular user"""
        user = User.objects.create_user(
            email='test@test.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        self.assertEqual(user.email, 'test@test.com')
        self.assertEqual(user.role, UserRole.CUSTOMER)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
    
    def test_create_superuser(self):
        """Test creating a superuser"""
        user = User.objects.create_superuser(
            email='admin@test.com',
            password='adminpass123'
        )
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.role, UserRole.ADMIN)
    
    def test_email_normalization(self):
        """Test email is normalized"""
        user = User.objects.create_user(
            email='Test@EXAMPLE.COM',
            password='testpass123'
        )
        self.assertEqual(user.email, 'Test@example.com')
    
    def test_user_full_name(self):
        """Test full name property"""
        user = User.objects.create_user(
            email='test@test.com',
            password='testpass123',
            first_name='John',
            last_name='Doe'
        )
        self.assertEqual(user.full_name, 'John Doe')


class PhoneValidatorTest(TestCase):
    """Test Indian phone number validator"""
    
    def test_valid_phone_numbers(self):
        """Test valid Indian phone numbers"""
        valid_numbers = [
            '+919876543210',
            '919876543210',
            '09876543210',
            '9876543210'
        ]
        for number in valid_numbers:
            try:
                validate_indian_phone(number)
            except ValidationError:
                self.fail(f'Valid number {number} raised ValidationError')
    
    def test_invalid_phone_numbers(self):
        """Test invalid phone numbers"""
        invalid_numbers = [
            '123456',  # Too short
            '+1234567890',  # Not Indian
            'abcdefghij',  # Not numeric
        ]
        for number in invalid_numbers:
            with self.assertRaises(ValidationError):
                validate_indian_phone(number)
