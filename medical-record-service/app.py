from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from functools import wraps
import jwt
import os

from db import Base, engine, SessionLocal
from models import Patient, MedicalRecord, Diagnosis, Treatment, Prescription

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

SECRET_KEY = os.getenv("SECRET_KEY", "supersecret")

with engine.begin():
    Base.metadata.create_all(bind=engine)

def verify_token(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Unauthorized"}), 401
        
        token = auth_header.split(" ")[1]
        payload = verify_token(token)
        if not payload:
            return jsonify({"error": "Invalid or expired token"}), 401
        
        request.current_user = payload
        return f(*args, **kwargs)
    return decorated

def require_role(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, 'current_user'):
                return jsonify({"error": "Unauthorized"}), 401
            
            if request.current_user.get('role') not in roles:
                return jsonify({"error": "Forbidden"}), 403
            
            return f(*args, **kwargs)
        return decorated
    return decorator

@app.route("/patients", methods=["GET"])
@require_auth
def get_all_patients():
    with SessionLocal() as db:
        patients = db.query(Patient).all()
        result = []
        for p in patients:
            age = None
            if p.date_of_birth:
                today = datetime.now().date()
                age = today.year - p.date_of_birth.year
                if today.month < p.date_of_birth.month or (today.month == p.date_of_birth.month and today.day < p.date_of_birth.day):
                    age -= 1
            
            result.append({
                "id": p.id,
                "name": p.name,
                "date_of_birth": p.date_of_birth.isoformat() if p.date_of_birth else None,
                "age": age,
                "gender": p.gender,
                "phone": p.phone,
                "address": p.address,
                "created_at": p.created_at.isoformat()
            })
        return jsonify(result), 200

@app.route("/patients", methods=["POST"])
@require_auth
@require_role("admin", "dokter")
def create_patient():
    data = request.get_json() or {}
    
    if not data.get("name"):
        return jsonify({"error": "Patient name is required"}), 400
    
    with SessionLocal() as db:
        try:
            dob = None
            if data.get("date_of_birth"):
                dob = datetime.fromisoformat(data["date_of_birth"]).date()
            
            patient = Patient(
                name=data["name"],
                date_of_birth=dob,
                gender=data.get("gender"),
                phone=data.get("phone"),
                address=data.get("address"),
                created_by=request.current_user.get("sub")
            )
            db.add(patient)
            db.commit()
            
            return jsonify({
                "id": patient.id,
                "name": patient.name,
                "message": "Patient created successfully"
            }), 201
        
        except Exception as e:
            db.rollback()
            return jsonify({"error": str(e)}), 500

@app.route("/patients/<int:pid>", methods=["GET"])
@require_auth
def get_patient(pid):
    with SessionLocal() as db:
        patient = db.get(Patient, pid)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        age = None
        if patient.date_of_birth:
            today = datetime.now().date()
            age = today.year - patient.date_of_birth.year
            if today.month < patient.date_of_birth.month or (today.month == patient.date_of_birth.month and today.day < patient.date_of_birth.day):
                age -= 1
        
        return jsonify({
            "id": patient.id,
            "name": patient.name,
            "date_of_birth": patient.date_of_birth.isoformat() if patient.date_of_birth else None,
            "age": age,
            "gender": patient.gender,
            "phone": patient.phone,
            "address": patient.address,
            "created_at": patient.created_at.isoformat()
        }), 200

@app.route("/patients/<int:pid>", methods=["PUT"])
@require_auth
@require_role("admin", "dokter")
def update_patient(pid):
    data = request.get_json() or {}
    
    with SessionLocal() as db:
        patient = db.get(Patient, pid)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        try:
            if "name" in data:
                patient.name = data["name"]
            if "date_of_birth" in data and data["date_of_birth"]:
                patient.date_of_birth = datetime.fromisoformat(data["date_of_birth"]).date()
            if "gender" in data:
                patient.gender = data["gender"]
            if "phone" in data:
                patient.phone = data["phone"]
            if "address" in data:
                patient.address = data["address"]
            
            patient.updated_at = datetime.utcnow()
            db.commit()
            
            return jsonify({"message": "Patient updated successfully"}), 200
        
        except Exception as e:
            db.rollback()
            return jsonify({"error": str(e)}), 500

@app.route("/patients/<int:pid>", methods=["DELETE"])
@require_auth
@require_role("admin")
def delete_patient(pid):
    with SessionLocal() as db:
        patient = db.get(Patient, pid)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        try:
            db.delete(patient)
            db.commit()
            return jsonify({"message": "Patient deleted successfully"}), 200
        
        except Exception as e:
            db.rollback()
            return jsonify({"error": str(e)}), 500

@app.route("/records", methods=["GET"])
@require_auth
def get_all_records():
    with SessionLocal() as db:
        records = db.query(MedicalRecord).all()
        result = []
        for rec in records:
            result.append({
                "id": rec.id,
                "patient_id": rec.patient_id,
                "patient_name": rec.patient.name if rec.patient else None,
                "doctor_id": rec.doctor_id,
                "visit_time": rec.visit_time.isoformat() if rec.visit_time else None,
                "notes": rec.notes,
                "diagnoses": [{"id": d.id, "code": d.code, "description": d.description} for d in rec.diagnoses],
                "treatments": [{"id": t.id, "description": t.description} for t in rec.treatments],
                "prescriptions": [{"id": p.id, "drug_name": p.drug_name, "dosage": p.dosage, "instructions": p.instructions} for p in rec.prescriptions],
                "created_at": rec.created_at.isoformat()
            })
        return jsonify(result), 200

@app.route("/records", methods=["POST"])
@require_auth
@require_role("admin", "dokter")
def create_record():
    data = request.get_json() or {}
    required = ["patient_id", "visit_time"]
    
    if any(k not in data or data[k] is None for k in required):
        return jsonify({"error": "Missing required fields: patient_id, visit_time"}), 400
    
    with SessionLocal() as db:
        patient = db.get(Patient, data["patient_id"])
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        try:
            rec = MedicalRecord(
                patient_id=data["patient_id"],
                doctor_id=request.current_user.get("sub"),
                visit_time=datetime.fromisoformat(data["visit_time"]),
                notes=data.get("notes"),
                created_by=request.current_user.get("sub")
            )
            db.add(rec)
            db.flush()
            
            for d in data.get("diagnoses", []):
                db.add(Diagnosis(record_id=rec.id, code=d.get("code"), description=d["description"]))
            
            for t in data.get("treatments", []):
                db.add(Treatment(record_id=rec.id, description=t["description"]))
            
            for p in data.get("prescriptions", []):
                db.add(Prescription(
                    record_id=rec.id,
                    drug_name=p["drug_name"],
                    dosage=p.get("dosage"),
                    instructions=p.get("instructions")
                ))
            
            db.commit()
            return jsonify({"id": rec.id, "message": "Record created successfully"}), 201
        
        except Exception as e:
            db.rollback()
            return jsonify({"error": str(e)}), 500

@app.route("/records/<int:rid>", methods=["GET"])
@require_auth
def get_record(rid):
    with SessionLocal() as db:
        rec = db.get(MedicalRecord, rid)
        if not rec:
            return jsonify({"error": "Record not found"}), 404
        
        return jsonify({
            "id": rec.id,
            "patient_id": rec.patient_id,
            "patient_name": rec.patient.name if rec.patient else None,
            "doctor_id": rec.doctor_id,
            "visit_time": rec.visit_time.isoformat() if rec.visit_time else None,
            "notes": rec.notes,
            "diagnoses": [{"id": d.id, "code": d.code, "description": d.description} for d in rec.diagnoses],
            "treatments": [{"id": t.id, "description": t.description} for t in rec.treatments],
            "prescriptions": [{"id": p.id, "drug_name": p.drug_name, "dosage": p.dosage, "instructions": p.instructions} for p in rec.prescriptions],
            "created_at": rec.created_at.isoformat()
        }), 200

@app.route("/records/<int:rid>", methods=["PUT"])
@require_auth
@require_role("admin", "dokter")
def update_record(rid):
    data = request.get_json() or {}
    
    with SessionLocal() as db:
        rec = db.get(MedicalRecord, rid)
        if not rec:
            return jsonify({"error": "Record not found"}), 404
        
        user_id = request.current_user.get("sub")
        user_role = request.current_user.get("role")
        
        if user_role != "admin" and rec.created_by != user_id:
            return jsonify({"error": "You can only edit your own records"}), 403
        
        try:
            if "visit_time" in data:
                rec.visit_time = datetime.fromisoformat(data["visit_time"])
            if "notes" in data:
                rec.notes = data["notes"]
            
            rec.updated_at = datetime.utcnow()
            db.commit()
            
            return jsonify({"message": "Record updated successfully"}), 200
        
        except Exception as e:
            db.rollback()
            return jsonify({"error": str(e)}), 500

@app.route("/records/<int:rid>", methods=["DELETE"])
@require_auth
@require_role("admin", "dokter")
def delete_record(rid):
    with SessionLocal() as db:
        rec = db.get(MedicalRecord, rid)
        if not rec:
            return jsonify({"error": "Record not found"}), 404
        
        user_id = request.current_user.get("sub")
        user_role = request.current_user.get("role")
        
        if user_role != "admin" and rec.created_by != user_id:
            return jsonify({"error": "You can only delete your own records"}), 403
        
        try:
            db.delete(rec)
            db.commit()
            return jsonify({"message": "Record deleted successfully"}), 200
        
        except Exception as e:
            db.rollback()
            return jsonify({"error": str(e)}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "medical-record-service"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)