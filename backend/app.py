from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path
from dotenv import load_dotenv
from collections import OrderedDict
import json
import os
import re
import sys
import time
import uuid
import jwt
import random
from datetime import datetime, timedelta, timezone
from functools import wraps
from urllib.parse import quote

import requests

_backend_dir = Path(__file__).resolve().parent
load_dotenv(_backend_dir / ".env")

MONGODB_URI = os.environ.get("MONGODB_URI", "").strip()
if not MONGODB_URI:
    print("❌ MONGODB_URI is not set. Copy backend/.env.example to backend/.env and set your connection string.")
    sys.exit(1)

MONGODB_DATABASE_NAME = (os.environ.get("MONGODB_DATABASE_NAME") or "interior_designer_db").strip() or "interior_designer_db"
JWT_SECRET = os.environ.get("JWT_SECRET", "").strip()
if not JWT_SECRET:
    print("❌ JWT_SECRET is not set. Set it in backend/.env (see .env.example).")
    sys.exit(1)

ADMIN_EMAIL = (os.environ.get("ADMIN_EMAIL") or "admin@virtualdecoder.com").strip()
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "").strip()
if not ADMIN_PASSWORD:
    print("❌ ADMIN_PASSWORD is not set. Set it in backend/.env (see .env.example).")
    sys.exit(1)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = (os.environ.get("GEMINI_MODEL") or "gemini-2.0-flash").strip()
GEMINI_CACHE_TTL_SEC = int(os.environ.get("GEMINI_CACHE_TTL_SEC", "600"))
GEMINI_CACHE_MAX_ENTRIES = int(os.environ.get("GEMINI_CACHE_MAX_ENTRIES", "50"))

# In-memory LRU cache: key -> {"expires": datetime, "img": str|None, "tips": str|None}
_gemini_cache = OrderedDict()

# ==================== INITIALIZATION ====================

app = Flask(__name__)
CORS(app)

# 1. Folder setup for images
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 2. MongoDB Connection Configuration
MONGODB_CONFIG = {
    "connection_string": MONGODB_URI,
    "database_name": MONGODB_DATABASE_NAME,
    "collections": {
        "users": "users",
        "designs": "designs",
        "admin": "admin",
        "orders": "orders",
    }
}

