from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import jwt
import os

from db import Base, engine, SessionLocal
from models import User

app = Flask(__name__)
CORS(app)

SECRET_KEY = os.getenv("SECRET_KEY", "supersecret")

def init_database():
    with engine.begin():
        Base.metadata.create_all(bind=engine)
    
    with SessionLocal() as db:
        admin = db.query(User).filter_by(username="admin").first()
        if not admin:
            admin = User(
                username="admin",
                password_hash=generate_password_hash("admin123"),
                role="admin"
            )
            db.add(admin)
            db.commit()
        
        doctor = db.query(User).filter_by(username="dr.andre").first()
        if not doctor:
            doctor = User(
                username="dr.andre",
                password_hash=generate_password_hash("12345"),
                role="dokter"
            )
            db.add(doctor)
            db.commit()

init_database()

def create_token(user):
    payload = {
        "sub": user.id,
        "username": user.username,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(hours=12),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

@app.post("/register")
def register():
    data = request.get_json() or {}

    required = ["username", "password", "role"]
    if any(k not in data or not data[k] for k in required):
        return jsonify({"error": "Missing fields: username, password, role"}), 400

    valid_roles = ["admin", "dokter"]
    if data["role"] not in valid_roles:
        return jsonify({"error": "Invalid role"}), 400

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

@app.post("/login")
def login():
    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    with SessionLocal() as db:
        user = db.query(User).filter_by(username=username).first()

        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({"error": "Invalid username or password"}), 401

        token = create_token(user)

        return jsonify({
            "token": token,
            "role": user.role,
            "username": user.username
        }), 200

@app.get("/users")
def get_users():
    with SessionLocal() as db:
        users = db.query(User).all()
        return jsonify([
            {
                "id": u.id,
                "username": u.username,
                "role": u.role
            } for u in users
        ]), 200

@app.delete("/users/<int:user_id>")
def delete_user(user_id):
    with SessionLocal() as db:
        user = db.query(User).filter_by(id=user_id).first()
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        if user.username == "admin":
            return jsonify({"error": "Cannot delete default admin"}), 400
        
        db.delete(user)
        db.commit()
        return jsonify({"message": "User deleted successfully"}), 200

@app.put("/users/<int:user_id>/password")
def update_password(user_id):
    data = request.get_json() or {}
    
    password = data.get("password")
    if not password:
        return jsonify({"error": "Password required"}), 400
    
    if len(password) < 5:
        return jsonify({"error": "Password must be at least 5 characters"}), 400
    
    with SessionLocal() as db:
        user = db.query(User).filter_by(id=user_id).first()
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        user.password_hash = generate_password_hash(password)
        db.commit()
        
        return jsonify({"message": "Password updated successfully"}), 200

@app.get("/health")
def health():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)