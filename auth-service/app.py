from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import jwt
import os

from db import Base, engine, SessionLocal
from models import User

# =====================
# APP SETUP
# =====================
app = Flask(__name__)
CORS(app)

SECRET_KEY = os.getenv("SECRET_KEY", "supersecret")

# =====================
# INIT DB
# =====================
with engine.begin():
    Base.metadata.create_all(bind=engine)

# =====================
# JWT HELPER
# =====================
def create_token(user):
    payload = {
        "sub": user.id,
        "username": user.username,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(hours=12),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

# =====================
# REGISTER
# =====================
@app.post("/register")
def register():
    data = request.get_json() or {}

    required = ["username", "password", "role"]
    if any(k not in data or not data[k] for k in required):
        return jsonify({"error": "Missing fields"}), 400

    with SessionLocal() as db:
        if db.query(User).filter_by(username=data["username"]).first():
            return jsonify({"error": "Username already exists"}), 400

        user = User(
            username=data["username"],
            role=data["role"],
            password_hash=generate_password_hash(data["password"]),
        )
        db.add(user)
        db.commit()

        return jsonify({
            "id": user.id,
            "username": user.username,
            "role": user.role
        }), 201

# =====================
# LOGIN (INI YANG DIPAKAI GRAPHQL)
# =====================
@app.post("/login")
def login():
    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Invalid payload"}), 400

    with SessionLocal() as db:
        user = db.query(User).filter_by(username=username).first()

        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({"error": "Invalid credentials"}), 401

        token = create_token(user)

        return jsonify({
            "token": token,
            "role": user.role
        }), 200

# =====================
# HEALTHCHECK
# =====================
@app.get("/health")
def health():
    return {"status": "ok"}, 200

# =====================
# RUN
# =====================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
