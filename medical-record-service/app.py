from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from db import Base, engine, SessionLocal
from models import MedicalRecord, Diagnosis, Treatment, Prescription

app = Flask(__name__)
CORS(app)

with engine.begin():
    Base.metadata.create_all(bind=engine)

@app.post("/records")
def create_record():
    data = request.get_json() or {}
    required = ["patient_id", "doctor_id", "visit_time"]
    if any(k not in data or not data[k] for k in required):
        return jsonify({"error": "Missing fields"}), 400

    with SessionLocal() as db:
        rec = MedicalRecord(
            patient_id=data["patient_id"],
            doctor_id=data["doctor_id"],
            visit_time=datetime.fromisoformat(data["visit_time"]),
            notes=data.get("notes"),
        )
        db.add(rec); db.flush()
        for d in data.get("diagnoses", []):
            db.add(Diagnosis(record_id=rec.id, code=d.get("code"), description=d["description"]))
        for t in data.get("treatments", []):
            db.add(Treatment(record_id=rec.id, description=t["description"]))
        for p in data.get("prescriptions", []):
            db.add(Prescription(record_id=rec.id, drug_name=p["drug_name"], dosage=p.get("dosage"), instructions=p.get("instructions")))
        db.commit()
        return jsonify({"id": rec.id}), 200

@app.get("/records/<int:rid>")
def get_record(rid):
    with SessionLocal() as db:
        rec = db.get(MedicalRecord, rid)
        if not rec: return jsonify({"error": "not found"}), 404
        return jsonify({
            "id": rec.id, "patient_id": rec.patient_id, "doctor_id": rec.doctor_id,
            "visit_time": rec.visit_time.isoformat(), "notes": rec.notes,
            "diagnoses": [{"id": d.id, "code": d.code, "description": d.description} for d in rec.diagnoses],
            "treatments": [{"id": t.id, "description": t.description} for t in rec.treatments],
            "prescriptions": [{"id": p.id, "drug_name": p.drug_name, "dosage": p.dosage, "instructions": p.instructions} for p in rec.prescriptions]
        }), 200

@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8003)
