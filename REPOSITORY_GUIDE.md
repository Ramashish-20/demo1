# 🎨 Virtual Interior Designer - Complete Repository Guide

## 📋 Summary

✅ **Virtual Environment**: Fresh venv created and all dependencies installed  
✅ **Backend**: Flask server ready to run  
✅ **Frontend**: HTML/CSS/JavaScript ready to use  
✅ **Database**: MongoDB required (separate installation)  

---

## 🏗️ Repository Architecture

### **Frontend Layer** (`frontend/` directory)
| File | Purpose |
|------|---------|
| `index.html` | 🏠 Main application - design generation interface |
| `login.html` | 🔐 User login page |
| `signup.html` | 📝 User registration page |
| `pricing.html` | 💳 Payment plans page (Free/Pro/Premium/Ultra) |
| `admin.html` | 👨‍💼 Admin dashboard |
| `preferences.html` | ⚙️ User preferences/settings |
| `how-it-works.html` | 📖 Tutorial page |
| `style.css` | 🎨 Main styling |
| `preferences.js` | ⚙️ Preferences logic |
| `login.css` | 🎨 Login page styling |
| `css/style.css` | Additional CSS |
| `js/script.js` | Frontend logic |
| `images/` | 📸 Style sample images (placeholders included; replace with your own assets) |
| `config.js` | API base URL for backend (`window.API_BASE`) |

**Frontend Framework**: Vanilla HTML/CSS/JavaScript (No framework dependencies)

---

### **Backend Layer** (`backend/` directory)
| File | Purpose |
|------|---------|
| `app.py` | 🚀 Flask REST API server with all endpoints |
| `requirements.txt` | 📦 Python dependencies |
| `uploads/` | 🖼️ Folder to store generated design images |

**Backend Dependencies** (in `requirements.txt`):
```
Flask==2.3.2              - Web framework
Flask-CORS==4.0.0         - Handle cross-origin requests
pymongo==4.4.1            - MongoDB database driver
PyJWT==2.11.0             - JWT authentication tokens
requests==2.31.0          - HTTP requests
Pillow==10.0.0            - Image processing
```

---

### **Database Layer**
**Type**: MongoDB (NoSQL)  
**Connection**: Configure with `MONGODB_URI` in `backend/.env` (MongoDB Atlas or local `mongodb://localhost:27017/...`). See `backend/.env.example`.  
**Collections**:
- `users` - User accounts & subscription plans
- `designs` - Generated design images
- `admin` - Admin credentials

---

## 🚀 How to Run

### **Prerequisites**
1. ✅ Python 3.8+ 
2. ✅ Virtual environment (`venv/`) with dependencies (`pip install -r backend/requirements.txt`)
3. ⚠️ **MongoDB** reachable via connection string (Atlas cloud or local install)

### **Step-by-Step Execution**

#### **Step 1: Backend environment**
```powershell
cd "c:\Users\aniket.pradhan\Downloads\interiordesign\backend"
copy .env.example .env
# Edit .env: set MONGODB_URI, JWT_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD
```
If you use **local MongoDB** instead of Atlas, set e.g. `MONGODB_URI=mongodb://127.0.0.1:27017` and ensure `mongod` is running (or `docker run -d -p 27017:27017 mongo`).

---

#### **Terminal 2: Start Flask Backend**
```powershell
# Navigate to project
cd "c:\Users\aniket.pradhan\Downloads\interiordesign"

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start Flask server
cd backend
python app.py
```

✅ Output you'll see:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

---

#### **Terminal 3: Open Frontend**
```powershell
# Option A: Using Python's built-in server
cd "c:\Users\aniket.pradhan\Downloads\interiordesign\frontend"
python -m http.server 8000

# Then visit: http://localhost:8000/index.html
```

```powershell
# Option B: Direct file open (if JavaScript allows local file access)
# Open: file:///c:\Users\aniket.pradhan\Downloads\interiordesign\frontend\index.html
```

```
# Option C: VS Code Live Server (Recommended)
# 1. Install "Live Server" extension in VS Code
# 2. Right-click on frontend/index.html
# 3. Select "Open with Live Server"
```

✅ Frontend should open in your default browser

---

## 💻 Component Breakdown

### **1. Frontend Components**