# 3. MongoDB Connection & Collections
try:
    client = MongoClient(MONGODB_CONFIG["connection_string"], serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    print("✅ MongoDB Connected Successfully!")
    if GEMINI_API_KEY:
        print(f"✨ Gemini enabled (model: {GEMINI_MODEL}) — AI tips & image prompts active.")
    else:
        print("ℹ️  Set GEMINI_API_KEY in .env for Gemini-powered tips and richer image prompts.")
except Exception as e:
    print(f"❌ MongoDB Connection Failed: {e}")
    raise

db = client[MONGODB_CONFIG["database_name"]]
users_collection = db[MONGODB_CONFIG["collections"]["users"]]
designs_collection = db[MONGODB_CONFIG["collections"]["designs"]]
admin_collection = db[MONGODB_CONFIG["collections"]["admin"]]
orders_collection = db[MONGODB_CONFIG["collections"]["orders"]]

# ==================== DATABASE INITIALIZATION ====================

def init_database():
    """Initialize MongoDB database with indexes and collections"""
    print("📦 Initializing Database...")
    
    # Create indexes for better performance
    try:
        users_collection.create_index("email", unique=True)
        print("  ✅ Created unique index on users.email")
    except Exception as e:
        print(f"  ⚠️  Index creation note: {e}")
    
    try:
        designs_collection.create_index([("email", 1), ("created_at", -1)])
        print("  ✅ Created index on designs.email and created_at")
    except Exception as e:
        print(f"  ⚠️  Index creation note: {e}")
    
    try:
        admin_collection.create_index("email", unique=True)
        print("  ✅ Created unique index on admin.email")
    except Exception as e:
        print(f"  ⚠️  Index creation note: {e}")

    try:
        orders_collection.create_index("order_id", unique=True)
        print("  ✅ Created unique index on orders.order_id")
    except Exception as e:
        print(f"  ⚠️  Index creation note: {e}")
    
    # Initialize admin user
    init_admin()
    
    # Initialize design styles
    init_design_styles()
    
    print("✅ Database Initialization Complete!\n")

def init_admin():
    """Create default admin user if it doesn't exist"""
    admin_exists = admin_collection.find_one({"email": ADMIN_EMAIL})
    
    if admin_exists:
        print("  ℹ️  Admin user already exists")
    else:
        admin_data = {
            "email": ADMIN_EMAIL,
            "password": generate_password_hash(ADMIN_PASSWORD),
            "is_admin": True,
            "created_at": datetime.now(timezone.utc),
            "permissions": ["manage_users", "manage_designs", "view_analytics"]
        }
        admin_collection.insert_one(admin_data)
        print(f"  ✅ Created admin user: {ADMIN_EMAIL}")

def init_design_styles():
    """Create design styles collection for reference"""
    # Check if styles already exist in a separate collection
    styles_collection = db["design_styles"]
    
    if styles_collection.count_documents({}) > 0:
        print("  ℹ️  Design styles already initialized")
        return
    
    styles = [
        {
            "name": "Modern",
            "description": "Clean lines, minimalist, contemporary",
            "color_palette": ["#FFFFFF", "#000000", "#E0E0E0"],
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Minimal",
            "description": "Ultra-minimal, essential only, maximum space",
            "color_palette": ["#F5F5F5", "#333333", "#CCCCCC"],
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Luxury",
            "description": "Premium materials, ornate, sophisticated",
            "color_palette": ["#FFD700", "#8B4513", "#E6C200"],
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Contemporary",
            "description": "Current trends, mixed styles, eclectic",
            "color_palette": ["#FF6B6B", "#4ECDC4", "#95E1D3"],
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Scandinavian",
            "description": "Natural materials, bright, functional",
            "color_palette": ["#FFFFFF", "#8B8B7A", "#F0E6D2"],
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Traditional",
            "description": "Classic, timeless, ornate details",
            "color_palette": ["#8B4513", "#D2B48C", "#A0522D"],
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Bohemian",
            "description": "Artistic, colorful, eclectic, free-spirited",
            "color_palette": ["#FF6B9D", "#C44569", "#FFA502"],
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Industrial",
            "description": "Raw materials, exposed structures, warehouse aesthetic",
            "color_palette": ["#333333", "#808080", "#A9A9A9"],
            "created_at": datetime.now(timezone.utc)
        }
    ]
    
    styles_collection.insert_many(styles)
    print(f"  ✅ Created {len(styles)} design styles")

def init_room_types():
    """Create room types collection for reference"""
    rooms_collection = db["room_types"]
    
    if rooms_collection.count_documents({}) > 0:
        print("  ℹ️  Room types already initialized")
        return
    
    rooms = [
        {"name": "Living Room", "description": "Main living space"},
        {"name": "Bedroom", "description": "Master or guest bedroom"},
        {"name": "Kitchen", "description": "Kitchen and dining area"},
        {"name": "Office", "description": "Home office or study"},
        {"name": "Bathroom", "description": "Bathroom or ensuite"},
        {"name": "Dining Room", "description": "Formal dining space"}
    ]
    
    rooms_collection.insert_many(rooms)
    print(f"  ✅ Created {len(rooms)} room types")

def init_budget_levels():
    """Create budget levels collection for reference"""
    budget_collection = db["budget_levels"]
    
    if budget_collection.count_documents({}) > 0:
        print("  ℹ️  Budget levels already initialized")
        return
    
    budgets = [
        {"level": "Low", "range": "Below ₹50,000", "description": "Budget-friendly options"},
        {"level": "Medium", "range": "₹50,000 - ₹1,50,000", "description": "Mid-range options"},
        {"level": "High", "range": "Above ₹1,50,000", "description": "Premium options"}
    ]
    
    budget_collection.insert_many(budgets)
    print(f"  ✅ Created {len(budgets)} budget levels")

# Initialize database on app startup
init_database()
init_room_types()
init_budget_levels()

# JWT Decorator
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({"error": "Missing token"}), 401
        try:
            token = token.split(" ")[1]
            data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            if data.get("role") != "admin":
                return jsonify({"error": "Forbidden"}), 403
            request.admin_email = data.get('email')
        except Exception:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated

# ==================== CONFIGURATION ====================

# Pricing & Plans Configuration
PLAN_PRICING = {
    "Free": {"amount": 0, "currency": "INR", "duration": "forever", "designs": 3, "styles": 2},
    "Pro": {"amount": 49900, "currency": "INR", "duration": "month", "designs": float('inf'), "styles": 3},
    "Premium": {"amount": 89900, "currency": "INR", "duration": "month", "designs": float('inf'), "styles": 8},
    "Ultra": {"amount": 200000, "currency": "INR", "duration": "year", "designs": float('inf'), "styles": 10}
}

# ==================== UTILITY FUNCTIONS ====================

def _gemini_cache_key(style, room_type, budget, furniture):
    f = tuple(sorted(str(x).strip() for x in furniture)) if furniture else ()
    return (str(style).strip(), str(room_type).strip(), str(budget).strip(), f)


def _gemini_cache_get(key):
    now = datetime.now(timezone.utc)
    if key not in _gemini_cache:
        return None
    entry = _gemini_cache[key]
    if entry["expires"] <= now:
        del _gemini_cache[key]
        return None
    _gemini_cache.move_to_end(key)
    return entry["img"], entry["tips"]


def _gemini_cache_set(key, img, tips):
    now = datetime.now(timezone.utc)
    expires = now + timedelta(seconds=GEMINI_CACHE_TTL_SEC)
    while len(_gemini_cache) >= GEMINI_CACHE_MAX_ENTRIES:
        _gemini_cache.popitem(last=False)
    _gemini_cache[key] = {"expires": expires, "img": img, "tips": tips}
    _gemini_cache.move_to_end(key)


def _gemini_generate_text(user_prompt, max_output_tokens=768):
    """Call Google Gemini REST API once per logical attempt; retries on 429/503 only."""
    if not GEMINI_API_KEY:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": 0.75,
            "maxOutputTokens": max_output_tokens,
        },
    }
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            r = requests.post(
                url,
                params={"key": GEMINI_API_KEY},
                json=payload,
                timeout=60,
            )
            if r.status_code in (429, 503) and attempt < max_attempts - 1:
                ra = r.headers.get("Retry-After")
                if ra:
                    try:
                        wait_s = min(float(ra), 60.0)
                    except ValueError:
                        wait_s = 1.0 + attempt
                else:
                    wait_s = 1.0 + attempt
                print(f"⚠️ Gemini rate limited ({r.status_code}), retry in {wait_s:.1f}s")
                time.sleep(wait_s)
                continue
            r.raise_for_status()
            data = r.json()
            candidates = data.get("candidates") or []
            if not candidates:
                print("⚠️ Gemini: empty candidates", data.get("promptFeedback") or "")
                return None
            parts = (candidates[0].get("content") or {}).get("parts") or []
            texts = [p.get("text", "") for p in parts if isinstance(p, dict)]
            out = "".join(texts).strip()
            return out or None
        except requests.HTTPError as e:
            resp = e.response
            code = resp.status_code if resp is not None else None
            print(f"⚠️ Gemini HTTP error: {code}")
            if code in (429, 503) and attempt < max_attempts - 1:
                time.sleep(1.0 + attempt)
                continue
            return None
        except requests.RequestException as e:
            print(f"⚠️ Gemini network error: {type(e).__name__}")
            return None
    return None


