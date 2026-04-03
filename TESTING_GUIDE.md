# Testing Payment Gateway - User Manual

## Complete User Testing Workflow

### Prerequisites
- ✅ Python dependencies installed (`pip install -r backend/requirements.txt`)
- ✅ MongoDB running (`mongod`)
- ✅ Frontend files ready
- ✅ Razorpay test API keys configured

---

## 🧪 Test Scenario 1: Free User Signup & Upgrade to Pro

### Step 1: Create Account
1. Open `frontend/signup.html` in browser
2. Enter:
   - Full Name: "Test User"
   - Email: "testuser@example.com"
   - Password: "test123"
   - Confirm: "test123"
3. Click **Sign Up**
4. ✅ Should redirect to home page

### Step 2: Check localStorage
Open Browser DevTools (F12) → Console:
```javascript
console.log(localStorage.getItem('userPlan'))  // Should be "Free"
console.log(localStorage.getItem('userEmail'))  // Should be "testuser@example.com"
console.log(localStorage.getItem('usageCount'))  // Should be "0"
```

### Step 3: Go to Design Page
1. Click **"Get Started"** button
2. Try to generate a design
3. Should work (has 3 free chances)

### Step 4: Upgrade to Pro Plan
1. Click **"Pricing"** link in navbar
2. Click **"Select Pro"** button
3. Razorpay checkout should open

### Step 5: Complete Test Payment
1. Use test card: `4111 1111 1111 1111`
2. Expiry: Any future date
3. CVV: Any 3 digits
4. Name: Any name
5. Click **"Pay"**

### Step 6: Verify Payment Success
1. Browser should show confetti animation 🎉
2. Check localStorage:
```javascript
console.log(localStorage.getItem('userPlan'))  // Should be "Pro"
```
3. Check MongoDB:
```
db.users.findOne({"email": "testuser@example.com"})
// Should have "plan": "Pro" and payment_id field
```

### Step 7: Try Design Again
1. Go back to preferences
2. Can now use unlimited designs
3. Additional styles (Traditional) should be available

---

## 🧪 Test Scenario 2: Login → Upgrade to Premium

### Step 1: Login with Existing Account
1. Open `frontend/login.html`
2. Enter credentials from previous test:
   - Email: "testuser@example.com"
   - Password: "test123"
3. Click **Login**

### Step 2: Verify Restoration
```javascript
console.log(localStorage.getItem('userPlan'))  // Should be "Pro" (from previous payment)
console.log(localStorage.getItem('userEmail'))  // Should be "testuser@example.com"
```

### Step 3: Upgrade to Premium
1. Go to **Pricing** page
2. Click **"Go Premium"** button
3. Complete payment with same test card

### Step 4: Verify
```
db.users.findOne({"email": "testuser@example.com"})
// plan should now be "Premium"
```

---

## 🧪 Test Scenario 3: Direct Design Page Click (Homepage)

### Step 1: On Home Page
1. Click any design style card (Modern, Minimal, Traditional, etc.)
2. Should be redirected to Preferences page
3. Selected style should be highlighted

### Step 2: Verify Style Selection
```javascript
console.log(document.querySelector('.style-card.active').innerText)
// Should show the clicked style name
```

---

## 🧪 Test Scenario 4: Payment Failure Handling

### Step 1: Start Payment
1. Go to Pricing page
2. Click "Select Pro"
3. Razorpay opens

### Step 2: Close Without Payment
1. Close the modal (X button)
2. Should show "Payment cancelled!" alert
3. Remain on pricing page

### Step 3: Try Invalid Payment
1. Open checkout again
2. Enter invalid card: `0000 0000 0000 0000`
3. Razorpay will show error
4. Allow user to try again

---

## ✅ Checklist: Backend Verification

### Endpoint 1: Create Order
```bash
curl -X POST http://127.0.0.1:5000/api/create-order \
  -H "Content-Type: application/json" \
  -d '{"plan":"Pro","email":"test@example.com"}'

# Expected Response:
# {
#   "status": "success",
#   "order_id": "order_xxxxx",
#   "amount": 49900,
#   "currency": "INR"
# }
```

