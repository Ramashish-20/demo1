# 💳 Payment Gateway Integration - Quick Start

## What's Implemented

Your Virtual Interior Designer now has a complete payment system with **Razorpay**:

✅ User login/signup stores email  
✅ Pro/Premium/Ultra plan selection  
✅ Razorpay payment checkout integration  
✅ Payment signature verification  
✅ Automatic plan upgrade after payment  
✅ MongoDB plan storage  

---

## 🚀 Quick Setup (5 Minutes)

### Step 1: Get Razorpay API Keys (Free)
1. Go to https://dashboard.razorpay.com
2. Sign up with your email
3. Navigate to **Settings → API Keys**
4. Copy your **Test Key ID** (starts with `rzp_test_`)
5. Copy your **Test Key Secret**

### Step 2: Set Environment Variables

**Windows (PowerShell):**
```powershell
$env:RAZORPAY_KEY_ID="rzp_test_xxxxx"
$env:RAZORPAY_KEY_SECRET="rzp_test_xxxxx"
python backend/app.py
```

**Windows (Command Prompt):**
```cmd
setx RAZORPAY_KEY_ID "rzp_test_xxxxx"
setx RAZORPAY_KEY_SECRET "rzp_test_xxxxx"
python backend/app.py
```

### Step 3: Update Frontend
Edit `frontend/pricing.html` around line 57:
```javascript
key: 'rzp_test_your_actual_key_id_here', // Replace with YOUR Key ID
```

### Step 4: Start Services
```bash
# Terminal 1: Start MongoDB
mongod

# Terminal 2: Start Flask Backend
cd backend
python app.py

# Terminal 3: Open Frontend
# Open index.html in your browser
```

---

## 💰 Plan Pricing

| Plan | Price | Duration | Features |
|------|-------|----------|----------|
| **Free** (Default) | Free | - | 3 Design Chances, Modern + Minimal Styles |
| **Pro** | ₹499 | /month | Unlimited Chances + Traditional style |
| **Premium** | ₹899 | /month | All 10+ Styles + Furniture Placement |
| **Ultra** | ₹2,000 | /year | All Premium features + PDF Reports + Priority Support |

---

## 🧪 Testing Payment Flow

### Use these test card details:
- **Card Number**: `4111 1111 1111 1111`
- **Expiry**: Any future date (e.g., 12/25)
- **CVV**: Any 3 digits (e.g., 123)
- **Name**: Anything

### Payment Flow:
1. User logs in → home page
2. User clicks "Upgrade" or goes to Pricing
3. Selects Pro/Premium/Ultra plan
4. Razorpay checkout opens
5. Use test card above
6. After payment → Plan updated in database

---

## 📱 User Journey

```
Signup Page
    ↓
    → Auto-login with Free plan (3 design chances)
    ↓
Home Page
    ↓
    → Click "Pricing" → Pricing Page
    ↓
Select Plan (Pro/Premium/Ultra)
    ↓
    → Razorpay Checkout opens
    ↓
Enter Payment Details
    ↓
    → Payment verification
    ↓
Plan Upgraded ✅
    ↓
Preferences Page (unlimited designs!)
```

---

## 🔄 How It Works Behind The Scenes

### Frontend (pricing.html)
1. **Click Button** → `handleSubscription('Pro')`
2. **Creates Order** → POST `/api/create-order`
3. **Opens Checkout** → `new Razorpay(options)`
4. **On Success** → POST `/api/verify-payment`
5. **Updates Local Storage** → Plan saved

### Backend (app.py)
1. **Create Order** → Razorpay API returns order_id
2. **Verify Signature** → HMAC-SHA256 verification
3. **Update Database** → MongoDB plan updated
4. **Return Success** → Frontend shows confetti 🎉

### Database (MongoDB)
```json
{
  "email": "user@example.com",
  "plan": "Premium",
  "payment_id": "pay_xxxxx",
  "order_id": "order_xxxxx",
  "usage_count": 5
}
```

---

## ⚙️ Customization

### Change Plan Prices
Edit `backend/app.py` (line ~32):
```python
PLAN_PRICING = {
    "Pro": {"amount": 49900, "currency": "INR", "duration": "month"},  # ₹499
    "Premium": {"amount": 89900, "currency": "INR", "duration": "month"},  # ₹899
    "Ultra": {"amount": 200000, "currency": "INR", "duration": "year"}  # ₹2,000
}
# Note: Amount is in PAISE (₹1 = 100 paise)
```

### Add More Plans
1. Add to `PLAN_PRICING` in `app.py`
2. Add button to `pricing.html`:
```html
<button onclick="handleSubscription('NewPlan')">Select New Plan</button>
```

---

## 🐛 Troubleshooting

### "Invalid signature" error
- ❌ Wrong API secret → Check .env file
- ❌ API keys mismatch → Restart Python with correct variables
- ✅ Verify in Razorpay dashboard → Settings → API Keys

### "Backend server failed"
- ❌ Flask not running → `python backend/app.py`
- ❌ MongoDB not running → `mongod`
- ❌ Wrong URL → Check `http://127.0.0.1:5000` in frontend

### Plan not updating after payment
- ❌ MongoDB not connected → Restart `mongod`
- ❌ User email not stored → Check localStorage
- ✅ Check database: `db.users.find()`

### Checkout modal doesn't open
- ❌ Wrong Key ID in frontend → Update `pricing.html` line 57
- ❌ Razorpay script not loaded → Check CDN link

---

## 🔐 Security Checklist

- [ ] API Secret never exposed in frontend ✓ (Stored on backend)
- [ ] Signature verification on backend ✓ (HMAC-SHA256)
- [ ] Email validation before payment ✓ (Must be logged in)
- [ ] CORS enabled for APIs ✓ (Frontend only)
- [ ] MongoDB authenticated (Optional - Add auth if public)
- [ ] Use HTTPS in production ⚠️ (Important!)

---

## 📊 Monitoring Payments

### Check all payments in MongoDB:
```
use interior_designer_db
db.users.find({"payment_id": {$exists: true}})
```

### Check user plan status:
```
db.users.findOne({"email": "user@example.com"})
```

### View in Razorpay Dashboard:
- Go to https://dashboard.razorpay.com → Payments
- Filter by date, amount, or status

---

## 🚀 Going Live

When ready for production:

1. **Get Live Keys** → https://dashboard.razorpay.com → Settings
2. **Update Backend**:
   ```
   RAZORPAY_KEY_ID=rzp_live_xxxxx
   RAZORPAY_KEY_SECRET=rzp_live_xxxxx
   ```
3. **Update Frontend** (`pricing.html`):
   ```javascript
   key: 'rzp_live_your_key_id'
   ```
4. **Enable SSL/HTTPS** on your server
5. **Test thoroughly** with actual payments

---

## 📞 Support

- **Razorpay Docs**: https://razorpay.com/docs
- **Razorpay Support**: support@razorpay.com
- **Test API Key**: Always use `rzp_test_*` for testing

---

**Happy Payments! 💰**
