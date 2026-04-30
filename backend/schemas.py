from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class MonitoringRequest(BaseModel):
    camera_id: str = "CAM-ROOM-101"
    source: str = "0"
    room_id: str = "ROOM-101"

class StudentOut(BaseModel):
    id: int
    name: str
    roll_no: str
    class_section: str
    class Config:
        from_attributes = True

class IncidentCreate(BaseModel):
    camera_id: str
    room_id: str
    seat_id: Optional[str] = None
    student_roll_no: Optional[str] = None
    student_name: Optional[str] = None
    confidence: float
    bbox: str
    snapshot_path: str

class IncidentOut(IncidentCreate):
    id: int
    timestamp: datetime
    class Config:
        from_attributes = True