def _strip_json_fence(text):
    if not text:
        return ""
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```(?:json)?\s*", "", t, flags=re.IGNORECASE)
        t = re.sub(r"\s*```\s*$", "", t)
    return t.strip()


def _parse_gemini_design_json(raw):
    """Returns (image_prompt_or_None, tips_or_None)."""
    if not raw:
        return None, None
    t = _strip_json_fence(raw)
    try:
        obj = json.loads(t)
    except json.JSONDecodeError:
        m = re.search(r"\{[\s\S]*\}", t)
        if not m:
            return None, None
        try:
            obj = json.loads(m.group(0))
        except json.JSONDecodeError:
            return None, None
    if not isinstance(obj, dict):
        return None, None
    img = obj.get("image_prompt") or obj.get("imagePrompt")
    tips = obj.get("tips") or obj.get("design_tips")
    img = _sanitize_image_prompt(img) if img else None
    if tips is not None:
        tips = str(tips).strip() or None
    return img, tips


def _sanitize_image_prompt(raw):
    if not raw:
        return None
    t = " ".join(str(raw).split())
    t = t.strip().strip('"').strip("'")
    if len(t) < 15:
        return None
    return t[:450]


def gemini_design_bundle(style, room_type, budget, furniture):
    """
    Single Gemini call returning (image_prompt, tips, from_cache).
    Cuts free-tier RPM use vs two separate calls. Uses TTL cache for identical inputs.
    """
    key = _gemini_cache_key(style, room_type, budget, furniture)
    cached = _gemini_cache_get(key)
    if cached is not None:
        return cached[0], cached[1], True

    furniture_str = ", ".join(furniture) if furniture else "flexible layout and decor"
    prompt = f"""You must respond with ONLY a single JSON object (no markdown fences, no commentary). Keys exactly: "image_prompt" and "tips" (both strings).

- "image_prompt": One English sentence, max 45 words, for a photorealistic interior AI image. Room: {room_type}. Style: {style}. Budget: {budget}. Include: {furniture_str}. Mention lighting, materials, mood. No people; no text or watermarks in the scene.
- "tips": 3-5 short lines of practical design advice; each line starts with "• ". Under 150 words. Match style, room, and budget.

Example shape: {{"image_prompt":"...","tips":"• ...\\n• ..."}}

JSON only:"""

    raw = _gemini_generate_text(prompt, max_output_tokens=768)
    img, tips = _parse_gemini_design_json(raw)
    if not img and not tips:
        retry_prompt = (
            "Output ONLY minified JSON with keys image_prompt and tips. No other text. "
            "Context: style=%s room=%s budget=%s items=%s"
            % (style, room_type, budget, furniture_str)
        )
        raw2 = _gemini_generate_text(retry_prompt, max_output_tokens=512)
        img, tips = _parse_gemini_design_json(raw2)

    if img or tips:
        _gemini_cache_set(key, img, tips)
    return img, tips, False