#### **Signup/Login Flow**
- User enters email & password on `signup.html`
- Credentials sent to `/api/signup` endpoint
- User auto-logged in with FREE plan
- Redirected to `index.html` (home page)

#### **Design Generation** (index.html)
- Select **Style**: Modern, Minimal, Luxury, Contemporary, Scandinavian, Traditional, Bohemian, Industrial
- Select **Room Type**: Living Room, Bedroom, Kitchen, Office, Bathroom, Dining Room
- Select **Budget**: Low, Medium, High
- Add **Furniture** (optional): Sofa, Table, Bed, Chair, etc.
- Click **"Generate Design"** button
- AI generates image and displays it

#### **Pricing Page** (pricing.html)
- Shows all subscription plans
- Free, Pro, Premium, Ultra options
- **Mock checkout**: confirm dialog simulates payment; backend upgrades plan without a real gateway (see [PAYMENT_SETUP.md](PAYMENT_SETUP.md))

#### **Admin Dashboard** (admin.html)
- Staff sign-in via **`POST /api/admin/login`** (credentials from `ADMIN_EMAIL` / `ADMIN_PASSWORD` in `backend/.env`)
- Lists users and their designs (`GET /api/admin/users`)
- Regular users sign in on `login.html`; use the **Admin portal** link for staff access

---

### **2. Backend Endpoints**

#### **Authentication**
```
POST /api/signup
Body: { "email": "user@example.com", "password": "pass123" }
Response: { "message": "Success" }
```

```
POST /api/login
Body: { "email": "user@example.com", "password": "pass123" }
Response: { "status": "success", "plan": "Free", "usage_count": 0 }
```

```
POST /api/admin/login
Body: { "email": "admin@example.com", "password": "..." }
Response: { "status": "success", "token": "<JWT>" }
```

```
GET /api/admin/users
Header: Authorization: Bearer <admin JWT>
Response: [ { "email", "name", "plan", "usage_count", "designs": [...] } ]
```

#### **Design Generation**
```
POST /api/recommend
Body: {
  "email": "user@example.com",
  "style": "Modern",
  "roomType": "Living Room",
  "budget": "High",
  "furniture": ["sofa", "table"]
}
Response: {
  "status": "Success",
  "ai_suggestion": "...",
  "designed_image": "https://image.pollinations.ai/...",
  "current_usage": 1
}
```

#### **Payment**
```
POST /api/create-order
Body: { "email": "user@example.com", "plan": "Pro" }
Response: { "order_id": "uuid", "status": "success" }
```

```
POST /api/verify-payment
Body: { "email": "user@example.com", "plan": "Pro" }
Response: { "status": "success" }
```

---

### **3. Database Schema**

#### **Users Collection**
```json
{
  "_id": ObjectId,
  "email": "user@example.com",
  "password": "plaintext_or_hashed",
  "plan": "Free",
  "usage_count": 2,
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### **Designs Collection**
```json
{
  "_id": ObjectId,
  "email": "user@example.com",
  "style": "Modern",
  "room_type": "Living Room",
  "budget": "High",
  "furniture": ["sofa", "table"],
  "designed_image": "https://image.pollinations.ai/...",
  "created_at": "2024-01-15T10:30:00Z"
}
```

---

## 🧪 Testing Workflow

### **Test 1: User Signup & Login**
1. Open frontend on `http://localhost:8000/index.html`
2. Click "Sign Up"
3. Enter: `testuser@example.com` / `test123`
4. Click "Register"
5. Check console - should show login success

### **Test 2: Generate Design**
1. On home page, fill form:
   - Style: Modern
   - Room: Living Room
   - Budget: High
2. Click "Generate Design"
3. Wait 3-5 seconds for AI to generate image
4. Image should display below form

### **Test 3: Check Usage Limit**
1. Generate 3 designs (Free plan limit)
2. On 4th attempt, should show: "Limit reached! Upgrade to continue"

### **Test 4: Upgrade Plan** (mock checkout)
1. Log in, open **Pricing**
2. Click **Select Pro** (or another paid plan)
3. Confirm the test dialog when prompted
4. `localStorage` `userPlan` and MongoDB `users.plan` should update to the chosen plan

---

## 🔧 Configuration Files

