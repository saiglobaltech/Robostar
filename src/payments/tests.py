"""
Tests for payment processing
"""
from django.test import TestCase
from decimal import Decimal
from unittest.mock import patch, Mock

from payments.models import Payment, PaymentStatus, PaymentMethod, PaymentGateway
from payments.razorpay_service import RazorpayService
from orders.models import Order, OrderStatus
from users.models import User, UserRole


class PaymentModelTest(TestCase):
    """Test payment model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='customer@test.com',
            password='testpass123'
        )
        self.order = Order.objects.create(
            user=self.user,
            customer_email=self.user.email,
            status=OrderStatus.PENDING,
            total=Decimal('1230.00')
        )
    
    def test_create_payment(self):
        """Test creating payment record"""
        payment = Payment.objects.create(
            order=self.order,
            user=self.user,
            amount=self.order.total,
            payment_method=PaymentMethod.UPI,
            gateway=PaymentGateway.RAZORPAY,
            status=PaymentStatus.PENDING
        )
        self.assertIsNotNone(payment.transaction_id)
        self.assertEqual(payment.status, PaymentStatus.PENDING)


class RazorpayServiceTest(TestCase):
    """Test Razorpay service"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='customer@test.com',
            password='testpass123'
        )
        self.order = Order.objects.create(
            user=self.user,
            customer_email=self.user.email,
            status=OrderStatus.PENDING,
            total=Decimal('1230.00')
        )
        self.service = RazorpayService()
    
    @patch('razorpay.Client')
    def test_create_order(self, mock_client):
        """Test creating Razorpay order"""
        mock_client.return_value.order.create.return_value = {
            'id': 'order_test123',
            'amount': 123000,
            'currency': 'INR'
        }
        
        result = self.service.create_order(
            amount=Decimal('1230.00'),
            currency='INR',
            receipt=self.order.order_number
        )
        self.assertEqual(result['id'], 'order_test123')