def get_ai_suggestion(style, budget):
    """Generate AI-powered design suggestions based on style and budget"""
    recommendations = {
        "Modern": {
            "Low": "Try DIY geometric wall art with minimalist frames.",
            "Medium": "Consider modular furniture and neutral color schemes.",
            "High": "Invest in integrated smart lighting and modern art pieces."
        },
        "Minimal": {
            "Low": "Declutter and use multi-functional furniture.",
            "Medium": "Choose simple, clean-lined pieces in neutral tones.",
            "High": "Invest in a custom minimalist desk and designer storage."
        },
        "Luxury": {
            "Low": "Add velvet cushion covers and ornate mirrors.",
            "Medium": "Incorporate quality fabrics and statement lighting.",
            "High": "Install marble surfaces and luxury brand furniture."
        },
        "Scandinavian": {
            "Low": "Use natural wood and simple textiles.",
            "Medium": "Add hygge elements with warm lighting and plants.",
            "High": "Invest in designer Scandinavian furniture pieces."
        },
        "Bohemian": {
            "Low": "Hang tapestries and add colorful cushions.",
            "Medium": "Mix patterns and add plants throughout.",
            "High": "Invest in vintage and handmade artistic pieces."
        }
    }

    budget_key = budget
    if budget in ("Economy", "Low"):
        budget_key = "Low"
    elif budget in ("Luxury", "High"):
        budget_key = "High"
    elif budget in ("Medium", "Mid", "Standard"):
        budget_key = "Medium"

    return recommendations.get(style, {}).get(
        budget_key,
        "Focus on balancing natural light and color harmony.",
    )

