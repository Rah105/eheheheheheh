from sqlalchemy import Column, Integer, String
from db import Base

class Doctor(Base):
    __tablename__ = "doctors"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    specialty = Column(String(120), nullable=False)
    phone = Column(String(30), nullable=True)
