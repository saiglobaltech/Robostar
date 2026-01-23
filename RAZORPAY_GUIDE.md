# 💳 Razorpay Integration Guide

## 📋 **Prerequisites**

### 1. Razorpay Account Setup
1. Sign up at https://razorpay.com/
2. Complete KYC verification:
   - PAN Card
   - Bank Account Details
   - Business Information
   - GST (if applicable)
3. Activate account (may take 24-48 hours)

### 2. Get API Credentials
1. Login to https://dashboard.razorpay.com/
2. Navigate to **Settings** → **API Keys**
3. Generate keys for:
   - **Test Mode** (for development)
   - **Live Mode** (for production after approval)
4. Copy:
   - Key ID (e.g., `rzp_test_xxxxxxxxxx`)
   - Key Secret (keep this secure!)

### 3. Setup Webhooks
1. Go to **Settings** → **Webhooks**
2. Add webhook URL: `https://yourdomain.com/api/v1/payments/webhook/`
3. Select events to listen:
   - `payment.captured`
   - `payment.failed`
   - `refund.created`
   - `refund.processed`
4. Copy **Webhook Secret**

---

## ⚙️ **Configuration**

### Update .env file
```env
# Razorpay Test Keys (Development)
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxx
RAZORPAY_KEY_SECRET=your_secret_key_here
RAZORPAY_WEBHOOK_SECRET=your_webhook_secret_here

# Razorpay Live Keys (Production - add when approved)
# RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxx
# RAZORPAY_KEY_SECRET=your_live_secret_key
# RAZORPAY_WEBHOOK_SECRET=your_live_webhook_secret
```

---

## 🔧 **Implementation**

### Package Installed ✅
```bash
razorpay==1.4.2  # Already added to requirements.txt
```

### Service Created ✅
- **File:** `payments/razorpay_service.py`
- **Methods:**
  - `create_order()` - Create Razorpay order
  - `verify_payment_signature()` - Verify payment completion
  - `verify_webhook_signature()` - Verify webhook authenticity
  - `fetch_payment()` - Get payment details
  - `refund_payment()` - Process refunds
  - `capture_payment()` - Capture authorized payments

---

## 📝 **Usage Examples**

### 1. Create Order (Frontend Flow)
```python
from payments.razorpay_service import razorpay_service

# In your payment initiate endpoint
order_data = razorpay_service.create_order(
    amount=order.total,  # Amount in rupees
    currency='INR',
    receipt=str(order.order_number),
    notes={
        'order_id': str(order.id),
        'user_email': order.user.email
    }
)

if order_data['success']:
    # Return to frontend
    return {
        'razorpay_order_id': order_data['order_id'],
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'amount': order_data['amount'],
        'currency': order_data['currency']
    }
```

### 2. Frontend Integration (React/HTML)
```javascript
// Include Razorpay checkout script
<script src="https://checkout.razorpay.com/v1/checkout.js"></script>

// Payment options
const options = {
    key: razorpay_key_id, // From backend
    amount: amount_in_paise, // From backend
    currency: "INR",
    name: "RoboSTAR",
    description: "Order Payment",
    order_id: razorpay_order_id, // From backend
    handler: function (response) {
        // Send to backend for verification
        fetch('/api/v1/payments/verify/', {
            method: 'POST',
            body: JSON.stringify({
                razorpay_order_id: response.razorpay_order_id,
                razorpay_payment_id: response.razorpay_payment_id,
                razorpay_signature: response.razorpay_signature
            })
        });
    },
    prefill: {
        name: user_name,
        email: user_email,
        contact: user_phone
    },
    theme: {
        color: "#3399cc"
    }
};

const razorpay = new Razorpay(options);
razorpay.open();
```

### 3. Verify Payment (Backend)
```python
# In your verify endpoint
from payments.razorpay_service import razorpay_service

is_valid = razorpay_service.verify_payment_signature(
    razorpay_order_id=data['razorpay_order_id'],
    razorpay_payment_id=data['razorpay_payment_id'],
    razorpay_signature=data['razorpay_signature']
)

if is_valid:
    # Update payment status to COMPLETED
    payment.status = PaymentStatus.COMPLETED
    payment.gateway_transaction_id = data['razorpay_payment_id']
    payment.completed_at = timezone.now()
    payment.save()
    
    # Update order status
    order.status = OrderStatus.CONFIRMED
    order.save()
```

### 4. Process Refund
```python
from payments.razorpay_service import razorpay_service

result = razorpay_service.refund_payment(
    payment_id=payment.gateway_transaction_id,
    amount=refund_amount,  # Optional, None for full refund
    notes={'reason': 'Customer request'}
)

if result['success']:
    # Create refund record
    refund = Refund.objects.create(
        payment=payment,
        amount=refund_amount,
        reason='Customer request',
        status='PENDING',
        gateway_refund_id=result['refund_id']
    )
```

