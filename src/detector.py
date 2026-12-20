import math
import statistics
import time

from imu import read_imu

RIDING_THRESHOLD = 1.0


def measure_shake(seconds=1.0):
    values = []
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        accel, _ = read_imu()
        values.append(math.hypot(*accel))
        time.sleep(0.02)
    return statistics.stdev(values)


def detect_riding(shake: float) -> bool:
    return shake > RIDING_THRESHOLD


if __name__ == "__main__":
    while True:
        shake = measure_shake()
        print(f"shake={shake:.3f}  riding={detect_riding(shake)}")