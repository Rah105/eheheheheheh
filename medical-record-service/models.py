from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from db import Base

class Patient(Base):
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(20), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by = Column(Integer, nullable=True)
    
    medical_records = relationship("MedicalRecord", back_populates="patient", cascade="all, delete-orphan")

class MedicalRecord(Base):
    __tablename__ = "medical_records"
    
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, nullable=False)
    visit_time = Column(DateTime, nullable=False)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by = Column(Integer, nullable=True)
    
    patient = relationship("Patient", back_populates="medical_records")
    diagnoses = relationship("Diagnosis", back_populates="record", cascade="all, delete-orphan")
    treatments = relationship("Treatment", back_populates="record", cascade="all, delete-orphan")
    prescriptions = relationship("Prescription", back_populates="record", cascade="all, delete-orphan")

class Diagnosis(Base):
    __tablename__ = "diagnoses"
    
    id = Column(Integer, primary_key=True)
    record_id = Column(Integer, ForeignKey("medical_records.id"), nullable=False)
    code = Column(String(20), nullable=True)
    description = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    record = relationship("MedicalRecord", back_populates="diagnoses")

class Treatment(Base):
    __tablename__ = "treatments"
    
    id = Column(Integer, primary_key=True)
    record_id = Column(Integer, ForeignKey("medical_records.id"), nullable=False)
    description = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    record = relationship("MedicalRecord", back_populates="treatments")

class Prescription(Base):
    __tablename__ = "prescriptions"
    
    id = Column(Integer, primary_key=True)
    record_id = Column(Integer, ForeignKey("medical_records.id"), nullable=False)
    drug_name = Column(String(120), nullable=False)
    dosage = Column(String(120), nullable=True)
    instructions = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    record = relationship("MedicalRecord", back_populates="prescriptions")