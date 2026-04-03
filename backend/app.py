from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import os
import base64
import uuid
import jwt
import random
from datetime import datetime, timedelta, timezone
from functools import wraps
from urllib.parse import quote

app = Flask(__name__)
CORS(app)

# 1. Folder setup for images
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 2. MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["interior_designer_db"]
users_collection = db["users"]
designs_collection = db["designs"]
admin_collection = db["admin"]

# 3. Admin & JWT Setup
ADMIN_EMAIL = "admin@virtualdecoder.com"
ADMIN_PASSWORD = "Admin@123"
JWT_SECRET = "your-secret-key-change-in-production"

def init_admin():
    if not admin_collection.find_one({"email": ADMIN_EMAIL}):
        admin_collection.insert_one({
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,
            "is_admin": True,
            "created_at": datetime.now(timezone.utc)
        })

init_admin()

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
            request.admin_email = data.get('email')
        except Exception:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated

# 4. Pricing & Plans
PLAN_PRICING = {
    "Pro": {"amount": 49900, "currency": "INR", "duration": "month"},
    "Premium": {"amount": 89900, "currency": "INR", "duration": "month"},
    "Ultra": {"amount": 200000, "currency": "INR", "duration": "year"}
}

# 5. AI Suggestion Logic
def get_ai_suggestion(style, budget):
    recommendations = {
        "Modern": {"Low": "Try DIY geometric wall art.", "High": "Consider integrated smart lighting."},
        "Minimal": {"Low": "Declutter and use multi-functional furniture.", "High": "Invest in a custom oak desk."},
        "Luxury": {"Low": "Add velvet cushion covers.", "High": "Install a marble-top table."},
    }
    return recommendations.get(style, {}).get(budget, "Focus on balancing natural light.")

# FIXED: Image Generation Function
def generate_design_image(style, room_type, budget, furniture):
    try:
        furniture_str = ', '.join(furniture) if furniture else "elegant decor"
        prompt = f"Professional interior design of a {room_type}, {style} style, {budget} budget, {furniture_str}, 4k, photorealistic, highly detailed."
        encoded_prompt = quote(prompt)
        # Using model=flux for maximum stability
        seed = random.randint(1, 1000000)
        return f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&model=flux&seed={seed}"
    except Exception as e:
        print(f"Error: {e}")
        return None

# --- ROUTES ---

@app.route('/')
def home():
    return jsonify({"message": "Backend Running!"})

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json
    email, password = data.get('email'), data.get('password')
    if users_collection.find_one({"email": email}):
        return jsonify({"message": "Already registered!"}), 400
    users_collection.insert_one({"email": email, "password": password, "plan": "Free", "usage_count": 0})
    return jsonify({"message": "Success"}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email, password = data.get('email'), data.get('password')
    user = users_collection.find_one({"email": email, "password": password})
    if user:
        return jsonify({"status": "success", "plan": user.get("plan", "Free"), "usage_count": user.get("usage_count", 0)}), 200
    return jsonify({"status": "fail"}), 401

@app.route('/api/recommend', methods=['POST'])
def recommend():
    data = request.json
    email = data.get('email')
    style, room, budget = data.get('style'), data.get('roomType'), data.get('budget')
    furniture = data.get('furniture', [])

    user = users_collection.find_one({"email": email})
    if not user: return jsonify({"error": "No user"}), 404

    if user.get("plan") == "Free" and user.get("usage_count", 0) >= 3:
        return jsonify({"status": "LimitReached"}), 403

    # Generate Image & Update Count
    designed_image = generate_design_image(style, room, budget, furniture)
    suggestion = get_ai_suggestion(style, budget)
    
    users_collection.update_one({"email": email}, {"$inc": {"usage_count": 1}})
    
    designs_collection.insert_one({
        "email": email, "style": style, "designed_image": designed_image,
        "created_at": datetime.now(timezone.utc)
    })

    return jsonify({
        "status": "Success",
        "ai_suggestion": suggestion,
        "designed_image": designed_image,
        "current_usage": user.get("usage_count", 0) + 1
    })

# Admin & Payment Mock Routes
@app.route('/api/create-order', methods=['POST'])
def create_order():
    return jsonify({"order_id": str(uuid.uuid4()), "status": "success"})

@app.route('/api/verify-payment', methods=['POST'])
def verify_payment():
    data = request.json
    users_collection.update_one({"email": data.get('email')}, {"$set": {"plan": data.get('plan')}})
    return jsonify({"status": "success"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)