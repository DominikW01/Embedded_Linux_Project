import csv
import os
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
KNOTS_TO_KMH = 1.852

def speed_kmh(msg):
    return (msg.spd_over_grnd or 0) * KNOTS_TO_KMH

class Trip:
    def __init__(self, msg):
        self.path = DATA / f"trip-{msg.datetime:%Y_%m_%d-%H_%M}_gps.csv"
        self.file = open(self.path, "w", newline="")
        self.writer = csv.writer(self.file)
        self.writer.writerow(["time", "lat", "lon", "speed_kmh"])
        self.points = []

    def add(self, msg):
        row = [msg.datetime.isoformat(), msg.latitude, msg.longitude, round(speed_kmh(msg), 1)]
        self.writer.writerow(row)
        self.file.flush()
        os.fsync(self.file.fileno())
        self.points.append(msg)