### Endpoint 2: Verify Payment
```bash
curl -X POST http://127.0.0.1:5000/api/verify-payment \
  -H "Content-Type: application/json" \
  -d '{
    "razorpay_payment_id":"pay_xxxxx",
    "razorpay_order_id":"order_xxxxx",
    "razorpay_signature":"signature_xxxxx",
    "email":"test@example.com",
    "plan":"Pro"
  }'

# Expected Response:
# {
#   "status": "success",
#   "message": "Plan upgraded to Pro",
#   "plan": "Pro"
# }
```

---

## 🗄️ MongoDB Verification

### Check All Users
```
use interior_designer_db
db.users.find()
```

### Check Specific User
```
db.users.findOne({"email": "testuser@example.com"})

// Example output:
// {
//   _id: ObjectId("..."),
//   email: "testuser@example.com",
//   password: "test123",
//   plan: "Premium",
//   usage_count: 5,
//   payment_id: "pay_xxxxx",
//   order_id: "order_xxxxx"
// }
```

### Delete Test User (to retest)
```
db.users.deleteOne({"email": "testuser@example.com"})
```

---

## 🔍 Browser DevTools Testing

### Console Commands to Test

```javascript
// Check all stored data
console.table(localStorage)

// Simulate payment success
localStorage.setItem('userPlan', 'Premium')
localStorage.setItem('userEmail', 'test@example.com')

// Check payment status
fetch('http://127.0.0.1:5000/api/create-order', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({plan: 'Pro', email: 'test@example.com'})
}).then(r => r.json()).then(console.log)
```

---

## 🐛 Common Issues & Fixes

### Issue: "Invalid signature" error
**Cause**: API secret doesn't match  
**Fix**:
1. Check environment variables are set correctly
2. Restart Python: `python backend/app.py`
3. Verify in Razorpay dashboard

### Issue: "Backend server failed"
**Cause**: Flask not running or wrong URL  
**Fix**:
1. Start Flask: `cd backend && python app.py`
2. Check console for error messages
3. Verify MongoDB is running: `mongod`

### Issue: Checkout modal doesn't open
**Cause**: Invalid Key ID or Razorpay script error  
**Fix**:
1. Update `pricing.html` line ~57 with correct Key ID
2. Check browser console for errors (F12)
3. Verify Razorpay CDN is loaded

### Issue: Plan doesn't update after payment
**Cause**: MongoDB not connected or user email issue  
**Fix**:
1. Check MongoDB is running
2. Verify email is stored correctly in localStorage
3. Check backend logs for database errors

---

## 📊 Performance Testing

### Measure Payment Flow Time
```javascript
// In browser console
const start = Date.now();
// Complete payment...
console.log(`Payment took ${Date.now() - start}ms`)
```

### Load Testing Multiple Payments
Run this script:
```bash
# backend/test_payments.py
import requests
import time

for i in range(5):
    response = requests.post(
        'http://127.0.0.1:5000/api/create-order',
        json={'plan': 'Pro', 'email': f'test{i}@example.com'}
    )
    print(f"Payment {i+1}: {response.json()}")
    time.sleep(1)
```

---

## ✨ Final Verification Checklist

Before deploying to production:

- [ ] User signup works → Email stored in localStorage
- [ ] User login works → Email and plan restored
- [ ] Free plan shows 3 chances limit
- [ ] Pricing page accessible when logged in
- [ ] Razorpay checkout opens with correct amount
- [ ] Test payment succeeds with test card
- [ ] Plan updated in localStorage after payment
- [ ] Plan updated in MongoDB after payment
- [ ] Design page shows new features for upgraded plan
- [ ] Logout and login → Plan persists
- [ ] Payment history visible in Razorpay dashboard

---

**Ready to test? Let's go! 🚀**