---

## 🎯 **Payment Methods Supported**

Razorpay supports all major payment methods in India:

1. **💳 Cards**
   - Credit Cards (Visa, MasterCard, Amex, RuPay)
   - Debit Cards (All major banks)
   - International Cards

2. **📱 UPI**
   - GPay, PhonePe, Paytm, BHIM
   - Any UPI app

3. **🏦 Net Banking**
   - 58+ banks supported
   - All major Indian banks

4. **👛 Wallets**
   - Paytm, PhonePe, Amazon Pay
   - Mobikwik, Freecharge, Ola Money

5. **📊 EMI**
   - Credit Card EMI
   - Cardless EMI (ZestMoney, LazyPay)

6. **💵 Cash on Delivery**
   - Can be enabled separately

---

## 🔐 **Security Best Practices**

### 1. Never Expose Secrets
```python
# ❌ WRONG
razorpay_key_secret = "rzp_live_xxxxxx"

# ✅ CORRECT
from django.conf import settings
key_secret = settings.RAZORPAY_KEY_SECRET
```

### 2. Always Verify Signatures
```python
# Verify every payment callback
if not razorpay_service.verify_payment_signature(...):
    return Response({'error': 'Invalid signature'}, status=403)
```

### 3. Use Webhook for Reliability
- Payment callbacks can fail on frontend
- Webhooks ensure you get payment updates
- Always verify webhook signatures

### 4. Amount Validation
```python
# Verify amount matches order total
if payment_amount != order.total:
    raise ValidationError("Amount mismatch")
```

### 5. Idempotency
- Use idempotency keys to prevent duplicate payments
- Already implemented in Payment model

---

## 🔗 **API Endpoints to Update**

### 1. Payment Initiate
**File:** `payments/views.py` → `PaymentViewSet.initiate()`
```python
# Replace TODO with:
order_data = razorpay_service.create_order(
    amount=order.total,
    receipt=str(order.order_number),
    notes={'order_id': str(order.id)}
)

payment.gateway = 'razorpay'
payment.gateway_response = order_data
payment.save()
```

### 2. Payment Verify (Create New)
```python
@action(detail=False, methods=['post'])
def verify(self, request):
    """Verify Razorpay payment"""
    # Implementation needed
    pass
```

### 3. Webhook Handler (Create New)
```python
@action(detail=False, methods=['post'], permission_classes=[AllowAny])
def webhook(self, request):
    """Handle Razorpay webhooks"""
    # Implementation needed
    pass
```

---

## 🧪 **Testing**

### Test Mode
- Use test API keys (rzp_test_xxx)
- Test cards: https://razorpay.com/docs/payments/payments/test-card-upi-details/
- Common test card: `4111 1111 1111 1111`
- CVV: Any 3 digits
- Expiry: Any future date

### Test Webhooks Locally
```bash
# Use ngrok for local webhook testing
ngrok http 8000

# Update webhook URL in Razorpay dashboard
https://xxx.ngrok.io/api/v1/payments/webhook/
```

---

## 💰 **Pricing**

### Transaction Fees (as of 2026)
- **Domestic Cards:** 2% + GST
- **International Cards:** 3% + GST
- **UPI:** 0% (until certain limit)
- **Net Banking:** 2% + GST
- **Wallets:** 2% + GST

### Settlement Time
- **Instant Settlement:** T+0 (paid feature)
- **Standard:** T+1 to T+3 days

---

## 📞 **Support & Resources**

- **Dashboard:** https://dashboard.razorpay.com/
- **Documentation:** https://razorpay.com/docs/
- **API Reference:** https://razorpay.com/docs/api/
- **Test Cards:** https://razorpay.com/docs/payments/payments/test-card-upi-details/
- **Support:** support@razorpay.com
- **Phone:** 080-68723800

---

## ✅ **Next Steps**

1. **Sign up & Get Credentials** (30 mins)
2. **Update .env with test keys** (5 mins)
3. **Test payment flow** (1 hour)
4. **Implement webhook handler** (2 hours)
5. **Frontend integration** (3-4 hours)
6. **Complete KYC for live mode** (1-2 days)
7. **Switch to live keys** (Production)

---

## 🚀 **Quick Start Commands**

```bash
# Already installed
pip install razorpay==1.4.2

# Update environment
cp .env.example .env
# Add your Razorpay keys to .env

# Test the service
python manage.py shell
>>> from payments.razorpay_service import razorpay_service
>>> razorpay_service.create_order(100, receipt='TEST001')
```

Your Razorpay integration is ready! Just add your API keys and start testing. 🎉
