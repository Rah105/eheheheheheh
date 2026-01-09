from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from db import Base

class MedicalRecord(Base):
    __tablename__ = "medical_records"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, nullable=False)
    doctor_id = Column(Integer, nullable=False)
    visit_time = Column(DateTime, nullable=False)
    notes = Column(Text, nullable=True)
    diagnoses = relationship("Diagnosis", back_populates="record", cascade="all, delete-orphan")
    treatments = relationship("Treatment", back_populates="record", cascade="all, delete-orphan")
    prescriptions = relationship("Prescription", back_populates="record", cascade="all, delete-orphan")

class Diagnosis(Base):
    __tablename__ = "diagnoses"
    id = Column(Integer, primary_key=True)
    record_id = Column(Integer, ForeignKey("medical_records.id"), nullable=False)
    code = Column(String(20), nullable=True)
    description = Column(Text, nullable=False)
    record = relationship("MedicalRecord", back_populates="diagnoses")

class Treatment(Base):
    __tablename__ = "treatments"
    id = Column(Integer, primary_key=True)
    record_id = Column(Integer, ForeignKey("medical_records.id"), nullable=False)
    description = Column(Text, nullable=False)
    record = relationship("MedicalRecord", back_populates="treatments")

class Prescription(Base):
    __tablename__ = "prescriptions"
    id = Column(Integer, primary_key=True)
    record_id = Column(Integer, ForeignKey("medical_records.id"), nullable=False)
    drug_name = Column(String(120), nullable=False)
    dosage = Column(String(120), nullable=True)
    instructions = Column(Text, nullable=True)
    record = relationship("MedicalRecord", back_populates="prescriptions")
