"""
Order views with RBAC and security controls
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.utils import timezone

from .models import Order, OrderItem, OrderStatus, OrderStatusHistory
from .serializers import (
    OrderSerializer,
    OrderCreateSerializer,
    OrderStatusUpdateSerializer,
    OrderStatusHistorySerializer,
)
from products.models import Product
from inventory.models import Inventory, InventoryTransaction
from core.permissions import IsOwner, IsOperations, IsAdmin
from audit_logs.services import AuditLogService


class OrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for orders
    - Customers can create and view their own orders
    - Operations/Admin can view and manage all orders
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter orders based on user role"""
        if self.request.user.is_admin() or self.request.user.is_operations():
            return Order.objects.all()
        return Order.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        """Use different serializers for different actions"""
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer
    
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """
        Create new order with stock reservation
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        items_data = serializer.validated_data['items']
        
        # Validate all products and check stock
        order_items = []
        subtotal = 0
        
        for item_data in items_data:
            try:
                product = Product.objects.get(id=item_data['product_id'], is_active=True, is_deleted=False)
            except Product.DoesNotExist:
                return Response({
                    'error': True,
                    'message': 'Product not found or inactive'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            quantity = item_data['quantity']
            
            # Check inventory
            try:
                inventory = Inventory.objects.get(product=product)
                if inventory.available_quantity < quantity:
                    return Response({
                        'error': True,
                        'message': f'Insufficient stock for {product.name}. Available: {inventory.available_quantity}'
                    }, status=status.HTTP_400_BAD_REQUEST)
            except Inventory.DoesNotExist:
                return Response({
                    'error': True,
                    'message': f'Inventory not found for {product.name}'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            order_items.append({
                'product': product,
                'quantity': quantity,
                'unit_price': product.price,
                'inventory': inventory,
            })
            
            subtotal += product.price * quantity
        
        # Calculate totals
        tax = subtotal * 0  # TODO: Implement tax calculation
        shipping = 0  # TODO: Implement shipping calculation
        discount = 0  # TODO: Implement discount logic
        total = subtotal + tax + shipping - discount
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            subtotal=subtotal,
            tax=tax,
            shipping=shipping,
            discount=discount,
            total=total,
            shipping_address=serializer.validated_data['shipping_address'],
            billing_address=serializer.validated_data['billing_address'],
            customer_email=request.user.email,
            customer_phone=request.user.phone_number,
            customer_notes=serializer.validated_data.get('customer_notes', ''),
        )
        
        # Create order items and reserve stock
        for item_data in order_items:
            product = item_data['product']
            quantity = item_data['quantity']
            unit_price = item_data['unit_price']
            inventory = item_data['inventory']
            
            # Create order item
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                product_image=product.image_url,
                unit_price=unit_price,
                quantity=quantity,
            )
            
            # Reserve stock
            inventory.reserve_stock(quantity)
            
            # Record inventory transaction
            InventoryTransaction.objects.create(
                inventory=inventory,
                transaction_type='RESERVE',
                quantity=quantity,
                quantity_before=inventory.quantity,
                quantity_after=inventory.quantity,
                reserved_before=inventory.reserved_quantity - quantity,
                reserved_after=inventory.reserved_quantity,
                reference_id=str(order.id),
                reference_type='Order',
                performed_by=request.user,
                notes=f'Reserved for order {order.order_number}',
            )
        
        # Audit log
        AuditLogService.log_from_request(
            request,
            action='ORDER_CREATED',
            resource_type='Order',
            resource_id=order.id,
            details={'order_number': order.order_number, 'total': str(total)}
        )
        
        return Response({
            'success': True,
            'message': 'Order created successfully',
            'data': OrderSerializer(order).data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsOperations])
    def update_status(self, request, pk=None):
        """
        Update order status
        Only Operations/Admin can change status
        """
        order = self.get_object()
        serializer = OrderStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        new_status = serializer.validated_data['status']
        notes = serializer.validated_data.get('notes', '')
        
        # Validate status transition
        if order.status == new_status:
            return Response({
                'error': True,
                'message': 'Order already has this status'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        old_status = order.status
        
        # Record status change
        OrderStatusHistory.objects.create(
            order=order,
            from_status=old_status,
            to_status=new_status,
            changed_by=request.user,
            notes=notes,
        )
        
        # Update order status and timestamps
        order.status = new_status
        
        if new_status == OrderStatus.CONFIRMED:
            order.confirmed_at = timezone.now()
        elif new_status == OrderStatus.SHIPPED:
            order.shipped_at = timezone.now()
        elif new_status == OrderStatus.DELIVERED:
            order.delivered_at = timezone.now()
        elif new_status == OrderStatus.CANCELLED:
            order.cancelled_at = timezone.now()
            # Release reserved stock
            self._release_order_stock(order, request.user)
        
        order.save()
        
        # Audit log
        AuditLogService.log_from_request(
            request,
            action='ORDER_STATUS_UPDATED',
            resource_type='Order',
            resource_id=order.id,
            details={
                'order_number': order.order_number,
                'old_status': old_status,
                'new_status': new_status,
            }
        )
        
        return Response({
            'success': True,
            'message': f'Order status updated to {new_status}',
            'data': OrderSerializer(order).data
        }, status=status.HTTP_200_OK)
    
    def _release_order_stock(self, order, user):
        """Release reserved stock when order is cancelled"""
        for item in order.items.all():
            try:
                inventory = Inventory.objects.get(product=item.product)
                inventory.release_stock(item.quantity)
                
                # Record transaction
                InventoryTransaction.objects.create(
                    inventory=inventory,
                    transaction_type='RELEASE',
                    quantity=item.quantity,
                    quantity_before=inventory.quantity,
                    quantity_after=inventory.quantity,
                    reserved_before=inventory.reserved_quantity + item.quantity,
                    reserved_after=inventory.reserved_quantity,
                    reference_id=str(order.id),
                    reference_type='Order',
                    performed_by=user,
                    notes=f'Released from cancelled order {order.order_number}',
                )
            except Exception as e:
                # Log but don't fail
                pass
    
    @action(detail=True, methods=['get'])
    def status_history(self, request, pk=None):
        """Get order status history"""
        order = self.get_object()
        history = order.status_history.all()
        serializer = OrderStatusHistorySerializer(history, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        }, status=status.HTTP_200_OK)
