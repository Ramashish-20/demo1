# 📊 Virtual Interior Designer - Architecture & Data Flow

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER BROWSER                                │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  Frontend (HTML/CSS/JavaScript)                           │  │
│  │  ┌──────────┬──────────┬──────────┬──────────┐            │  │
│  │  │  Home    │  Login   │ Pricing  │  Admin   │            │  │
│  │  │  Page    │  Page    │  Page    │Dashboard │            │  │
│  │  └──────────┴──────────┴──────────┴──────────┘            │  │
│  └───────────────────────────────────────────────────────────┘  │
│                           ↕ HTTP/JSON
│                  (Fetch API - CORS enabled)
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│              BACKEND SERVER (Flask on :5000)                    │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  app.py - REST API Endpoints                             │  │
│  │  ┌──────────────┬──────────────┬──────────────┐           │  │
│  │  │   /api/      │  /api/       │  /api/       │           │  │
│  │  │   signup     │  login       │  recommend   │           │  │
│  │  └──────────────┴──────────────┴──────────────┘           │  │
│  │  ┌──────────────┬──────────────┐                          │  │
│  │  │  /api/       │  /api/       │                          │  │
│  │  │  create-     │  verify-     │                          │  │
│  │  │  order       │  payment     │                          │  │
│  │  └──────────────┴──────────────┘                          │  │
│  └───────────────────────────────────────────────────────────┘  │
│                           ↕
│                    (PyMongo Driver)
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│           DATABASE (MongoDB on localhost:27017)                 │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │ Collections:                                              │  │
│  │ ┌─────────────┬──────────────┬──────────────┐            │  │
│  │ │   users     │   designs    │    admin     │            │  │
│  │ │ (email,     │ (email,      │ (email,      │            │  │
│  │ │  password,  │  style,      │  password,   │            │  │
│  │ │  plan,      │  image_url,  │  is_admin)   │            │  │
│  │ │  usage)     │  created_at) │              │            │  │
│  │ └─────────────┴──────────────┴──────────────┘            │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 User Flow Diagram

```
START
  │
  ├─→ Sign Up (signup.html)
  │     │
  │     └─→ POST /api/signup
  │         └─→ Create user in MongoDB
  │
  ├─→ Auto Login (plan = "Free")
  │     │
  │     └─→ Redirect to Home
  │
  ├─→ Home Page (index.html)
  │     │
  │     ├─→ Select Style/Room/Budget
  │     │
  │     ├─→ Click "Generate Design"
  │     │
  │     └─→ POST /api/recommend
  │         │
  │         ├─→ Check usage limit (3 for Free)
  │         │
  │         ├─→ Call Pollinations.ai
  │         │     └─→ Get AI image
  │         │
  │         ├─→ Save to MongoDB
  │         │
  │         └─→ Return image to frontend
  │
  ├─→ View Generated Image
  │
  ├─→ Upgrade Plan? (pricing.html)
  │     │
  │     ├─→ Select Pro/Premium/Ultra
  │     │
  │     ├─→ POST /api/create-order
  │     │
  │     ├─→ Razorpay Checkout Opens
  │     │
  │     ├─→ Enter Card Details
  │     │
  │     ├─→ POST /api/verify-payment
  │     │
  │     └─→ Plan upgraded in MongoDB
  │
  └─→ Continue with unlimited designs
```

---

## 📱 Component Interaction

