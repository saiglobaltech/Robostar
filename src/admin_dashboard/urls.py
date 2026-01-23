"""
URL configuration for admin_dashboard app
"""
from django.urls import path
from .views import dashboard_stats, recent_orders, revenue_chart

urlpatterns = [
    path('stats/', dashboard_stats, name='dashboard-stats'),
    path('recent-orders/', recent_orders, name='recent-orders'),
    path('revenue-chart/', revenue_chart, name='revenue-chart'),
]
