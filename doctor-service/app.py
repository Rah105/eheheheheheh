from flask import Flask, request, jsonify
from flask_cors import CORS
from db import Base, engine, SessionLocal
from models import Doctor

app = Flask(__name__)
CORS(app)

with engine.begin():
    Base.metadata.create_all(bind=engine)

@app.post("/doctors")
def create_doctor():
    data = request.get_json() or {}
    required = ["name", "specialty"]
    if any(k not in data or not data[k] for k in required):
        return jsonify({"error": "Missing fields"}), 400
    with SessionLocal() as db:
        d = Doctor(name=data["name"], specialty=data["specialty"], phone=data.get("phone"))
        db.add(d); db.commit()
        return jsonify({"id": d.id}), 200

@app.get("/doctors")
def list_doctors():
    with SessionLocal() as db:
        items = db.query(Doctor).all()
        return jsonify([{"id": i.id, "name": i.name, "specialty": i.specialty, "phone": i.phone} for i in items]), 200

@app.get("/doctors/<int:did>")
def get_doctor(did):
    with SessionLocal() as db:
        d = db.get(Doctor, did)
        if not d: return jsonify({"error": "not found"}), 404
        return jsonify({"id": d.id, "name": d.name, "specialty": d.specialty, "phone": d.phone}), 200

@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8002)
