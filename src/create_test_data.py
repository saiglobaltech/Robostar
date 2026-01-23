"""
Script to create comprehensive test data for RoboSTAR
"""
import os
import sys
import django
from decimal import Decimal
from datetime import datetime, timedelta
from django.utils import timezone
from django.utils.text import slugify

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from users.models import User, UserRole
from products.models import Product, ProductCategory
from inventory.models import Inventory, InventoryTransaction
from orders.models import Order, OrderItem, OrderStatus
from payments.models import Payment, PaymentStatus, PaymentMethod
from audit_logs.models import AuditLog

def create_users():
    """Create test users with different roles"""
    print("Creating users...")
    
    # Admin user (if not exists)
    admin, created = User.objects.get_or_create(
        email='admin@robostar.in',
        defaults={
            'first_name': 'Admin',
            'last_name': 'User',
            'role': UserRole.ADMIN,
            'is_staff': True,
            'is_superuser': True,
            'is_verified': True
        }
    )
    if created:
        admin.set_password('admin123')
        admin.save()
        print(f"  ✓ Created admin: {admin.email}")
    
    # Operations users
    ops_users = [
        ('ops1@robostar.in', 'Operations', 'Manager', UserRole.OPERATIONS),
        ('ops2@robostar.in', 'Inventory', 'Coordinator', UserRole.OPERATIONS),
    ]
    
    for email, first, last, role in ops_users:
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'first_name': first,
                'last_name': last,
                'role': role,
                'is_verified': True,
                'phone_number': '+919876543210'
            }
        )
        if created:
            user.set_password('password123')
            user.save()
            print(f"  ✓ Created {role}: {email}")
    
    # Customer users
    customers = [
        ('customer1@gmail.com', 'Rajesh', 'Kumar', '+919876543211'),
        ('customer2@gmail.com', 'Priya', 'Sharma', '+919876543212'),
        ('customer3@gmail.com', 'Amit', 'Patel', '+919876543213'),
        ('customer4@gmail.com', 'Sneha', 'Reddy', '+919876543214'),
        ('customer5@gmail.com', 'Vikram', 'Singh', '+919876543215'),
        ('customer6@gmail.com', 'Ananya', 'Iyer', '+919876543216'),
        ('customer7@gmail.com', 'Rohan', 'Desai', '+919876543217'),
        ('customer8@gmail.com', 'Kavya', 'Nair', '+919876543218'),
    ]
    
    for email, first, last, phone in customers:
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'first_name': first,
                'last_name': last,
                'role': UserRole.CUSTOMER,
                'is_verified': True,
                'phone_number': phone
            }
        )
        if created:
            user.set_password('password123')
            user.save()
            print(f"  ✓ Created customer: {email}")
    
    print(f"Total users: {User.objects.count()}\n")