```
┌──────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Browser)                        │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  signup.html                                            │    │
│  │  ┌─────────────────────────────────────────┐           │    │
│  │  │ Email: ________________                 │           │    │
│  │  │ Password: ________________               │           │    │
│  │  │ [Register Button] ────→ /api/signup     │           │    │
│  │  └─────────────────────────────────────────┘           │    │
│  └─────────────────────────────────────────────────────────┘    │
│                            ↓                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  index.html (Home - Main App)                           │    │
│  │  ┌─────────────────────────────────────────┐           │    │
│  │  │ Style:      [Dropdown ▼]                │           │    │
│  │  │ Room:       [Dropdown ▼]                │           │    │
│  │  │ Budget:     [Dropdown ▼]                │           │    │
│  │  │ Furniture:  [Text Input]                │           │    │
│  │  │ [Generate Design] ──→ /api/recommend    │           │    │
│  │  └─────────────────────────────────────────┘           │    │
│  │         ↓                                               │    │
│  │  ┌──────────────────┐                                   │    │
│  │  │  [AI Image]      │ ← Pollinations.ai                │    │
│  │  │  [Design]        │                                   │    │
│  │  └──────────────────┘                                   │    │
│  │         ↓                                               │    │
│  │  [Pricing] [Admin] [Preferences]                        │    │
│  │         ↓                                               │    │
│  │  ┌──────────────────────────────────────────┐          │    │
│  │  │  pricing.html                            │          │    │
│  │  │  ┌────────┬────────┬────────┬────────┐   │          │    │
│  │  │  │ Free   │  Pro   │Premium │ Ultra  │   │          │    │
│  │  │  │ ₹0     │ ₹499   │ ₹899   │₹2000/y │   │          │    │
│  │  │  │[Select]│[Select]│[Select]│[Select]│   │          │    │
│  │  │  └────────┴────────┴────────┴────────┘   │          │    │
│  │  │         ↓ /api/create-order               │          │    │
│  │  │  ┌──────────────────────────────────────┐ │          │    │
│  │  │  │  Razorpay Checkout                   │ │          │    │
│  │  │  │  Card: [________________]             │ │          │    │
│  │  │  │  [Pay] → /api/verify-payment         │ │          │    │
│  │  │  └──────────────────────────────────────┘ │          │    │
│  │  └──────────────────────────────────────────┘          │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

                             ↕ HTTP/JSON
         (All requests have CORS headers - Flask-CORS handles)

┌──────────────────────────────────────────────────────────────────┐
│                    BACKEND (app.py - Flask)                      │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Route Handler        Logic                  Database Action    │
│  ──────────────────────────────────────────────────────────────  │
│  POST /api/signup  →  Validate email    →   Insert user        │
│  POST /api/login   →  Check credentials →   Return plan        │
│  POST /api/        →  Generate prompt  →    Insert design      │
│       recommend       Call Pollinations     Update usage        │
│  POST /api/        →  Create UUID      →    Create order       │
│       create-order    Return order_id                           │
│  POST /api/        →  Verify payment   →    Update plan        │
│       verify-pay      Update MongoDB                            │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

                             ↕ PyMongo

┌──────────────────────────────────────────────────────────────────┐
│            DATABASE (MongoDB - NoSQL Collections)                │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Collection: users                                              │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ {                                                       │    │
│  │   "_id": ObjectId(...),                                 │    │
│  │   "email": "user@example.com",                          │    │
│  │   "password": "plaintext",                              │    │
│  │   "plan": "Free",                                       │    │
│  │   "usage_count": 2,                                     │    │
│  │   "created_at": "2024-01-15T10:30:00Z"                 │    │
│  │ }                                                       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  Collection: designs                                            │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ {                                                       │    │
│  │   "_id": ObjectId(...),                                 │    │
│  │   "email": "user@example.com",                          │    │
│  │   "style": "Modern",                                    │    │
│  │   "room_type": "Living Room",                           │    │
│  │   "designed_image": "https://image.pollinations.ai/...",│    │
│  │   "created_at": "2024-01-15T10:30:00Z"                 │    │
│  │ }                                                       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🔗 Request-Response Examples

### Signup Request
```
POST /api/signup
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "pass123"
}
```

**Response (201 Created)**
```json
{
  "message": "Success"
}
```

---

### Design Generation Request
```
POST /api/recommend
Content-Type: application/json

{
  "email": "user@example.com",
  "style": "Modern",
  "roomType": "Living Room",
  "budget": "High",
  "furniture": ["sofa", "coffee table"]
}
```

**Response (200 OK)**
```json
{
  "status": "Success",
  "ai_suggestion": "Consider integrated smart lighting.",
  "designed_image": "https://image.pollinations.ai/prompt/...",
  "current_usage": 1
}
```

---

### Payment Verification Request
```
POST /api/verify-payment
Content-Type: application/json

{
  "email": "user@example.com",
  "plan": "Pro"
}
```

**Response (200 OK)**
```json
{
  "status": "success"
}
```

---

## 📊 Data Models

### User Model
```python
{
  "email": String (unique),
  "password": String,
  "plan": String (Free | Pro | Premium | Ultra),
  "usage_count": Integer,
  "created_at": DateTime
}
```

### Design Model
```python
{
  "email": String,
  "style": String,
  "room_type": String,
  "budget": String,
  "furniture": [String],
  "designed_image": URL String,
  "ai_suggestion": String,
  "created_at": DateTime
}
```

### Plan Model
```python
{
  "Pro": {
    "amount": 49900,        # 499 INR in paise
    "currency": "INR",
    "duration": "month"
  },
  "Premium": {
    "amount": 89900,        # 899 INR in paise
    "currency": "INR",
    "duration": "month"
  },
  "Ultra": {
    "amount": 200000,       # 2000 INR in paise
    "currency": "INR",
    "duration": "year"
  }
}
```

---

## 🚀 Deployment Flow (Future)

```
├─ Frontend (Netlify/Vercel)
├─ Backend (Heroku/AWS/DigitalOcean)
└─ Database (MongoDB Atlas)
```

---

## 📈 Scaling Considerations

- **Frontend**: Static files - can be served from CDN
- **Backend**: Stateless Flask - can scale horizontally
- **Database**: MongoDB - supports sharding for large data

---

This is your complete Virtual Interior Designer architecture! 🎨
