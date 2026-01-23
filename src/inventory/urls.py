"""
URL configuration for inventory app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import InventoryViewSet, InventoryTransactionViewSet

router = DefaultRouter()
router.register(r'transactions', InventoryTransactionViewSet, basename='inventory-transaction')
router.register(r'', InventoryViewSet, basename='inventory')

urlpatterns = [
    path('', include(router.urls)),
]
