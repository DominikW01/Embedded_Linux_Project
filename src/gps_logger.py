#!/usr/bin/env python3
"""
GPS logger for the Dragino LoRa/GPS HAT (Quectel GNSS module on the Pi UART).

Reads NMEA sentences from the serial port, keeps the latest position and
appends it to a CSV file every INTERVAL seconds.

Requirements:
    sudo apt install python3-serial      (or: pip install pyserial)

Usage:
    python3 gps_logger.py                       # defaults below
    python3 gps_logger.py --interval 5 --output ../data/trip.csv
    python3 gps_logger.py --baud 115200         # if 9600 shows garbage
"""

import argparse
import csv
import os
import sys
import time
from datetime import datetime, timezone

import serial

DEFAULT_PORT = "/dev/serial0"
DEFAULT_BAUD = 9600
DEFAULT_INTERVAL = 10.0  # seconds
DEFAULT_OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "data", "gps_log.csv")
# A fix older than this is treated as lost (e.g. GPS stopped sending).
FIX_MAX_AGE = 5.0  # seconds

CSV_HEADER = [
    "timestamp_utc", "latitude", "longitude", "altitude_m",
    "speed_kmh", "course_deg", "satellites", "hdop", "fix_quality",
]


# --------------------------------------------------------------------------
# NMEA parsing
# --------------------------------------------------------------------------

def checksum_ok(sentence: str) -> bool:
    """Validate the '*hh' checksum of an NMEA sentence ('$....*hh')."""
    if not sentence.startswith("$") or "*" not in sentence:
        return False
    body, _, given = sentence[1:].partition("*")
    calc = 0
    for ch in body:
        calc ^= ord(ch)
    try:
        return calc == int(given[:2], 16)
    except ValueError:
        return False


def nmea_to_decimal(value: str, hemisphere: str):
    """Convert NMEA ddmm.mmmm / dddmm.mmmm + N/S/E/W to signed decimal degrees."""
    if not value or not hemisphere:
        return None
    dot = value.find(".")
    if dot < 3:
        return None
    degrees = float(value[:dot - 2])
    minutes = float(value[dot - 2:])
    decimal = degrees + minutes / 60.0
    if hemisphere in ("S", "W"):
        decimal = -decimal
    return round(decimal, 7)


def to_float(value: str):
    try:
        return float(value)
    except ValueError:
        return None


def to_int(value: str):
    try:
        return int(value)
    except ValueError:
        return None


class GpsState:
    """Holds the most recent data merged from RMC and GGA sentences."""

    def __init__(self):
        self.latitude = None
        self.longitude = None
        self.altitude_m = None
        self.speed_kmh = None
        self.course_deg = None
        self.satellites = None
        self.hdop = None
        self.fix_quality = 0
        self.gps_datetime = None      # UTC time reported by the GPS
        self.last_fix_time = None     # time.monotonic() of last valid fix

    def has_fix(self) -> bool:
        return (self.last_fix_time is not None
                and time.monotonic() - self.last_fix_time <= FIX_MAX_AGE
                and self.latitude is not None
                and self.longitude is not None)

    def update(self, sentence: str):
        if not checksum_ok(sentence):
            return
        fields = sentence[1:].split("*")[0].split(",")
        msg = fields[0][2:]  # strip talker ID: GPRMC / GNRMC -> RMC
        if msg == "RMC":
            self._parse_rmc(fields)
        elif msg == "GGA":
            self._parse_gga(fields)

    def _parse_rmc(self, f):
        # $xxRMC,time,status,lat,N/S,lon,E/W,speed_kn,course,date,...
        if len(f) < 10:
            return
        if f[2] != "A":  # V = no valid fix
            return
        lat = nmea_to_decimal(f[3], f[4])
        lon = nmea_to_decimal(f[5], f[6])
        if lat is None or lon is None:
            return
        self.latitude, self.longitude = lat, lon
        speed_kn = to_float(f[7])
        self.speed_kmh = round(speed_kn * 1.852, 2) if speed_kn is not None else None
        self.course_deg = to_float(f[8])
        self.gps_datetime = self._parse_datetime(f[9], f[1])
        self.last_fix_time = time.monotonic()

    def _parse_gga(self, f):
        # $xxGGA,time,lat,N/S,lon,E/W,quality,numSV,HDOP,alt,M,...
        if len(f) < 10:
            return
        quality = to_int(f[6]) or 0
        self.fix_quality = quality
        self.satellites = to_int(f[7])
        self.hdop = to_float(f[8])
        if quality > 0:
            self.altitude_m = to_float(f[9])
            lat = nmea_to_decimal(f[2], f[3])
            lon = nmea_to_decimal(f[4], f[5])
            if lat is not None and lon is not None:
                self.latitude, self.longitude = lat, lon
                self.last_fix_time = time.monotonic()

    @staticmethod
    def _parse_datetime(date_str: str, time_str: str):
        # date ddmmyy, time hhmmss(.sss)
        try:
            dt = datetime.strptime(date_str + time_str.split(".")[0], "%d%m%y%H%M%S")
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            return None

    def as_row(self):
        # Prefer the GPS clock (the Pi may have no RTC / no network time).
        ts = self.gps_datetime or datetime.now(timezone.utc)
        return [
            ts.isoformat(timespec="seconds"),
            self.latitude, self.longitude, self.altitude_m,
            self.speed_kmh, self.course_deg, self.satellites,
            self.hdop, self.fix_quality,
        ]


# --------------------------------------------------------------------------
# Main loop
# --------------------------------------------------------------------------

def open_csv(path: str):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    new_file = not os.path.exists(path) or os.path.getsize(path) == 0
    fh = open(path, "a", newline="")
    writer = csv.writer(fh)
    if new_file:
        writer.writerow(CSV_HEADER)
        fh.flush()
    return fh, writer


def run(port: str, baud: int, interval: float, output: str):
    state = GpsState()
    fh, writer = open_csv(output)
    print(f"Reading GPS on {port} @ {baud} baud, logging every {interval:g}s to {output}")

    next_log = time.monotonic() + interval
    try:
        with serial.Serial(port, baud, timeout=1) as ser:
            while True:
                raw = ser.readline()
                if raw:
                    line = raw.decode("ascii", errors="ignore").strip()
                    if line.startswith("$"):
                        state.update(line)

                now = time.monotonic()
                if now >= next_log:
                    # Schedule from the previous slot so the interval doesn't drift.
                    next_log += interval
                    if next_log <= now:
                        next_log = now + interval

                    if state.has_fix():
                        row = state.as_row()
                        writer.writerow(row)
                        fh.flush()
                        os.fsync(fh.fileno())  # survive sudden power loss
                        print(f"{row[0]}  lat={row[1]}  lon={row[2]}  sats={row[6]}")
                    else:
                        sats = state.satellites if state.satellites is not None else "?"
                        print(f"No fix yet (satellites: {sats}) - nothing written")
    except serial.SerialException as exc:
        print(f"Serial error: {exc}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        fh.close()


def main():
    parser = argparse.ArgumentParser(description="Log GPS position to CSV.")
    parser.add_argument("--port", default=DEFAULT_PORT, help="serial device")
    parser.add_argument("--baud", type=int, default=DEFAULT_BAUD, help="baud rate")
    parser.add_argument("--interval", type=float, default=DEFAULT_INTERVAL,
                        help="seconds between CSV rows")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="CSV file path")
    args = parser.parse_args()
    run(args.port, args.baud, args.interval, args.output)


if __name__ == "__main__":
    main()
