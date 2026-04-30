import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SEAT_MAP_PATH = ROOT_DIR / "database" / "seat_map.json"

class SeatMapper:
    def __init__(self, seat_map_path: str | None = None):
        path = Path(seat_map_path) if seat_map_path else SEAT_MAP_PATH
        with open(path, "r", encoding="utf-8") as f:
            self.data = json.load(f)
        self.seats = self.data.get("seats", [])

    def find_seat(self, center_x: int, center_y: int):
        for seat in self.seats:
            if seat["x1"] <= center_x <= seat["x2"] and seat["y1"] <= center_y <= seat["y2"]:
                return seat
        return None