def create_products():
    """Create product categories and products"""
    print("Creating products...")
    
    # Categories
    categories_data = [
        ('Ayurvedic Herbs', 'Traditional Ayurvedic herbs and powders'),
        ('Wellness Supplements', 'Health and wellness supplements'),
        ('Organic Oils', 'Cold-pressed organic oils'),
        ('Herbal Teas', 'Natural herbal tea blends'),
        ('Beauty & Skincare', 'Natural beauty products'),
        ('Yoga & Fitness', 'Yoga accessories and fitness products'),
    ]
    
    categories = {}
    for name, desc in categories_data:
        cat, created = ProductCategory.objects.get_or_create(
            name=name,
            defaults={'description': desc, 'is_active': True, 'slug': slugify(name)}
        )
        categories[name] = cat
        if created:
            print(f"  ✓ Created category: {name}")
    
    # Products
    products_data = [
        # Ayurvedic Herbs
        ('Ayurvedic Herbs', 'HERB001', 'Ashwagandha Powder', 'Premium quality Ashwagandha root powder - 100g', Decimal('499.00'), True, 50),
        ('Ayurvedic Herbs', 'HERB002', 'Triphala Churna', 'Traditional Triphala powder for digestive health - 100g', Decimal('299.00'), True, 75),
        ('Ayurvedic Herbs', 'HERB003', 'Brahmi Powder', 'Pure Brahmi powder for mental clarity - 100g', Decimal('399.00'), True, 60),
        ('Ayurvedic Herbs', 'HERB004', 'Turmeric Powder', 'Organic turmeric powder - 200g', Decimal('249.00'), True, 100),
        ('Ayurvedic Herbs', 'HERB005', 'Neem Powder', 'Pure neem leaf powder - 100g', Decimal('199.00'), True, 80),
        
        # Wellness Supplements
        ('Wellness Supplements', 'SUPP001', 'Vitamin D3 Capsules', 'High-potency Vitamin D3 - 60 capsules', Decimal('599.00'), True, 120),
        ('Wellness Supplements', 'SUPP002', 'Omega-3 Fish Oil', 'Premium omega-3 supplement - 90 capsules', Decimal('899.00'), True, 85),
        ('Wellness Supplements', 'SUPP003', 'Multivitamin Tablets', 'Complete multivitamin formula - 30 tablets', Decimal('449.00'), True, 150),
        ('Wellness Supplements', 'SUPP004', 'Probiotics Capsules', 'Multi-strain probiotics - 60 capsules', Decimal('799.00'), True, 95),
        ('Wellness Supplements', 'SUPP005', 'Immunity Booster', 'Natural immunity support - 60 tablets', Decimal('649.00'), True, 110),
        
        # Organic Oils
        ('Organic Oils', 'OIL001', 'Coconut Oil', 'Cold-pressed virgin coconut oil - 500ml', Decimal('349.00'), True, 200),
        ('Organic Oils', 'OIL002', 'Castor Oil', 'Pure castor oil for hair and skin - 200ml', Decimal('299.00'), True, 150),
        ('Organic Oils', 'OIL003', 'Sesame Oil', 'Cold-pressed sesame oil - 500ml', Decimal('399.00'), True, 120),
        ('Organic Oils', 'OIL004', 'Almond Oil', 'Sweet almond oil for massage - 200ml', Decimal('549.00'), True, 90),
        
        # Herbal Teas
        ('Herbal Teas', 'TEA001', 'Green Tea', 'Organic green tea leaves - 100g', Decimal('299.00'), True, 180),
        ('Herbal Teas', 'TEA002', 'Tulsi Tea', 'Holy basil herbal tea - 50g', Decimal('249.00'), True, 140),
        ('Herbal Teas', 'TEA003', 'Ginger Lemon Tea', 'Immunity boosting ginger lemon tea - 100g', Decimal('279.00'), True, 160),
        ('Herbal Teas', 'TEA004', 'Chamomile Tea', 'Relaxing chamomile tea - 50g', Decimal('349.00'), True, 100),
        
        # Beauty & Skincare
        ('Beauty & Skincare', 'SKIN001', 'Face Wash', 'Natural neem face wash - 150ml', Decimal('299.00'), True, 130),
        ('Beauty & Skincare', 'SKIN002', 'Face Cream', 'Ayurvedic moisturizing cream - 50g', Decimal('449.00'), True, 95),
        ('Beauty & Skincare', 'SKIN003', 'Hair Oil', 'Herbal hair growth oil - 200ml', Decimal('399.00'), True, 110),
        ('Beauty & Skincare', 'SKIN004', 'Body Lotion', 'Natural body lotion - 200ml', Decimal('499.00'), True, 85),
        
        # Yoga & Fitness
        ('Yoga & Fitness', 'YOGA001', 'Yoga Mat', 'Premium eco-friendly yoga mat', Decimal('1499.00'), True, 50),
        ('Yoga & Fitness', 'YOGA002', 'Yoga Blocks', 'Set of 2 yoga blocks', Decimal('599.00'), True, 70),
        ('Yoga & Fitness', 'YOGA003', 'Resistance Bands', 'Set of 5 resistance bands', Decimal('899.00'), True, 60),
        ('Yoga & Fitness', 'YOGA004', 'Meditation Cushion', 'Comfortable meditation cushion', Decimal('799.00'), True, 45),
    ]
    
    products = []
    for cat_name, sku, name, desc, price, is_featured, stock in products_data:
        product, created = Product.objects.get_or_create(
            sku=sku,
            defaults={
                'name': name,
                'slug': slugify(name),
                'description': desc,
                'short_description': desc[:100],
                'category': categories[cat_name],
                'price': price,
                'is_featured': is_featured,
                'is_active': True
            }
        )
        products.append(product)
        
        # Create inventory
        if created:
            Inventory.objects.get_or_create(
                product=product,
                defaults={
                    'quantity': stock,
                    'reserved_quantity': 0,
                    'low_stock_threshold': 20
                }
            )
            print(f"  ✓ Created product: {sku} - {name} (Stock: {stock})")
    
    print(f"Total products: {Product.objects.count()}\n")
    return products


