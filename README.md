# RoboSTAR Backend API

**Security-First, Enterprise-Grade Backend** for Indian Wellness & E-Commerce Platform

Launch: February 2026

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Security](#security)
- [Setup](#setup)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Testing](#testing)

---

## 🎯 Overview

RoboSTAR is a production-ready backend system built with Django, following defense-in-depth security principles, OWASP Top 10 best practices, and enterprise-grade standards.

### Key Principles

- **Zero Trust**: Every API requires authentication unless explicitly public
- **Role-Based Access Control (RBAC)**: Strict permission enforcement
- **Least Privilege**: Users have minimum necessary access
- **Secure by Default**: Security is built-in, not bolted on
- **Fully Auditable**: Complete audit trail of all critical actions

---

## 🏗️ Architecture

### Application Modules

```
robostar/
├── users/              # User management with custom user model
├── auth_service/       # Authentication & JWT token management
├── products/           # Product catalog management
├── inventory/          # Stock management with race condition protection
├── orders/             # Order processing & fulfillment
├── payments/           # Payment processing (append-only)
├── audit_logs/         # Immutable audit trail
├── admin_dashboard/    # Admin analytics & reporting
└── core/              # Shared utilities, permissions, middleware
```

### API Structure

```
/api/v1/
├── auth/              # Authentication endpoints
├── users/             # User management
├── products/          # Product catalog
├── inventory/         # Inventory management
├── orders/            # Order management
├── payments/          # Payment processing
└── admin-dashboard/   # Admin analytics
```

---

## 🛠️ Tech Stack

- **Backend Framework**: Django 4.2 LTS
- **API Framework**: Django Rest Framework
- **Authentication**: Django SimpleJWT
- **Database**: PostgreSQL
- **Cache & Queue**: Redis
- **Task Queue**: Celery
- **Password Hashing**: Argon2
- **API Documentation**: drf-spectacular (OpenAPI/Swagger)

---

## ✨ Features

### Authentication & Authorization

- ✅ JWT-based authentication (access + refresh tokens)
- ✅ Token rotation & blacklisting
- ✅ Email verification
- ✅ Password reset flow
- ✅ Account lockout after failed attempts
- ✅ Role-based access control (Customer, Admin, Operations)
- ✅ Password complexity validation

### User Management

- ✅ Custom user model (email as username)
- ✅ User roles with different permissions
- ✅ Profile management
- ✅ Account activation/deactivation
- ✅ Password change
- ✅ Failed login tracking

### Product Management

- ✅ Product catalog with categories
- ✅ Soft delete for products
- ✅ Product search & filtering
- ✅ Featured products
- ✅ SEO metadata
- ✅ Public read access, admin-only write

### Inventory Management

- ✅ Stock tracking
- ✅ Race condition protection (`select_for_update`)
- ✅ Stock reservation for orders
- ✅ Low stock alerts
- ✅ Inventory transaction history
- ✅ Operations & Admin access only

### Order Management

- ✅ Order creation with stock reservation
- ✅ Order status tracking
- ✅ Immutable orders after confirmation
- ✅ Price stored server-side (prevents tampering)
- ✅ Order status history
- ✅ Customer & admin notes

### Payment Processing

- ✅ Append-only payment records
- ✅ Idempotent payment APIs
- ✅ Multiple payment methods
- ✅ Refund support
- ✅ Payment gateway integration ready

### Audit Logging

- ✅ Immutable audit trail
- ✅ All critical actions logged
- ✅ IP address tracking
- ✅ User agent tracking
- ✅ Admin-only access

### Admin Dashboard

- ✅ Real-time statistics
- ✅ Revenue analytics
- ✅ Order management
- ✅ User management
- ✅ IP allowlisting for admin access

---

## 🔒 Security

### Authentication Security

- Short-lived JWT access tokens (5-10 minutes)
- Refresh token rotation
- Token blacklisting on logout
- Email verification before first login
- Account lockout after 5 failed attempts (configurable)
- Password complexity requirements (10+ chars, mixed case, numbers, special chars)

### API Security

- Rate limiting on authentication endpoints
- CSRF protection
- CORS configuration
- Input validation on all endpoints
- SQL injection protection (ORM)
- XSS protection

### Data Security

- Passwords hashed with Argon2
- Sensitive data encrypted at rest
- No secrets in code (environment variables)
- Database connection pooling
- Audit logs are immutable

### Admin Security

- Admin panel restricted by IP allowlist (configurable)
- Separate admin credentials
- Two-factor authentication ready
- All admin actions logged

### Concurrency & Race Conditions

- `select_for_update()` for stock updates
- Database transactions for critical operations
- Optimistic locking where appropriate
- Idempotent payment APIs

---

## 🚀 Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 7+

### 1. Clone & Install Dependencies

```bash
# Clone repository
git clone <repository-url>
cd robostarprod

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings
# IMPORTANT: Generate a new SECRET_KEY
```

**Critical Environment Variables:**

```env
SECRET_KEY=<generate-using-django-get_random_secret_key>
DEBUG=False
ENVIRONMENT=production

DATABASE_URL=postgresql://user:password@localhost:5432/robostar_db
REDIS_URL=redis://localhost:6379/0

JWT_ACCESS_TOKEN_LIFETIME=10
JWT_REFRESH_TOKEN_LIFETIME=1440

EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=your-email@example.com
EMAIL_HOST_PASSWORD=your-password

ADMIN_IP_ALLOWLIST=  # Comma-separated IPs
```

### 3. Database Setup

```bash
# Create database
createdb robostar_db

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### 4. Run Development Server

```bash
# Run Django server
python manage.py runserver

# In separate terminal, run Celery worker
celery -A config worker -l info

# In separate terminal, run Celery beat (for scheduled tasks)
celery -A config beat -l info
```

### 5. Access the Application

- **API**: http://localhost:8000/api/v1/
- **Admin Panel**: http://localhost:8000/admin/
- **API Documentation**: http://localhost:8000/api/docs/
- **Health Check**: http://localhost:8000/health/

---

## 📚 API Documentation

### Authentication Endpoints

```
POST /api/v1/auth/register/          - Register new user
POST /api/v1/auth/login/             - Login user
POST /api/v1/auth/logout/            - Logout user
POST /api/v1/auth/token/refresh/     - Refresh access token
POST /api/v1/auth/verify-email/      - Verify email
POST /api/v1/auth/forgot-password/   - Request password reset
POST /api/v1/auth/reset-password/    - Reset password
```

### User Endpoints

```
GET    /api/v1/users/me/             - Get current user profile
PATCH  /api/v1/users/me/             - Update current user profile
POST   /api/v1/users/change-password/ - Change password
GET    /api/v1/users/                - List users (Admin only)
GET    /api/v1/users/{id}/           - Get user by ID
```

### Product Endpoints

```
GET    /api/v1/products/             - List products (Public)
GET    /api/v1/products/{slug}/      - Get product detail (Public)
POST   /api/v1/products/             - Create product (Admin only)
PATCH  /api/v1/products/{slug}/      - Update product (Admin only)
DELETE /api/v1/products/{slug}/      - Soft delete product (Admin only)
```

### Order Endpoints

```
GET    /api/v1/orders/               - List orders
POST   /api/v1/orders/               - Create order
GET    /api/v1/orders/{id}/          - Get order detail
POST   /api/v1/orders/{id}/update-status/ - Update order status (Operations)
GET    /api/v1/orders/{id}/status-history/ - Get status history
```

### Payment Endpoints

```
GET    /api/v1/payments/             - List payments
POST   /api/v1/payments/initiate/    - Initiate payment
GET    /api/v1/payments/{id}/        - Get payment detail
POST   /api/v1/payments/refunds/create-refund/ - Create refund (Admin)
```

### Interactive Documentation

Visit `/api/docs/` for interactive Swagger UI documentation.

---

## 🌐 Deployment

### Production Checklist

- [ ] Set `DEBUG=False`
- [ ] Generate strong `SECRET_KEY`
- [ ] Configure production database
- [ ] Set up Redis for caching
- [ ] Configure email settings
- [ ] Set `ALLOWED_HOSTS`
- [ ] Configure CORS allowed origins
- [ ] Set up SSL/TLS certificates
- [ ] Configure admin IP allowlist
- [ ] Set up monitoring & logging
- [ ] Configure backup strategy
- [ ] Set up Celery workers

### Using Gunicorn

```bash
# Install gunicorn (already in requirements.txt)
pip install gunicorn

# Run with gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### Using Docker (Future)

```dockerfile
# TODO: Add Dockerfile
```

### Environment-Specific Settings

```bash
# Development
export DJANGO_SETTINGS_MODULE=config.settings.development
python manage.py runserver

# Staging
export DJANGO_SETTINGS_MODULE=config.settings.staging
gunicorn config.wsgi:application

# Production
export DJANGO_SETTINGS_MODULE=config.settings.production
gunicorn config.wsgi:application
```

### Database Migrations

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Check for migration issues
python manage.py migrate --check
```

### Static Files

```bash
# Collect static files for production
python manage.py collectstatic --noinput
```

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific app tests
pytest users/
pytest orders/

# Run with coverage
pytest --cov=. --cov-report=html
```

---

## 📊 Monitoring

### Health Check

```bash
curl http://localhost:8000/health/
```

### Logs

Logs are stored in `/logs/` directory:

- `robostar.log` - General application logs
- `security.log` - Security-related events

### Metrics to Monitor

- API response times
- Database connection pool
- Redis connection status
- Celery task queue length
- Failed login attempts
- Order processing time
- Payment success rate

---

## 🔧 Maintenance

### Create Admin User

```bash
python manage.py createsuperuser
```

### Clear Cache

```bash
python manage.py shell
>>> from django.core.cache import cache
>>> cache.clear()
```

### Backup Database

```bash
pg_dump robostar_db > backup_$(date +%Y%m%d).sql
```

---

## 📞 Support

For issues or questions, contact: support@robostar.in

---

## 📄 License

Proprietary - RoboSTAR © 2026

---

## 🔐 Security Disclosure

If you discover a security vulnerability, please email security@robostar.in. Do not create public GitHub issues for security vulnerabilities.

---

**Built with ❤️ for Indian Wellness & E-Commerce**

**Launch Date: February 2026** 🚀
