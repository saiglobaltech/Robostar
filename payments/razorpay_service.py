"""
Razorpay Payment Gateway Integration Service
"""
import razorpay
import hmac
import hashlib
from django.conf import settings
from decimal import Decimal


class RazorpayService:
    """Service class for Razorpay payment gateway operations"""
    
    def __init__(self):
        """Initialize Razorpay client"""
        self.client = razorpay.Client(auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        ))
        self.client.set_app_details({
            "title": "RoboSTAR",
            "version": "1.0.0"
        })
    
    def create_order(self, amount, currency='INR', receipt=None, notes=None):
        """
        Create Razorpay order
        
        Args:
            amount: Amount in smallest currency unit (paise for INR)
            currency: Currency code (default: INR)
            receipt: Receipt ID for reference
            notes: Additional notes (dict)
        
        Returns:
            dict: Razorpay order response
        """
        # Convert amount to paise (Razorpay expects amount in smallest unit)
        amount_in_paise = int(Decimal(amount) * 100)
        
        order_data = {
            'amount': amount_in_paise,
            'currency': currency,
            'receipt': receipt or '',
            'notes': notes or {}
        }
        
        try:
            order = self.client.order.create(data=order_data)
            return {
                'success': True,
                'order_id': order['id'],
                'amount': order['amount'],
                'currency': order['currency'],
                'status': order['status'],
                'receipt': order.get('receipt'),
            }
        except razorpay.errors.BadRequestError as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to create order'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Unexpected error occurred'
            }
    
    def verify_payment_signature(self, razorpay_order_id, razorpay_payment_id, razorpay_signature):
        """
        Verify Razorpay payment signature
        
        Args:
            razorpay_order_id: Order ID from Razorpay
            razorpay_payment_id: Payment ID from Razorpay
            razorpay_signature: Signature from Razorpay
        
        Returns:
            bool: True if signature is valid
        """
        try:
            # Generate expected signature
            message = f"{razorpay_order_id}|{razorpay_payment_id}"
            expected_signature = hmac.new(
                settings.RAZORPAY_KEY_SECRET.encode('utf-8'),
                message.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(expected_signature, razorpay_signature)
        except Exception:
            return False
    
    def verify_webhook_signature(self, payload, signature):
        """
        Verify Razorpay webhook signature
        
        Args:
            payload: Webhook payload (string)
            signature: Signature from X-Razorpay-Signature header
        
        Returns:
            bool: True if signature is valid
        """
        try:
            expected_signature = hmac.new(
                settings.RAZORPAY_WEBHOOK_SECRET.encode('utf-8'),
                payload.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(expected_signature, signature)
        except Exception:
            return False
    
    def fetch_payment(self, payment_id):
        """
        Fetch payment details from Razorpay
        
        Args:
            payment_id: Razorpay payment ID
        
        Returns:
            dict: Payment details
        """
        try:
            payment = self.client.payment.fetch(payment_id)
            return {
                'success': True,
                'payment': payment
            }
        except razorpay.errors.BadRequestError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def refund_payment(self, payment_id, amount=None, notes=None):
        """
        Create refund for a payment
        
        Args:
            payment_id: Razorpay payment ID
            amount: Refund amount in paise (None for full refund)
            notes: Additional notes (dict)
        
        Returns:
            dict: Refund response
        """
        try:
            refund_data = {}
            if amount:
                refund_data['amount'] = int(Decimal(amount) * 100)
            if notes:
                refund_data['notes'] = notes
            
            refund = self.client.payment.refund(payment_id, refund_data)
            return {
                'success': True,
                'refund_id': refund['id'],
                'amount': refund['amount'],
                'status': refund['status'],
            }
        except razorpay.errors.BadRequestError as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to process refund'
            }
    
    def capture_payment(self, payment_id, amount, currency='INR'):
        """
        Capture authorized payment
        
        Args:
            payment_id: Razorpay payment ID
            amount: Amount to capture in rupees
            currency: Currency code
        
        Returns:
            dict: Capture response
        """
        try:
            amount_in_paise = int(Decimal(amount) * 100)
            payment = self.client.payment.capture(
                payment_id,
                amount_in_paise,
                {'currency': currency}
            )
            return {
                'success': True,
                'payment_id': payment['id'],
                'status': payment['status'],
                'amount': payment['amount']
            }
        except razorpay.errors.BadRequestError as e:
            return {
                'success': False,
                'error': str(e)
            }


# Singleton instance
razorpay_service = RazorpayService()