def generate_design_image(style, room_type, budget, furniture, prompt_override=None):
    """Build Pollinations image URL. Optional Gemini-refined prompt_override."""
    try:
        if prompt_override:
            prompt = prompt_override
        else:
            furniture_str = ", ".join(furniture) if furniture else "elegant decor"
            prompt = (
                f"Professional interior design of a {room_type}, {style} style, {budget} budget, "
                f"{furniture_str}, 4k, photorealistic, highly detailed, trending on Pinterest."
            )
        encoded_prompt = quote(prompt)
        
        # Use Pollinations.ai free API
        seed = random.randint(1, 1000000)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&model=flux&seed={seed}"
        
        return image_url
    except Exception as e:
        print(f"❌ Error generating image: {e}")
        return None

def check_user_limit(user, plan):
    """Check if user has reached design generation limit"""
    plan_info = PLAN_PRICING.get(plan, PLAN_PRICING["Free"])
    max_designs = plan_info["designs"]
    current_usage = user.get("usage_count", 0)
    
    if max_designs == float('inf'):
        return {"allowed": True, "remaining": None}
    
    return {"allowed": current_usage < max_designs, "remaining": max_designs - current_usage}

# ==================== JWT AUTHENTICATION ====================

# ==================== API ROUTES ====================

# --- Health Check ---

@app.route('/', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "message": "Virtual Interior Designer Backend Running!",
        "status": "active",
        "version": "1.0.0",
        "gemini_configured": bool(GEMINI_API_KEY),
    }), 200

# --- Authentication Routes ---

