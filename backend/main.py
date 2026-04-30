import asyncio
import subprocess
import sys
from pathlib import Path
from typing import List
from fastapi import FastAPI, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Student, Seat, Incident
from schemas import MonitoringRequest, IncidentCreate, IncidentOut, StudentOut
from init_db import seed

ROOT_DIR = Path(__file__).resolve().parents[1]
AI_DETECTOR = ROOT_DIR / "ai-engine" / "detector.py"
SNAPSHOT_DIR = ROOT_DIR / "snapshots"
SNAPSHOT_DIR.mkdir(exist_ok=True)

Base.metadata.create_all(bind=engine)
seed()

app = FastAPI(title="ExamWatch AI API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/snapshots", StaticFiles(directory=str(SNAPSHOT_DIR)), name="snapshots")

monitoring_process = None

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        stale = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                stale.append(connection)
        for connection in stale:
            self.disconnect(connection)

manager = ConnectionManager()

@app.get("/")
def root():
    return {"message": "ExamWatch AI backend is running"}

@app.get("/cameras")
def get_cameras():
    return [
        {"camera_id": "CAM-ROOM-101", "room_id": "ROOM-101", "name": "Exam Room 101", "source": "0", "status": "available"},
        {"camera_id": "CAM-ROOM-102", "room_id": "ROOM-102", "name": "Exam Room 102", "source": "rtsp://example.com/stream", "status": "mock"},
    ]

@app.post("/start-monitoring")
def start_monitoring(req: MonitoringRequest):
    global monitoring_process
    if monitoring_process and monitoring_process.poll() is None:
        return {
    "status": "started",
    "message": "AI detector launched successfully",
    "camera_id": req.camera_id
}

    cmd = [
        sys.executable,
        str(AI_DETECTOR),
        "--source", req.source,
        "--camera-id", req.camera_id,
        "--room-id", req.room_id,
        "--backend", "http://127.0.0.1:8000",
    ]
    monitoring_process = subprocess.Popen(cmd, cwd=str(ROOT_DIR))
    return {"status": "started", "camera_id": req.camera_id, "room_id": req.room_id, "source": req.source}

@app.get("/students", response_model=list[StudentOut])
def get_students(db: Session = Depends(get_db)):
    return db.query(Student).all()

@app.get("/seats")
def get_seats(db: Session = Depends(get_db)):
    rows = db.query(Seat).all()
    return [
        {"id": s.id, "seat_id": s.seat_id, "room_id": s.room_id, "x1": s.x1, "y1": s.y1, "x2": s.x2, "y2": s.y2, "student_roll_no": s.student_roll_no}
        for s in rows
    ]

@app.get("/incidents", response_model=list[IncidentOut])
def get_incidents(db: Session = Depends(get_db)):
    return db.query(Incident).order_by(Incident.timestamp.desc()).all()

@app.post("/incidents", response_model=IncidentOut)
async def create_incident(payload: IncidentCreate, db: Session = Depends(get_db)):
    student_name = payload.student_name
    if payload.student_roll_no and not student_name:
        student = db.query(Student).filter(Student.roll_no == payload.student_roll_no).first()
        student_name = student.name if student else None

    incident = Incident(
        camera_id=payload.camera_id,
        room_id=payload.room_id,
        seat_id=payload.seat_id,
        student_roll_no=payload.student_roll_no,
        student_name=student_name,
        confidence=payload.confidence,
        bbox=payload.bbox,
        snapshot_path=payload.snapshot_path,
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)
    await manager.broadcast({
        "type": "PHONE_DETECTED",
        "incident": {
            "id": incident.id,
            "timestamp": incident.timestamp.isoformat(),
            "camera_id": incident.camera_id,
            "room_id": incident.room_id,
            "seat_id": incident.seat_id,
            "student_roll_no": incident.student_roll_no,
            "student_name": incident.student_name,
            "confidence": incident.confidence,
            "bbox": incident.bbox,
            "snapshot_path": incident.snapshot_path,
        },
    })
    return incident

@app.post("/mock-detection")
async def mock_detection(db: Session = Depends(get_db)):
    payload = IncidentCreate(
        camera_id="CAM-ROOM-101",
        room_id="ROOM-101",
        seat_id="A1",
        student_roll_no="302-221129",
        confidence=0.91,
        bbox="120,150,220,260",
        snapshot_path="/snapshots/mock-phone-detection.jpg",
    )
    return await create_incident(payload, db)

@app.websocket("/ws/alerts")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
