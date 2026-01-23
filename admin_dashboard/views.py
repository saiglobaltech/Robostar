"""
Admin dashboard views
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta

from core.permissions import IsAdmin
from orders.models import Order, OrderStatus
from payments.models import Payment, PaymentStatus
from products.models import Product
from inventory.models import Inventory
from users.models import User


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def dashboard_stats(request):
    """
    Get dashboard statistics
    Admin only
    """
    today = timezone.now().date()
    last_30_days = today - timedelta(days=30)
    
    # Order statistics
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status=OrderStatus.PENDING).count()
    completed_orders = Order.objects.filter(status=OrderStatus.DELIVERED).count()
    
    # Revenue statistics
    total_revenue = Order.objects.filter(
        status=OrderStatus.DELIVERED
    ).aggregate(total=Sum('total'))['total'] or 0
    
    monthly_revenue = Order.objects.filter(
        status=OrderStatus.DELIVERED,
        created_at__gte=last_30_days
    ).aggregate(total=Sum('total'))['total'] or 0
    
    # Payment statistics
    total_payments = Payment.objects.count()
    completed_payments = Payment.objects.filter(status=PaymentStatus.COMPLETED).count()
    failed_payments = Payment.objects.filter(status=PaymentStatus.FAILED).count()
    
    # Product statistics
    total_products = Product.objects.filter(is_deleted=False).count()
    active_products = Product.objects.filter(is_active=True, is_deleted=False).count()
    low_stock_products = Inventory.objects.count()  # Filter by low stock in real implementation
    
    # User statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    verified_users = User.objects.filter(is_verified=True).count()
    
    return Response({
        'success': True,
        'data': {
            'orders': {
                'total': total_orders,
                'pending': pending_orders,
                'completed': completed_orders,
            },
            'revenue': {
                'total': str(total_revenue),
                'monthly': str(monthly_revenue),
            },
            'payments': {
                'total': total_payments,
                'completed': completed_payments,
                'failed': failed_payments,
            },
            'products': {
                'total': total_products,
                'active': active_products,
                'low_stock': low_stock_products,
            },
            'users': {
                'total': total_users,
                'active': active_users,
                'verified': verified_users,
            },
        }
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def recent_orders(request):
    """
    Get recent orders
    Admin only
    """
    limit = int(request.query_params.get('limit', 10))
    orders = Order.objects.select_related('user').order_by('-created_at')[:limit]
    
    data = [{
        'id': str(order.id),
        'order_number': order.order_number,
        'user_email': order.user.email,
        'status': order.status,
        'total': str(order.total),
        'created_at': order.created_at,
    } for order in orders]
    
    return Response({
        'success': True,
        'data': data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def revenue_chart(request):
    """
    Get revenue data for charts
    Admin only
    """
    days = int(request.query_params.get('days', 30))
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days)
    
    # Get daily revenue
    daily_revenue = []
    current_date = start_date
    
    while current_date <= end_date:
        next_date = current_date + timedelta(days=1)
        revenue = Order.objects.filter(
            status=OrderStatus.DELIVERED,
            created_at__date=current_date
        ).aggregate(total=Sum('total'))['total'] or 0
        
        daily_revenue.append({
            'date': current_date.isoformat(),
            'revenue': str(revenue),
        })
        
        current_date = next_date
    
    return Response({
        'success': True,
        'data': daily_revenue
    })
