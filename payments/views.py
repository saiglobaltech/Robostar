"""
Payment views with security controls
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone

from .models import Payment, Refund, PaymentStatus
from .serializers import (
    PaymentSerializer,
    PaymentCreateSerializer,
    RefundSerializer,
    RefundCreateSerializer,
)
from orders.models import Order
from core.permissions import IsAdmin, IsOperations
from audit_logs.services import AuditLogService


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for payments
    - Users can view their own payments
    - Admin/Operations can view all payments
    - Payments are append-only (created via separate endpoint)
    """
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter payments based on user role"""
        if self.request.user.is_admin() or self.request.user.is_operations():
            return Payment.objects.all()
        return Payment.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def initiate(self, request):
        """
        Initiate a payment for an order
        Idempotent endpoint
        """
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        order_id = serializer.validated_data['order_id']
        payment_method = serializer.validated_data['payment_method']
        idempotency_key = serializer.validated_data['idempotency_key']
        
        # Check for existing payment with same idempotency key
        existing_payment = Payment.objects.filter(idempotency_key=idempotency_key).first()
        if existing_payment:
            return Response({
                'success': True,
                'message': 'Payment already exists',
                'data': PaymentSerializer(existing_payment).data
            }, status=status.HTTP_200_OK)
        
        # Get order
        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            return Response({
                'error': True,
                'message': 'Order not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check if order already has a completed payment
        if order.payments.filter(status=PaymentStatus.COMPLETED).exists():
            return Response({
                'error': True,
                'message': 'Order already paid'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create payment record
        payment = Payment.objects.create(
            order=order,
            user=request.user,
            amount=order.total,
            payment_method=payment_method,
            status=PaymentStatus.PENDING,
            idempotency_key=idempotency_key,
        )
        
        # TODO: Integrate with payment gateway (Razorpay, Stripe, etc.)
        # For now, we'll just create the payment record
        
        # Audit log
        AuditLogService.log_from_request(
            request,
            action='PAYMENT_INITIATED',
            resource_type='Payment',
            resource_id=payment.id,
            details={
                'transaction_id': payment.transaction_id,
                'order_number': order.order_number,
                'amount': str(payment.amount),
            }
        )
        
        return Response({
            'success': True,
            'message': 'Payment initiated',
            'data': PaymentSerializer(payment).data
        }, status=status.HTTP_201_CREATED)


class RefundViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for refunds
    - Admin/Operations can create and view refunds
    """
    serializer_class = RefundSerializer
    permission_classes = [IsAuthenticated, IsOperations]
    queryset = Refund.objects.all()
    
    @action(detail=False, methods=['post'])
    def create_refund(self, request):
        """
        Create a refund for a payment
        Admin/Operations only
        """
        serializer = RefundCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        payment_id = serializer.validated_data['payment_id']
        amount = serializer.validated_data['amount']
        reason = serializer.validated_data['reason']
        
        # Get payment
        try:
            payment = Payment.objects.get(id=payment_id)
        except Payment.DoesNotExist:
            return Response({
                'error': True,
                'message': 'Payment not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Validate payment status
        if payment.status != PaymentStatus.COMPLETED:
            return Response({
                'error': True,
                'message': 'Can only refund completed payments'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check refund amount
        total_refunded = sum(r.amount for r in payment.refunds.filter(status='COMPLETED'))
        if total_refunded + amount > payment.amount:
            return Response({
                'error': True,
                'message': 'Refund amount exceeds payment amount'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create refund
        refund = Refund.objects.create(
            payment=payment,
            amount=amount,
            reason=reason,
            status='PENDING',
            initiated_by=request.user,
        )
        
        # TODO: Process refund with payment gateway
        
        # Audit log
        AuditLogService.log_from_request(
            request,
            action='REFUND_CREATED',
            resource_type='Refund',
            resource_id=refund.id,
            details={
                'refund_id': refund.refund_id,
                'payment_transaction_id': payment.transaction_id,
                'amount': str(amount),
            }
        )
        
        return Response({
            'success': True,
            'message': 'Refund created',
            'data': RefundSerializer(refund).data
        }, status=status.HTTP_201_CREATED)
