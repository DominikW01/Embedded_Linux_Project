import csv
import math
import os
from pathlib import Path

from gps import speed_kmh
from gpx import csv_to_gpx

DATA = Path(__file__).parent.parent / "data"
METERS_PER_DEGREE = 111320
MIN_DISTANCE = 100

def distance(a, b):
    north = (b.latitude - a.latitude) * METERS_PER_DEGREE
    east = (b.longitude - a.longitude) * METERS_PER_DEGREE * math.cos(math.radians(a.latitude))
    return math.hypot(north, east)

class Trip:
    def __init__(self, msg):
        DATA.mkdir(parents=True, exist_ok=True)
        self.path = DATA / f"trip-{msg.datetime:%Y_%m_%d-%H_%M}_gps.csv"
        self.file = open(self.path, "w", newline="")
        self.writer = csv.writer(self.file)
        self.writer.writerow(["time", "lat", "lon", "speed_kmh"])
        self.points = []
        self.meters = 0

    def add(self, msg):
        row = [msg.datetime.isoformat(), msg.latitude, msg.longitude, round(speed_kmh(msg), 1)]
        self.writer.writerow(row)
        self.file.flush()
        os.fsync(self.file.fileno())
        if self.points:
            self.meters += distance(self.points[-1], msg)
        self.points.append(msg)

    def finish(self):
        self.file.close()
        if self.meters < MIN_DISTANCE:
            self.path.unlink()
            return f"Trip deleted, only {self.meters:.0f} m"
        summary = self.write_summary()
        csv_to_gpx(self.path)
        return f"Trip saved: {summary['distance_km']} km in {summary['duration_min']} min"

    def sibling(self, ending):
        return self.path.with_name(self.path.name.replace("_gps.csv", ending))

    def write_summary(self):
        start = self.points[0].datetime
        end = self.points[-1].datetime
        minutes = (end - start).total_seconds() / 60
        km = self.meters / 1000
        summary = {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "duration_min": round(minutes, 1),
            "distance_km": round(km, 2),
            "avg_speed_kmh": round(km / (minutes / 60), 1) if minutes else 0,
        }
        with open(self.sibling("_metadata.csv"), "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=summary)
            writer.writeheader()
            writer.writerow(summary)
        return summary