@app.route('/api/signup', methods=['POST'])
def signup():
    """User signup endpoint"""
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        # Validate input
        if not email or not password:
            return jsonify({"error": "Email and password required"}), 400
        
        # Check if user exists
        if users_collection.find_one({"email": email}):
            return jsonify({"error": "User already registered"}), 400
        
        # Create new user
        new_user = {
            "email": email,
            "password": generate_password_hash(password),
            "plan": "Free",
            "usage_count": 0,
            "created_at": datetime.now(timezone.utc),
            "subscription": {
                "plan": "Free",
                "upgraded_at": None,
                "expires_at": None
            }
        }
        
        users_collection.insert_one(new_user)
        return jsonify({
            "message": "User registered successfully",
            "email": email,
            "plan": "Free"
        }), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        # Validate input
        if not email or not password:
            return jsonify({"error": "Email and password required"}), 400
        
        user = users_collection.find_one({"email": email})
        if not user:
            return jsonify({"error": "Invalid credentials"}), 401

        stored = user.get("password") or ""
        password_ok = False
        if stored.startswith("pbkdf2:") or stored.startswith("scrypt:"):
            password_ok = check_password_hash(stored, password)
        else:
            password_ok = stored == password
            if password_ok:
                users_collection.update_one(
                    {"email": email},
                    {"$set": {"password": generate_password_hash(password)}},
                )

        if not password_ok:
            return jsonify({"error": "Invalid credentials"}), 401

        # Generate JWT token
        token = jwt.encode({
            "email": email,
            "exp": datetime.now(timezone.utc) + timedelta(days=30)
        }, JWT_SECRET, algorithm="HS256")
        
        return jsonify({
            "status": "success",
            "message": "Login successful",
            "email": email,
            "token": token,
            "plan": user.get("plan", "Free"),
            "usage_count": user.get("usage_count", 0)
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Design Generation Routes ---

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """Generate AI interior design recommendation"""
    try:
        data = request.json
        email = data.get('email')
        style = data.get('style')
        room_type = data.get('roomType')
        budget = data.get('budget')
        furniture = data.get('furniture', [])
        
        # Validate input
        if not all([email, style, room_type, budget]):
            return jsonify({"error": "Missing required fields"}), 400
        
        # Find user
        user = users_collection.find_one({"email": email})
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        # Check usage limit
        plan = user.get("plan", "Free")
        limit_check = check_user_limit(user, plan)
        
        if not limit_check["allowed"]:
            return jsonify({
                "status": "LimitReached",
                "message": f"You've reached your {plan} plan limit. Please upgrade.",
                "plan": plan,
                "used": user.get("usage_count", 0)
            }), 403
        
        gemini_prompt, gemini_tips, _gemini_from_cache = gemini_design_bundle(
            style, room_type, budget, furniture
        )
        designed_image = generate_design_image(
            style, room_type, budget, furniture, prompt_override=gemini_prompt
        )
        if not designed_image:
            return jsonify({"error": "Failed to generate image"}), 500

        if gemini_tips:
            suggestion = gemini_tips
            tips_from_gemini = True
        else:
            suggestion = get_ai_suggestion(style, budget)
            tips_from_gemini = False

        gemini_enhanced = bool(gemini_prompt) or tips_from_gemini
        
        # Update user usage count
        users_collection.update_one(
            {"email": email},
            {"$inc": {"usage_count": 1}}
        )
        
        # Save design to database
        design_record = {
            "email": email,
            "style": style,
            "room_type": room_type,
            "budget": budget,
            "furniture": furniture,
            "designed_image": designed_image,
            "ai_suggestion": suggestion,
            "created_at": datetime.now(timezone.utc)
        }
        
        result = designs_collection.insert_one(design_record)
        
        return jsonify({
            "status": "Success",
            "message": "Design generated successfully",
            "design_id": str(result.inserted_id),
            "ai_suggestion": suggestion,
            "designed_image": designed_image,
            "gemini_enhanced": gemini_enhanced,
            "current_usage": user.get("usage_count", 0) + 1,
            "plan": plan,
            "remaining": limit_check["remaining"]
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/get-designs/<email>', methods=['GET'])
def get_designs(email):
    """Get all designs for a user"""
    try:
        designs = list(designs_collection.find({"email": email}))
        
        # Convert ObjectId to string for JSON serialization
        for design in designs:
            design['_id'] = str(design['_id'])
        
        return jsonify({
            "status": "success",
            "email": email,
            "total_designs": len(designs),
            "designs": designs
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Payment & Subscription Routes ---

@app.route('/api/get-plans', methods=['GET'])
def get_plans():
    """Get all available subscription plans"""
    try:
        return jsonify({
            "status": "success",
            "plans": PLAN_PRICING
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/create-order', methods=['POST'])
def create_order():
    """Create payment order"""
    try:
        data = request.json
        email = data.get('email')
        plan = data.get('plan')
        
        # Validate
        if not email or not plan or plan not in PLAN_PRICING:
            return jsonify({"error": "Invalid email or plan"}), 400
        
        order_data = {
            "email": email,
            "plan": plan,
            "amount": PLAN_PRICING[plan]["amount"],
            "currency": PLAN_PRICING[plan]["currency"],
            "order_id": str(uuid.uuid4()),
            "status": "pending",
            "payment_kind": "dummy_mock",
            "created_at": datetime.now(timezone.utc),
        }
        orders_collection.insert_one(order_data)

        return jsonify({
            "status": "success",
            "order_id": order_data["order_id"],
            "amount": order_data["amount"],
            "currency": order_data["currency"],
            "plan": plan
        }), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/verify-payment', methods=['POST'])
def verify_payment():
    """Dummy payment: mark order completed in MongoDB and upgrade user plan."""
    try:
        data = request.json or {}
        email = data.get('email')
        plan = data.get('plan')
        order_id = data.get('order_id')

        if not email or not plan:
            return jsonify({"error": "Missing required fields"}), 400

        if plan not in PLAN_PRICING:
            return jsonify({"error": "Invalid plan"}), 400

        if not order_id:
            return jsonify({"error": "order_id required"}), 400

        order_doc = orders_collection.find_one({"order_id": order_id, "email": email})
        if not order_doc:
            return jsonify({"error": "Order not found"}), 404

        if order_doc.get("plan") != plan:
            return jsonify({"error": "Plan does not match order"}), 400

        now = datetime.now(timezone.utc)
        if order_doc.get("status") == "completed":
            mock_payment_id = order_doc.get("mock_payment_id") or str(uuid.uuid4())
        else:
            mock_payment_id = str(uuid.uuid4())
            orders_collection.update_one(
                {"order_id": order_id},
                {
                    "$set": {
                        "status": "completed",
                        "payment_kind": "dummy_mock",
                        "mock_payment_id": mock_payment_id,
                        "completed_at": now,
                    }
                },
            )

        update_result = users_collection.update_one(
            {"email": email},
            {
                "$set": {
                    "plan": plan,
                    "subscription.plan": plan,
                    "subscription.upgraded_at": now,
                }
            },
        )

        if update_result.matched_count == 0:
            return jsonify({"error": "User not found"}), 404

        return jsonify({
            "status": "success",
            "message": f"Plan upgraded to {plan}",
            "email": email,
            "plan": plan,
            "order_id": order_id,
            "mock_payment_id": mock_payment_id,
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Analytics & Admin Routes ---

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """Admin login; returns JWT with role=admin for dashboard APIs."""
    try:
        data = request.json or {}
        email = (data.get("email") or "").strip()
        password = data.get("password") or ""
        if not email or not password:
            return jsonify({"status": "error", "message": "Email and password required"}), 400

        admin_doc = admin_collection.find_one({"email": email})
        if not admin_doc:
            return jsonify({"status": "error", "message": "Invalid credentials"}), 401

        stored = admin_doc.get("password") or ""
        password_ok = False
        if stored.startswith("pbkdf2:") or stored.startswith("scrypt:"):
            password_ok = check_password_hash(stored, password)
        else:
            password_ok = stored == password
            if password_ok:
                admin_collection.update_one(
                    {"email": email},
                    {"$set": {"password": generate_password_hash(password)}},
                )

        if not password_ok:
            return jsonify({"status": "error", "message": "Invalid credentials"}), 401

        token = jwt.encode({
            "email": email,
            "role": "admin",
            "exp": datetime.now(timezone.utc) + timedelta(days=1),
        }, JWT_SECRET, algorithm="HS256")
        return jsonify({"status": "success", "token": token}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/admin/users', methods=['GET'])
@admin_required
def admin_list_users():
    """List all users with their designs for the admin dashboard."""
    try:
        users = list(users_collection.find({}))
        out = []
        for u in users:
            email = u.get("email")
            designs = list(designs_collection.find({"email": email}))
            design_payload = []
            for d in designs:
                design_payload.append({
                    "style": d.get("style"),
                    "budget": d.get("budget"),
                    "designed_image": d.get("designed_image"),
                    "filename": d.get("filename"),
                    "room_type": d.get("room_type"),
                })
            out.append({
                "email": email,
                "name": u.get("name") or (email.split("@")[0] if email else ""),
                "plan": u.get("plan", "Free"),
                "usage_count": u.get("usage_count", 0),
                "designs": design_payload,
            })
        return jsonify(out), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/stats', methods=['GET'])
@admin_required
def get_admin_stats():
    """Get admin statistics"""
    try:
        total_users = users_collection.count_documents({})
        total_designs = designs_collection.count_documents({})
        
        plan_distribution = users_collection.aggregate([
            {"$group": {"_id": "$plan", "count": {"$sum": 1}}}
        ])
        
        return jsonify({
            "status": "success",
            "total_users": total_users,
            "total_designs": total_designs,
            "plan_distribution": list(plan_distribution)
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)