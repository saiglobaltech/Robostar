# RoboSTAR API - Quick Start Guide

## Minimal Setup for Development

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Environment

```bash
# Create .env file (copy from .env.example)
SECRET_KEY=django-insecure-CHANGE-THIS-IN-PRODUCTION
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DATABASE_URL=sqlite:///db.sqlite3
REDIS_URL=redis://localhost:6379/0
```

### 3. Run Migrations

```bash
python manage.py migrate
```

### 4. Create Superuser

```bash
python manage.py createsuperuser
# Email: admin@robostar.in
# Password: (your choice - must meet complexity requirements)
```

### 5. Start Server

```bash
python manage.py runserver
```

## Test the API

### Register a User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "customer@example.com",
    "password": "SecurePass123!",
    "confirm_password": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "9876543210"
  }'
```

### Verify Email (Development)

The registration response will contain a verification link. Copy the token and:

```bash
curl -X POST http://localhost:8000/api/v1/auth/verify-email/ \
  -H "Content-Type: application/json" \
  -d '{
    "token": "YOUR_TOKEN_HERE"
  }'
```

### Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "customer@example.com",
    "password": "SecurePass123!"
  }'
```

Response will include access and refresh tokens.

### Access Protected Endpoint

```bash
curl -X GET http://localhost:8000/api/v1/users/me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## API Documentation

Interactive API docs available at:
- http://localhost:8000/api/docs/

## Admin Panel

Access admin panel at:
- http://localhost:8000/admin/

## Common Commands

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Run tests
pytest

# Shell
python manage.py shell
```

## Default User Roles

- **CUSTOMER**: Browse products, place orders, view own orders
- **OPERATIONS**: Manage orders, update inventory
- **ADMIN**: Full system access

## Next Steps

1. Configure email settings in `.env`
2. Set up Redis for caching
3. Configure payment gateway
4. Set up Celery for background tasks
5. Configure production settings
