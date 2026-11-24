import csv
import math
import os
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
KNOTS_TO_KMH = 1.852
EARTH_RADIUS = 6_371_000  # mean Earth radius in metres
MIN_DISTANCE = 100  # trips shorter than this (metres) are deleted

def speed_kmh(msg):
    return (msg.spd_over_grnd or 0) * KNOTS_TO_KMH

def distance(a, b):
    lat1, lat2 = math.radians(a.latitude), math.radians(b.latitude)
    dlat = lat2 - lat1
    dlon = math.radians(b.longitude - a.longitude)
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS * math.asin(math.sqrt(h))

class Trip:
    def __init__(self, msg):
        DATA.mkdir(parents=True, exist_ok=True)
        self.path = DATA / f"trip-{msg.datetime:%Y_%m_%d-%H_%M}_gps.csv"
        self.file = open(self.path, "w", newline="")
        self.writer = csv.writer(self.file)
        self.writer.writerow(["time", "lat", "lon", "speed_kmh"])
        self.points = []
        self.meters = 0.0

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