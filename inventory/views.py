"""
Inventory views with RBAC
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Inventory, InventoryTransaction
from .serializers import (
    InventorySerializer,
    InventoryUpdateSerializer,
    InventoryTransactionSerializer,
)
from core.permissions import IsAdmin, IsOperations
from audit_logs.services import AuditLogService


class InventoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for inventory management
    - Operations and Admin can view/manage inventory
    """
    queryset = Inventory.objects.select_related('product').all()
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated, IsOperations]
    
    def get_queryset(self):
        """Filter queryset"""
        queryset = super().get_queryset()
        
        # Filter by low stock
        low_stock = self.request.query_params.get('low_stock')
        if low_stock == 'true':
            queryset = [inv for inv in queryset if inv.is_low_stock]
        
        # Filter by out of stock
        out_of_stock = self.request.query_params.get('out_of_stock')
        if out_of_stock == 'true':
            queryset = [inv for inv in queryset if not inv.is_in_stock]
        
        return queryset
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsOperations])
    def add_stock(self, request, pk=None):
        """Add stock to inventory"""
        inventory = self.get_object()
        serializer = InventoryUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        quantity = serializer.validated_data['quantity']
        notes = serializer.validated_data.get('notes', '')
        
        try:
            # Record before state
            qty_before = inventory.quantity
            res_before = inventory.reserved_quantity
            
            # Add stock
            inventory.add_stock(quantity)
            
            # Record transaction
            InventoryTransaction.objects.create(
                inventory=inventory,
                transaction_type='ADD',
                quantity=quantity,
                quantity_before=qty_before,
                quantity_after=inventory.quantity,
                reserved_before=res_before,
                reserved_after=inventory.reserved_quantity,
                performed_by=request.user,
                notes=notes,
            )
            
            # Audit log
            AuditLogService.log_from_request(
                request,
                action='INVENTORY_ADD',
                resource_type='Inventory',
                resource_id=inventory.id,
                details={
                    'product_sku': inventory.product.sku,
                    'quantity_added': quantity,
                    'new_quantity': inventory.quantity,
                }
            )
            
            return Response({
                'success': True,
                'message': f'Added {quantity} units to inventory',
                'data': InventorySerializer(inventory).data
            }, status=status.HTTP_200_OK)
        
        except ValueError as e:
            return Response({
                'error': True,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsOperations])
    def adjust_stock(self, request, pk=None):
        """Adjust stock to specific quantity"""
        inventory = self.get_object()
        new_quantity = request.data.get('quantity')
        notes = request.data.get('notes', '')
        
        if new_quantity is None:
            return Response({
                'error': True,
                'message': 'Quantity is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            new_quantity = int(new_quantity)
            if new_quantity < 0:
                raise ValueError("Quantity cannot be negative")
        except ValueError as e:
            return Response({
                'error': True,
                'message': 'Invalid quantity'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Record before state
        qty_before = inventory.quantity
        res_before = inventory.reserved_quantity
        
        # Adjust stock
        inventory.quantity = new_quantity
        inventory.save(update_fields=['quantity'])
        
        # Record transaction
        InventoryTransaction.objects.create(
            inventory=inventory,
            transaction_type='ADJUST',
            quantity=new_quantity - qty_before,
            quantity_before=qty_before,
            quantity_after=inventory.quantity,
            reserved_before=res_before,
            reserved_after=inventory.reserved_quantity,
            performed_by=request.user,
            notes=notes,
        )
        
        # Audit log
        AuditLogService.log_from_request(
            request,
            action='INVENTORY_ADJUST',
            resource_type='Inventory',
            resource_id=inventory.id,
            details={
                'product_sku': inventory.product.sku,
                'old_quantity': qty_before,
                'new_quantity': new_quantity,
            }
        )
        
        return Response({
            'success': True,
            'message': 'Inventory adjusted successfully',
            'data': InventorySerializer(inventory).data
        }, status=status.HTTP_200_OK)


class InventoryTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only ViewSet for inventory transactions
    - Operations and Admin can view transaction history
    """
    queryset = InventoryTransaction.objects.select_related(
        'inventory__product',
        'performed_by'
    ).all()
    serializer_class = InventoryTransactionSerializer
    permission_classes = [IsAuthenticated, IsOperations]
    
    def get_queryset(self):
        """Filter transactions"""
        queryset = super().get_queryset()
        
        # Filter by inventory
        inventory_id = self.request.query_params.get('inventory')
        if inventory_id:
            queryset = queryset.filter(inventory_id=inventory_id)
        
        # Filter by transaction type
        transaction_type = self.request.query_params.get('type')
        if transaction_type:
            queryset = queryset.filter(transaction_type=transaction_type)
        
        return queryset
