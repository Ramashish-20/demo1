# Payment System - Quick Reference Card

## 🎯 At a Glance

| Item | Details |
|------|---------|
| **Payment Gateway** | Razorpay |
| **Plans** | Free, Pro (₹499), Premium (₹899), Ultra (₹2,000/year) |
| **Database** | MongoDB |
| **Backend** | Flask (Python) |
| **Frontend** | HTML/CSS/JavaScript |
| **Test Mode** | ✅ Enabled by default |
| **Live Mode** | 🔄 Switch keys when ready |

---

## 🚀 30-Second Setup

```bash
# 1. Install (1 minute)
pip install -r backend/requirements.txt

# 2. Get keys (2 minutes)
# Visit: https://dashboard.razorpay.com/settings/api-keys
# Copy: Key ID and Key Secret

# 3. Set variables (Windows PowerShell)
$env:RAZORPAY_KEY_ID="rzp_test_xxxxx"
$env:RAZORPAY_KEY_SECRET="rzp_test_xxxxx"

# 4. Start services
# Terminal 1: mongod
# Terminal 2: python backend/app.py
# Terminal 3: Open frontend/index.html
```

---

## 📝 Files to Update

### 1. Backend - app.py
✅ Already updated with payment endpoints

### 2. Frontend - pricing.html (Line ~57)
```javascript
key: 'YOUR_RAZORPAY_KEY_ID_HERE'  // Replace this!
```

### 3. Environment Variables
```
RAZORPAY_KEY_ID=rzp_test_xxxxx
RAZORPAY_KEY_SECRET=rzp_test_xxxxx
```

---

## 🧪 Test Card (Always Works)

```
Card Number: 4111 1111 1111 1111
Expiry: Any future date (e.g., 12/25)
CVV: Any 3 digits (e.g., 123)
Name: Anything
```

---

## 💳 Plan Details

```
Free       | 3 chances     | 2 styles    | ₹0
Pro        | Unlimited     | +1 style    | ₹499/month
Premium    | Unlimited     | 10+ styles  | ₹899/month
Ultra      | Unlimited     | Premium +   | ₹2,000/year
           |               | Reports...  |
```

---

## 🔄 Payment Flow (Simple)

```
Select Plan → Razorpay Opens → Enter Card → Pay → Plan Updated ✅
```

---

## ✅ Test Scenario (5 minutes)

1. **Signup**: testuser@example.com / test123
2. **Go to Pricing**: Click Pricing link
3. **Select Pro**: Click "Select Pro"
4. **Use Test Card**: 4111 1111 1111 1111
5. **Verify**: 
   - localStorage shows "Pro"
   - MongoDB has payment_id
   - Razorpay dashboard shows payment

---

## 🐛 Quick Fixes

| Problem | Solution |
|---------|----------|
| "Backend failed" | Start `python backend/app.py` |
| "Invalid signature" | Restart Python with correct env vars |
| "Checkout won't open" | Update Key ID in pricing.html |
| "Plan not updating" | Restart `mongod` |

---

## 📊 Check Status Commands

### MongoDB
```
db.users.findOne({"email": "testuser@example.com"})
```

### Browser Console
```javascript
localStorage.getItem('userPlan')
localStorage.getItem('userEmail')
```

### Razorpay Dashboard
```
https://dashboard.razorpay.com → Payments
```

---

## 🔐 Security Checklist

- ✅ Secret key never in frontend
- ✅ Signature verified on backend  
- ✅ Login required for payment
- ✅ CORS enabled
- ⚠️ Use HTTPS in production

---

## 📞 Need Help?

1. Check `QUICK_START.md` (5-min guide)
2. Check `TESTING_GUIDE.md` (test scenarios)
3. Check `PAYMENT_SETUP.md` (detailed setup)
4. Check backend logs: `python backend/app.py`
5. Check browser console: F12 → Console

---

## 🎯 Success Indicators

- [x] Signup stores email
- [x] Login restores plan
- [x] Pricing page loads
- [x] Razorpay opens on click
- [x] Test card processes
- [x] Plan updates in DB
- [x] localStorage updated
- [x] Design limits increased

---

## 💰 Going Live (3 Steps)

1. **Get Live Keys**: Razorpay Dashboard
2. **Update Environment**: `RAZORPAY_KEY_ID=rzp_live_...`
3. **Update Frontend**: `key: 'rzp_live_...'`

---

**That's it! You're ready to accept payments! 💳**
