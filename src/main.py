# LED pins: 17 and 27

# from gpiozero import LED
from time import sleep
import serial

import imu

# # Define LEDs
# led1 = LED(17)
# led2 = LED(27)

import time

from detector import detect_riding, measure_shake
from gps import open_gps, read_fix
from trip import Trip, speed_kmh

START_CHECKS = 5
STOP_TIME = 120

gps = open_gps()
trip = None
moving_checks = 0
last_movement = 0

while True:
    moving = detect_riding(measure_shake())
    moving_checks = moving_checks + 1 if moving else 0

    if trip is None:
        if moving_checks >= START_CHECKS:
            msg = read_fix(gps)
            if msg:
                trip = Trip(msg)
                trip.add(msg)
                last_movement = time.monotonic()
                print("Trip started")
            else:
                print("Moving, waiting for GPS fix...")
    else:
        msg = read_fix(gps)
        speed = speed_kmh(msg) if msg else 0
        if moving or speed > 3:
            last_movement = time.monotonic()
            if msg:
                trip.add(msg)
        elif time.monotonic() - last_movement > STOP_TIME:
            print(trip.finish())
            trip = None

# Initialize everything
# Periodically check IMU and figure out if the bike is moving (roughly every 10s-20s)
# If moving:
# Generate new file (named e.g. trip-2026_11_12-14_17_gps)
# Turn on GNSS
# Log position periodically (e.g. every 1s-5s)
# Keep IMU checking
# If no more movement for e.g. 2 minutes: End trip (and delete the last 2 minutes of readings)
# Stop GNSS

# After trip:
# Do meta-calculations (like overall distance, time, speed, ...)
# Save those into the file (or a second file for the metadata)
# second file: trip-2026_11_12-14_17_metadata

# Check if position actually changed (out of a radius of maybe 10m-20m) by reading the file which was just cerated
# If not: Delete trip file or mark as "no real trip"

# Check for internet connection and try to push file to Strava API
# -> do correct formatting, define a name etc for the trip
# interesting: stable internet connection, correct timestamps
# maybe decide which gets pushed to strava, like minimum 5km



# Implied:
# Status checks on GNSS and IMU: Are they active?   