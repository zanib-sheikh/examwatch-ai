# ExamWatch AI

**ExamWatch AI: Intelligent Room-wise Invigilation System with Phone Detection & Seat-Based Student Identification**

This project detects mobile phones from a webcam/RTSP stream using YOLOv8 + OpenCV, maps the phone bounding-box center to a pre-defined seat plan, identifies the mapped student, stores the incident in SQLite, saves a snapshot, and sends a live alert to the React dashboard through FastAPI WebSockets.

## 1. Core Features

- Real-time room monitoring from webcam, video file, or RTSP CCTV stream
- YOLOv8 phone detection using the COCO `cell phone` class
- Bounding-box extraction and center-point calculation
- Seat coordinate matching using `database/seat_map.json`
- Student identification from seat-to-roll-number mapping
- Snapshot evidence storage
- SQLite incident logging
- FastAPI REST APIs
- WebSocket alerts for dashboard notifications
- React + Tailwind dashboard with alerts, incident table, and student seat mapping

## 2. System Modules

### AI Engine
- `ai-engine/detector.py`
- Uses `ultralytics` and `opencv-python`
- Detects phones and posts incident data to the backend

### Backend
- `backend/main.py`
- FastAPI APIs, WebSocket endpoint, SQLite models, incident storage

### Frontend
- `frontend/src/App.jsx`
- React dashboard with Tailwind UI

### Database
- `database/examwatch.db` is created automatically
- Tables: `students`, `seats`, `incidents`

## 3. User Roles

### Admin
- Configure cameras, students, rooms, and seat mapping
- Review complete incident history

### Invigilator
- Start monitoring
- Receive live alerts
- View snapshots and student identification

## 4. Functional Requirements

- The system shall connect to CCTV/webcam streams.
- The system shall detect mobile phones in frames.
- The system shall calculate bounding-box center coordinates.
- The system shall map detections to room seat coordinates.
- The system shall identify the student assigned to the detected seat.
- The system shall save a snapshot as evidence.
- The system shall store incident records in SQLite.
- The system shall notify the dashboard in real time.

## 5. Architecture

Frontend React Dashboard → FastAPI REST + WebSocket Backend → YOLOv8/OpenCV AI Engine → SQLite Database

Detection flow:

1. Camera stream is captured.
2. YOLOv8 scans frames for `cell phone`.
3. Bounding box and center point are calculated.
4. Center point is matched with seat regions from JSON.
5. Seat is linked with student roll number.
6. Snapshot is saved.
7. Incident is stored in SQLite.
8. WebSocket alert is sent to dashboard.

## 6. Folder Structure

```text
examwatch-ai/
├── ai-engine/
│   ├── detector.py
│   └── seat_mapper.py
├── backend/
│   ├── database.py
│   ├── init_db.py
│   ├── main.py
│   ├── models.py
│   ├── requirements.txt
│   └── schemas.py
├── database/
│   ├── sample_data.sql
│   └── seat_map.json
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── src/
│       ├── api.js
│       ├── App.jsx
│       ├── index.css
│       └── main.jsx
├── snapshots/
│   └── mock-phone-detection.jpg
└── README.md
```

## 7. Installation

### Backend + AI Engine

```bash
cd examwatch-ai/backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
python init_db.py
uvicorn main:app --reload
```

Backend runs on:

```text
http://127.0.0.1:8000
```

API docs:

```text
http://127.0.0.1:8000/docs
```

### Frontend

Open a second terminal:

```bash
cd examwatch-ai/frontend
npm install
npm run dev
```

Frontend runs on:

```text
http://127.0.0.1:5173
```

## 8. How to Test Detection

### Quick dashboard test without camera

1. Start backend.
2. Start frontend.
3. Open the dashboard.
4. Click **Test Alert**.
5. A mock incident appears in the alert panel and incident table.

### Real webcam detection

1. Start backend.
2. In dashboard, click **Start Monitoring**.
3. Allow webcam access if required by the OS.
4. Show a mobile phone to the camera.
5. The AI engine detects the phone and sends an incident to the backend.

Manual AI command:

```bash
cd examwatch-ai
python ai-engine/detector.py --source 0 --camera-id CAM-ROOM-101 --room-id ROOM-101
```

### RTSP stream detection

```bash
python ai-engine/detector.py --source "rtsp://username:password@camera-ip/stream" --camera-id CAM-ROOM-101 --room-id ROOM-101
```

## 9. Sample API Calls

### Get cameras

```bash
curl http://127.0.0.1:8000/cameras
```

### Get students

```bash
curl http://127.0.0.1:8000/students
```

### Get incidents

```bash
curl http://127.0.0.1:8000/incidents
```

### Create mock detection

```bash
curl -X POST http://127.0.0.1:8000/mock-detection
```

## 10. Notes

- The default YOLOv8 nano model downloads automatically on first run.
- For final-year demonstration, the mock alert button is included so the dashboard can be tested even without CCTV.
- For higher accuracy, train a custom YOLOv8 model on exam-room phone datasets and replace `yolov8n.pt` with your custom `.pt` file.
- Update `database/seat_map.json` according to the real camera frame size and actual classroom seating layout.
