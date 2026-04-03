# 🚀 QUICK START - Copy & Paste Commands

## Setup Status
✅ Virtual environment created  
✅ Dependencies installed  
⏳ MongoDB needs to be running  
⏳ Backend ready to start  

---

## Copy-Paste These Commands

### **Terminal 1: Start MongoDB**
```powershell
mongod
```
*(Keep this running)*

---

### **Terminal 2: Start Backend**
```powershell
cd "c:\Users\aniket.pradhan\Downloads\interiordesign"
.\venv\Scripts\Activate.ps1
cd backend
python app.py
```

✅ Wait for: `Running on http://127.0.0.1:5000`

---

### **Terminal 3: Start Frontend**
```powershell
cd "c:\Users\aniket.pradhan\Downloads\interiordesign\frontend"
python -m http.server 8000
```

✅ Then open: **http://localhost:8000/index.html**

---

## 🧪 Quick Test

1. Open **http://localhost:8000/index.html**
2. Click **"Sign Up"**
3. Enter any email & password (e.g., test@example.com / test123)
4. Click **"Register"**
5. Fill form:
   - Style: Modern
   - Room: Living Room  
   - Budget: High
6. Click **"Generate Design"**
7. Wait 3-5 seconds for AI image
8. ✅ Image appears!

---

## 📋 Components Explained

### **Frontend** (`frontend/` folder)
- `index.html` → Main design generator
- `signup.html` → Registration
- `login.html` → Login
- `pricing.html` → Plans & payments

### **Backend** (`backend/` folder)
- `app.py` → Flask REST API server
- Handles: signup, login, design generation, payments

### **Database**
- **MongoDB** → Stores users, designs, payments
- Must be running on port 27017

---

## 📊 User Plans

| Plan | Price | Features |
|------|-------|----------|
| **Free** | Free | 3 designs, 2 styles |
| **Pro** | ₹499/month | Unlimited, 3 styles |
| **Premium** | ₹899/month | All styles, furniture placement |
| **Ultra** | ₹2,000/year | Premium + reports |

---

## 🎨 Design Styles

Modern • Minimal • Luxury • Contemporary • Scandinavian • Traditional • Bohemian • Industrial

---

## 🔗 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/signup` | POST | Register user |
| `/api/login` | POST | Login user |
| `/api/recommend` | POST | Generate design |
| `/api/create-order` | POST | Create payment |
| `/api/verify-payment` | POST | Verify payment |

---

## ⚠️ Common Issues & Fixes

**"Cannot connect to MongoDB"**
```powershell
# Start MongoDB
mongod
```

**"Port 5000 already in use"**
```powershell
# Kill the process
Get-Process -Name python | Stop-Process -Force
# Then restart backend
```

**"Frontend showing blank page"**
- Make sure you're on `http://localhost:8000/index.html`
- NOT on `http://localhost:5000`

**"Image not generating"**
- Check internet connection (uses Pollinations.ai)
- Check browser console for errors (F12)

---

## 💾 Project Structure

```
interiordesign/
├── frontend/              # Web UI
│   ├── index.html        # Main page ⭐
│   ├── signup.html
│   ├── pricing.html
│   └── style.css
├── backend/              # REST API
│   ├── app.py            # Server ⭐
│   └── requirements.txt
├── venv/                 # ✅ Setup done
└── MongoDB              # ⏳ Need to install
```

---

## 🌐 URLs to Open

| URL | Purpose |
|-----|---------|
| `http://localhost:8000/index.html` | Home - Design Generator |
| `http://localhost:8000/signup.html` | Sign Up |
| `http://localhost:5000/` | Backend health check |

---

## 📝 Test Credentials

Email: `test@example.com`  
Password: `test123`

*(Create any email/password on signup - they'll be stored in MongoDB)*

---

## 💳 Test Razorpay Card (Optional)

Card: `4111 1111 1111 1111`  
Expiry: `12/25` (or any future date)  
CVV: `123` (any 3 digits)  
Name: `Test User` (anything)

---

## ✨ Full Setup Time

- ✅ Already done: 10-15 minutes
- MongoDB install: 5 minutes
- First run: 2-3 minutes
- **Total new time needed**: 10 minutes

---

## 📞 File References

For more detailed info, see:
- `COMPLETE_SETUP_GUIDE.md` - Full setup guide
- `REPOSITORY_GUIDE.md` - Component breakdown
- `QUICK_REFERENCE.md` - API reference
- `QUICK_START.md` - Payment setup

---

**Ready to run? Start with Terminal 1 above! 🚀**
