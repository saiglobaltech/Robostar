"""
Postman Collection Setup for RoboSTAR API

Import this guide to set up Postman for testing the API.
"""

# POSTMAN ENVIRONMENT VARIABLES

BASE_URL = http://localhost:8000
ACCESS_TOKEN = (will be set after login)
REFRESH_TOKEN = (will be set after login)

# POSTMAN PRE-REQUEST SCRIPT (for authenticated endpoints)

"""
pm.request.headers.add({
    key: 'Authorization',
    value: 'Bearer ' + pm.environment.get('ACCESS_TOKEN')
});
"""

# POSTMAN TEST SCRIPT (for login endpoint)

"""
if (pm.response.code === 200) {
    var jsonData = pm.response.json();
    pm.environment.set('ACCESS_TOKEN', jsonData.data.access);
    pm.environment.set('REFRESH_TOKEN', jsonData.data.refresh);
}
"""

# API ENDPOINTS TO TEST

## 1. Authentication

### Register
POST {{BASE_URL}}/api/v1/auth/register/
Body:
{
    "email": "test@example.com",
    "password": "SecurePass123!",
    "confirm_password": "SecurePass123!",
    "first_name": "Test",
    "last_name": "User",
    "phone_number": "9876543210"
}

### Verify Email
POST {{BASE_URL}}/api/v1/auth/verify-email/
Body:
{
    "token": "YOUR_TOKEN_FROM_REGISTRATION"
}

### Login
POST {{BASE_URL}}/api/v1/auth/login/
Body:
{
    "email": "test@example.com",
    "password": "SecurePass123!"
}

### Refresh Token
POST {{BASE_URL}}/api/v1/auth/token/refresh/
Body:
{
    "refresh": "{{REFRESH_TOKEN}}"
}

### Logout
POST {{BASE_URL}}/api/v1/auth/logout/
Headers: Authorization: Bearer {{ACCESS_TOKEN}}
Body:
{
    "refresh": "{{REFRESH_TOKEN}}"
}

## 2. Users

### Get Current User
GET {{BASE_URL}}/api/v1/users/me/
Headers: Authorization: Bearer {{ACCESS_TOKEN}}

### Update Profile
PATCH {{BASE_URL}}/api/v1/users/me/
Headers: Authorization: Bearer {{ACCESS_TOKEN}}
Body:
{
    "first_name": "Updated",
    "last_name": "Name"
}

## 3. Products

### List Products
GET {{BASE_URL}}/api/v1/products/

### Get Product Detail
GET {{BASE_URL}}/api/v1/products/{slug}/

### Create Product (Admin only)
POST {{BASE_URL}}/api/v1/products/
Headers: Authorization: Bearer {{ACCESS_TOKEN}}
Body:
{
    "sku": "PROD001",
    "name": "Test Product",
    "slug": "test-product",
    "description": "Test description",
    "category": "CATEGORY_UUID",
    "price": "999.00"
}

## 4. Orders

### Create Order
POST {{BASE_URL}}/api/v1/orders/
Headers: Authorization: Bearer {{ACCESS_TOKEN}}
Body:
{
    "items": [
        {
            "product_id": "PRODUCT_UUID",
            "quantity": 2
        }
    ],
    "shipping_address": {
        "line1": "123 Main St",
        "city": "Mumbai",
        "state": "Maharashtra",
        "pincode": "400001"
    },
    "billing_address": {
        "line1": "123 Main St",
        "city": "Mumbai",
        "state": "Maharashtra",
        "pincode": "400001"
    }
}

### List Orders
GET {{BASE_URL}}/api/v1/orders/
Headers: Authorization: Bearer {{ACCESS_TOKEN}}

## 5. Payments

### Initiate Payment
POST {{BASE_URL}}/api/v1/payments/initiate/
Headers: Authorization: Bearer {{ACCESS_TOKEN}}
Body:
{
    "order_id": "ORDER_UUID",
    "payment_method": "UPI",
    "idempotency_key": "unique-key-123"
}

## 6. Admin Dashboard

### Dashboard Stats
GET {{BASE_URL}}/api/v1/admin-dashboard/stats/
Headers: Authorization: Bearer {{ACCESS_TOKEN}}

---

For a complete Postman collection, export these endpoints to JSON format.
