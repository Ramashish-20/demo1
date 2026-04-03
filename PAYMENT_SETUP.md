# Payment Gateway Setup Guide

## Overview
This application integrates **Razorpay** payment gateway for processing Pro, Premium, and Ultra plan subscriptions.

## Setup Instructions

### 1. Create Razorpay Account
- Visit [Razorpay Dashboard](https://dashboard.razorpay.com)
- Sign up with your email
- Verify your email and complete KYC

### 2. Get API Keys
1. Go to **Settings** → **API Keys**
2. Copy your **Key ID** (starts with `rzp_test_` in test mode or `rzp_live_` in production)
3. Copy your **Key Secret**

### 3. Configure Environment Variables

#### Option A: Using .env file (Recommended)
Create a `.env` file in the `backend/` directory:
```
RAZORPAY_KEY_ID=rzp_test_your_key_id_here
RAZORPAY_KEY_SECRET=rzp_test_your_key_secret_here
```

#### Option B: Linux/Mac - Set Environment Variables
```bash
export RAZORPAY_KEY_ID="rzp_test_your_key_id_here"
export RAZORPAY_KEY_SECRET="rzp_test_your_key_secret_here"
python app.py
```

#### Option C: Windows PowerShell
```powershell
$env:RAZORPAY_KEY_ID="rzp_test_your_key_id_here"
$env:RAZORPAY_KEY_SECRET="rzp_test_your_key_secret_here"
python app.py
```

### 4. Update Frontend Configuration
Edit `frontend/pricing.html` and update the Razorpay Key ID in the JavaScript:
```javascript
const options = {
    key: 'rzp_test_your_actual_key_id_here', // Replace with your Key ID
    ...
};
```

### 5. Plan Pricing Configuration
Current pricing in `backend/app.py`:
- **Pro**: ₹499/month
- **Premium**: ₹899/month
- **Ultra**: ₹2,000/year

To modify prices, edit the `PLAN_PRICING` dictionary in `app.py`:
```python
PLAN_PRICING = {
    "Pro": {"amount": 49900, "currency": "INR", "duration": "month"},
    "Premium": {"amount": 89900, "currency": "INR", "duration": "month"},
    "Ultra": {"amount": 200000, "currency": "INR", "duration": "year"}
}
```
*Note: Amounts are in paise (₹1 = 100 paise)*

## How It Works

### User Flow:
1. User clicks "Select Pro" / "Go Premium" / "Get Ultra Yearly" button
2. Application checks if user is logged in
3. Backend creates a Razorpay order with the plan amount
4. Razorpay Checkout modal opens
5. User enters payment details
6. Upon successful payment:
   - Razorpay returns payment signature
   - Backend verifies the signature
   - User's plan is updated in MongoDB
   - LocalStorage is updated with new plan
   - User sees success message

### Payment Flow in Code:

**Frontend (`pricing.html`):**
- `handleSubscription(planName)` → Creates order
- Razorpay API returns order ID
- Opens Razorpay Checkout modal
- On success → Calls `/api/verify-payment`

**Backend (`app.py`):**
- `/api/create-order` → Creates Razorpay order
- `/api/verify-payment` → Verifies signature, updates database

## Testing

### Test Mode (Default)
Use test credentials provided by Razorpay:
- **Test Card**: 4111 1111 1111 1111
- **Expiry**: Any future date
- **CVV**: Any 3 digits

### Live Mode
Replace `rzp_test_*` keys with `rzp_live_*` keys for production:
1. Set `RAZORPAY_KEY_ID=rzp_live_...`
2. Set `RAZORPAY_KEY_SECRET=rzp_live_...`
3. Update frontend script's `key` parameter

## Troubleshooting

### Error: "Backend server failed"
- Ensure Flask app is running: `python backend/app.py`
- Check MongoDB is running: `mongod`
- Verify CORS is enabled in `app.py`

### Error: "Invalid signature"
- Verify your Key Secret is correct
- Check that payment_id and order_id are correctly passed
- Ensure Razorpay credentials haven't changed

### Payment not updating in database
- Check MongoDB connection
- Verify user email is correctly passed
- Check backend logs for errors

## Verification

### Check User Plan in MongoDB:
```
use interior_designer_db
db.users.find({"email": "user@example.com"})
```

Look for `plan` field - should show "Pro", "Premium", or "Ultra" after payment.

## Security Notes
- Never hardcode API keys in frontend code
- Always verify signatures on the backend
- Use HTTPS in production
- Keep Razorpay library updated
- Use environment variables for sensitive data

## Support
- Razorpay Docs: https://razorpay.com/docs
- Integration Help: https://razorpay.com/docs/integration
- Test API: https://razorpay.com/docs/development/api
