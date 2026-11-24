# Run from the repo folder to generate fake logging data:
#   SCENARIO=red_light PYTHONPATH=sim venv/bin/python src/main.py
#   SCENARIO=bumps PYTHONPATH=sim venv/bin/python src/detector.py

import os
import sys
import time
from datetime import datetime, timedelta, timezone

SCENARIOS = {
    "parked": [("parked", 600)],
    "bumps": [("parked", 20), ("bump", 1)] * 15,
    "push": [("parked", 30), ("push", 20), ("parked", 180)],
    "ride": [("parked", 30), ("ride", 600), ("parked", 180)],
    "red_light": [("parked", 30), ("ride", 300), ("red_light", 60), ("ride", 300), ("parked", 180)],
    "no_fix_at_start": [("parked", 30), ("ride_no_gps", 90), ("ride", 300), ("parked", 180)],
}
SHAKE = {"parked": 0.02, "red_light": 0.05, "bump": 3.0, "push": 0.8, "ride": 1.5, "ride_no_gps": 1.5}
SPEED_KMH = {"push": 4, "ride": 18, "ride_no_gps": 18}
START = datetime(2000, 1, 1, 10, 0, tzinfo=timezone.utc)

name = os.environ.get("SCENARIO", "ride")
segments = SCENARIOS[name]
now = 0.0
shown = None

def doing(t):
    for kind, seconds in segments:
        if t < seconds:
            return kind
        t -= seconds
    return None

def meters(t):
    total = 0
    for kind, seconds in segments:
        part = min(t, seconds)
        total += SPEED_KMH.get(kind, 0) / 3.6 * part
        t -= part
    return total

def fake_monotonic():
    return now

def fake_sleep(seconds):
    global now, shown
    now += seconds
    kind = doing(now)
    if kind is None:
        print(f"[sim] scenario '{name}' is over")
        sys.exit(0)
    if kind != shown:
        print(f"[sim {START + timedelta(seconds=now):%H:%M:%S}] bike: {kind}")
        shown = kind

time.monotonic = fake_monotonic
time.sleep = fake_sleep
