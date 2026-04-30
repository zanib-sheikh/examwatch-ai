import argparse
import time
from datetime import datetime
from pathlib import Path
import cv2
import requests
from ultralytics import YOLO
from seat_mapper import SeatMapper

ROOT_DIR = Path(__file__).resolve().parents[1]
SNAPSHOT_DIR = ROOT_DIR / "snapshots"
SNAPSHOT_DIR.mkdir(exist_ok=True)

class PhoneDetector:
    def __init__(self, model_name="yolov8n.pt", backend_url="http://127.0.0.1:8000", confidence=0.35):
        self.model = YOLO(model_name)
        self.backend_url = backend_url.rstrip("/")
        self.confidence = confidence
        self.mapper = SeatMapper()
        self.phone_class_names = {"cell phone", "mobile phone", "phone"}
        self.last_alert_time = 0
        self.cooldown_seconds = 5

    def _is_phone(self, class_name: str) -> bool:
        return class_name.lower() in self.phone_class_names

    def _save_snapshot(self, frame, bbox, camera_id):
        x1, y1, x2, y2 = [int(v) for v in bbox]
        annotated = frame.copy()
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 0, 255), 2)
        filename = f"{camera_id}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        path = SNAPSHOT_DIR / filename
        cv2.imwrite(str(path), annotated)
        return f"/snapshots/{filename}"

    def _send_incident(self, payload):
        try:
            requests.post(f"{self.backend_url}/incidents", json=payload, timeout=3)
        except requests.RequestException as exc:
            print(f"Backend not reachable: {exc}")

    def process_stream(self, source="0", camera_id="CAM-ROOM-101", room_id="ROOM-101", display=True):
        video_source = int(source) if str(source).isdigit() else source
        cap = cv2.VideoCapture(video_source)
        if not cap.isOpened():
            raise RuntimeError(f"Could not open video source: {source}")

        print("Monitoring started. Press Q to stop.")
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            results = self.model(frame, verbose=False)[0]
            for box in results.boxes:
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                class_name = self.model.names.get(cls_id, "")
                if conf < self.confidence or not self._is_phone(class_name):
                    continue

                now = time.time()
                if now - self.last_alert_time < self.cooldown_seconds:
                    continue
                self.last_alert_time = now

                x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
                center_x, center_y = int((x1 + x2) / 2), int((y1 + y2) / 2)
                seat = self.mapper.find_seat(center_x, center_y)
                snapshot_path = self._save_snapshot(frame, (x1, y1, x2, y2), camera_id)

                payload = {
                    "camera_id": camera_id,
                    "room_id": room_id,
                    "seat_id": seat["seat_id"] if seat else None,
                    "student_roll_no": seat["student_roll_no"] if seat else None,
                    "student_name": None,
                    "confidence": round(conf, 4),
                    "bbox": f"{x1},{y1},{x2},{y2}",
                    "snapshot_path": snapshot_path,
                }
                print("Phone detected:", payload)
                self._send_incident(payload)

            if display:
                cv2.imshow("ExamWatch AI - Phone Detection", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ExamWatch AI YOLOv8 phone detector")
    parser.add_argument("--source", default="0", help="Webcam index, video file path, or RTSP URL")
    parser.add_argument("--camera-id", default="CAM-ROOM-101")
    parser.add_argument("--room-id", default="ROOM-101")
    parser.add_argument("--backend", default="http://127.0.0.1:8000")
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--no-display", action="store_true")
    args = parser.parse_args()

    detector = PhoneDetector(model_name=args.model, backend_url=args.backend)
    detector.process_stream(args.source, args.camera_id, args.room_id, display=not args.no_display)