def create_orders(products):
    """Create test orders with different statuses"""
    print("Creating orders...")
    
    customers = User.objects.filter(role=UserRole.CUSTOMER)
    ops_user = User.objects.filter(role=UserRole.OPERATIONS).first()
    
    if not customers.exists():
        print("  ⚠ No customers found. Skipping orders.")
        return
    
    # Order statuses to create
    order_scenarios = [
        (OrderStatus.PENDING, 3),
        (OrderStatus.CONFIRMED, 2),
        (OrderStatus.PROCESSING, 2),
        (OrderStatus.SHIPPED, 3),
        (OrderStatus.DELIVERED, 5),
        (OrderStatus.CANCELLED, 1),
    ]
    
    order_count = 0
    payments_to_create = []
    
    for status, count in order_scenarios:
        for i in range(count):
            customer = customers[order_count % customers.count()]
            customer_name = f"{customer.first_name} {customer.last_name}".strip() or customer.email
            
            # Prepare addresses
            shipping_address = {
                'name': customer_name,
                'line1': f"{i+1}, Sample Street",
                'line2': f"Area {i+1}",
                'city': 'Mumbai',
                'state': 'Maharashtra',
                'pincode': '400001',
                'country': 'India'
            }
            billing_address = shipping_address.copy()
            
            # Calculate order totals first
            num_items = random.randint(2, 4)
            selected_products = random.sample(products, min(num_items, len(products)))
            
            subtotal = Decimal('0.00')
            for product in selected_products:
                quantity = random.randint(1, 3)
                subtotal += product.price * quantity
            
            tax = (subtotal * Decimal('0.18')).quantize(Decimal('0.01'))  # 18% GST
            shipping_cost = Decimal('50.00') if subtotal < 500 else Decimal('0.00')
            total = subtotal + tax + shipping_cost
            
            # Create order
            order = Order.objects.create(
                user=customer,
                customer_email=customer.email,
                customer_phone=customer.phone_number or '+919876543210',
                shipping_address=shipping_address,
                billing_address=billing_address,
                status=status,
                subtotal=subtotal,
                tax=tax,
                shipping=shipping_cost,
                discount=Decimal('0.00'),
                total=total,
                customer_notes=f"Test order {order_count + 1}",
                admin_notes=f"Test data - Status: {status}"
            )
            
            # Add order items
            for product in selected_products:
                quantity = random.randint(1, 3)
                unit_price = product.price
                total_price = unit_price * quantity
                
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    product_sku=product.sku,
                    unit_price=unit_price,
                    quantity=quantity,
                    total_price=total_price
                )
            
            # Set timestamps based on status
            order.created_at = timezone.now() - timedelta(days=order_count)
            if status in [OrderStatus.CONFIRMED, OrderStatus.PROCESSING, OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
                order.confirmed_at = order.created_at + timedelta(hours=1)
            if status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
                order.shipped_at = order.created_at + timedelta(days=1)
            if status == OrderStatus.DELIVERED:
                order.delivered_at = order.created_at + timedelta(days=3)
            if status == OrderStatus.CANCELLED:
                order.cancelled_at = order.created_at + timedelta(hours=2)
            
            order.save()
            
            # Prepare payment for completed orders (will bulk create later)
            if status in [OrderStatus.CONFIRMED, OrderStatus.PROCESSING, OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
                payment_methods = [PaymentMethod.UPI, PaymentMethod.CREDIT_CARD, PaymentMethod.NET_BANKING]
                import uuid
                payment = Payment(
                    id=uuid.uuid4(),
                    transaction_id=Payment.generate_transaction_id(),
                    order=order,
                    user=customer,
                    amount=order.total,
                    payment_method=random.choice(payment_methods),
                    gateway='Razorpay',
                    status=PaymentStatus.COMPLETED,
                    gateway_transaction_id=f"pay_test_{order.order_number}",
                    idempotency_key=f"idem_{order.order_number}",
                    completed_at=order.confirmed_at or timezone.now()
                )
                payments_to_create.append(payment)
            
            order_count += 1
            print(f"  ✓ Created order: {order.order_number} ({status}) - ₹{order.total}")
    
    # Bulk create payments to bypass the save() override
    if payments_to_create:
        Payment.objects.bulk_create(payments_to_create)
        print(f"  ✓ Created {len(payments_to_create)} payments")
    
    print(f"Total orders: {Order.objects.count()}\n")


def create_inventory_transactions():
    """Create inventory transaction history"""
    print("Creating inventory transactions...")
    
    ops_user = User.objects.filter(role=UserRole.OPERATIONS).first()
    if not ops_user:
        ops_user = User.objects.filter(role=UserRole.ADMIN).first()
    
    inventories = Inventory.objects.all()[:10]  # First 10 products
    
    transaction_count = 0
    for inventory in inventories:
        # Purchase/Add transactions
        for i in range(2):
            qty_before = inventory.quantity
            qty_to_add = 50
            InventoryTransaction.objects.create(
                inventory=inventory,
                transaction_type='ADD',
                quantity=qty_to_add,
                quantity_before=qty_before,
                quantity_after=qty_before + qty_to_add,
                reserved_before=inventory.reserved_quantity,
                reserved_after=inventory.reserved_quantity,
                performed_by=ops_user,
                notes=f"Stock replenishment {i+1}",
                created_at=timezone.now() - timedelta(days=30-i*10)
            )
            transaction_count += 1
        
        # Sale/Remove transactions
        for i in range(3):
            qty_before = inventory.quantity
            qty_to_remove = random.randint(5, 15)
            InventoryTransaction.objects.create(
                inventory=inventory,
                transaction_type='REMOVE',
                quantity=qty_to_remove,
                quantity_before=qty_before,
                quantity_after=max(0, qty_before - qty_to_remove),
                reserved_before=inventory.reserved_quantity,
                reserved_after=inventory.reserved_quantity,
                performed_by=ops_user,
                notes=f"Order fulfillment",
                created_at=timezone.now() - timedelta(days=20-i*5)
            )
            transaction_count += 1
    
    print(f"  ✓ Created {transaction_count} inventory transactions\n")


def create_audit_logs():
    """Create audit log entries"""
    print("Creating audit logs...")
    
    users = User.objects.all()[:5]
    
    actions = [
        ('USER_LOGIN', 'User', {'message': 'Successful login'}),
        ('USER_LOGOUT', 'User', {'message': 'User logged out'}),
        ('ORDER_CREATED', 'Order', {'message': 'New order created'}),
        ('ORDER_UPDATED', 'Order', {'message': 'Order status updated'}),
        ('PRODUCT_CREATED', 'Product', {'message': 'New product added'}),
        ('PRODUCT_UPDATED', 'Product', {'message': 'Product details updated'}),
    ]
    
    logs_to_create = []
    for user in users:
        for i in range(5):
            action, resource_type, details = random.choice(actions)
            import uuid
            log = AuditLog(
                id=uuid.uuid4(),
                actor=user,
                actor_email=user.email,
                action=action,
                resource_type=resource_type,
                resource_id=str(user.id),
                details=details,
                actor_ip='127.0.0.1',
                user_agent='Test Agent',
                request_method='POST',
                request_path='/api/test/'
            )
            logs_to_create.append(log)
    
    AuditLog.objects.bulk_create(logs_to_create)
    print(f"  ✓ Created {len(logs_to_create)} audit log entries\n")


def main():
    """Main function to create all test data"""
    print("\n" + "="*60)
    print("  CREATING TEST DATA FOR ROBOSTAR")
    print("="*60 + "\n")
    
    try:
        create_users()
        products = create_products()
        create_orders(products)
        create_inventory_transactions()
        create_audit_logs()
        
        print("="*60)
        print("  ✅ TEST DATA CREATION COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\nSummary:")
        print(f"  Users: {User.objects.count()}")
        print(f"  Categories: {ProductCategory.objects.count()}")
        print(f"  Products: {Product.objects.count()}")
        print(f"  Orders: {Order.objects.count()}")
        print(f"  Payments: {Payment.objects.count()}")
        print(f"  Inventory Transactions: {InventoryTransaction.objects.count()}")
        print(f"  Audit Logs: {AuditLog.objects.count()}")
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    import random
    main()
