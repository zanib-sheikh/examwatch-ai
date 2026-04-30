from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from database import Base

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    roll_no = Column(String, unique=True, index=True, nullable=False)
    class_section = Column(String, nullable=False)

class Seat(Base):
    __tablename__ = "seats"
    id = Column(Integer, primary_key=True, index=True)
    seat_id = Column(String, index=True, nullable=False)
    room_id = Column(String, index=True, nullable=False)
    x1 = Column(Integer, nullable=False)
    y1 = Column(Integer, nullable=False)
    x2 = Column(Integer, nullable=False)
    y2 = Column(Integer, nullable=False)
    student_roll_no = Column(String, nullable=False)

class Incident(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    camera_id = Column(String, nullable=False)
    room_id = Column(String, nullable=False)
    seat_id = Column(String, nullable=True)
    student_roll_no = Column(String, nullable=True)
    student_name = Column(String, nullable=True)
    confidence = Column(Float, nullable=False)
    bbox = Column(String, nullable=False)
    snapshot_path = Column(String, nullable=False)