### **Frontend**
- `frontend/config.js` — set `window.API_BASE` if the API is not at `http://127.0.0.1:5000`.

### **Backend**
- `backend/.env` — copy from `backend/.env.example`. Required variables: `MONGODB_URI`, `JWT_SECRET`, `ADMIN_PASSWORD`. Optional: `MONGODB_DATABASE_NAME`, `ADMIN_EMAIL`.
- Do not commit `.env`. Passwords are stored hashed in MongoDB for new signups; legacy plaintext passwords are upgraded on next successful login.

---

## 📊 Subscription Plans

| Plan | Price | Duration | Features |
|------|-------|----------|----------|
| **Free** | Free | Forever | 3 design chances, 2 styles |
| **Pro** | ₹499 | Per month | Unlimited designs, 3 styles |
| **Premium** | ₹899 | Per month | All 8+ styles, furniture placement |
| **Ultra** | ₹2,000 | Per year | Premium features + PDF reports + priority support |

---

## 🖼️ Image Generation

**Service**: Pollinations.ai (Free, no API key required)

**How it works**:
1. User submits form with style, room, budget, furniture
2. Backend creates detailed prompt
3. Sends to Pollinations.ai via image URL endpoint
4. Returns AI-generated image
5. Image displayed in frontend

**Example Prompt**:
```
"Professional interior design of a Living Room, Modern style, High budget, sofa, table, 4k, photorealistic, highly detailed."
```

---

## ⚠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| **MongoDB connection error** | Start MongoDB: `mongod` or use Docker |
| **Port 5000 in use** | Kill process: `netstat -ano \| findstr :5000` then `taskkill /PID <pid> /F` |
| **CORS error** | Ensure Flask-CORS is installed ✅ (already done) |
| **Frontend can't reach backend** | Check backend is running on `http://localhost:5000` |
| **Image not generating** | Check internet - uses Pollinations.ai API |
| **Payment not working** | Set Razorpay keys in environment variables |

---

## 📚 File Structure Summary

```
interiordesign/
│
├── 📁 frontend/                    # User interface
│   ├── index.html                 # Main app
│   ├── login.html, signup.html
│   ├── pricing.html
│   ├── style.css
│   ├── preferences.js
│   └── images/                    # Sample style images
│
├── 📁 backend/                     # REST API
│   ├── app.py                     # Flask server
│   ├── requirements.txt           # Dependencies
│   └── uploads/                   # Generated images
│
├── 📁 venv/                        # Virtual environment ✅
│
├── 📄 COMPLETE_SETUP_GUIDE.md     # Detailed setup
├── 📄 QUICK_START.md              # Quick reference
├── 📄 QUICK_REFERENCE.md          # API reference
├── 📄 RUN_BACKEND.bat             # Quick start batch file
└── 📄 README.md                   # Project overview
```

---

## ✅ Setup Completion Checklist

- ✅ Old venv removed
- ✅ New venv created
- ✅ Dependencies installed (Flask, PyMongo, etc.)
- ✅ Backend ready to run
- ✅ Frontend ready to open
- ⏳ MongoDB needs to be installed & running
- ⏳ (Optional) Razorpay keys for payment testing

---

## 🚀 Next Steps

1. **Start MongoDB**
   ```powershell
   mongod
   ```

2. **Start Backend** (new terminal)
   ```powershell
   cd interiordesign
   .\venv\Scripts\Activate.ps1
   cd backend
   python app.py
   ```

3. **Open Frontend** (new terminal)
   ```powershell
   cd interiordesign\frontend
   python -m http.server 8000
   # Visit: http://localhost:8000/index.html
   ```

4. **Test the App**
   - Sign up with test email
   - Generate a design
   - Try upgrading plan

---

## 🎨 Design Styles Available

1. **Modern** - Minimalist, clean lines, neutral colors
2. **Minimal** - Ultra-minimal, maximum space, essentials only
3. **Luxury** - Premium materials, ornate, sophisticated
4. **Contemporary** - Current trends, mixed styles
5. **Scandinavian** - Bright, natural materials, functional
6. **Traditional** - Classic, timeless, ornate details
7. **Bohemian** - Eclectic, colorful, artistic
8. **Industrial** - Raw materials, exposed structures

---

**Enjoy your Virtual Interior Designer! 🎨✨**
