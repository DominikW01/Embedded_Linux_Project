import math
import statistics
import time

from imu import read_imu

RIDING_THRESHOLD = 0.5


def measure_shake(seconds=1.0):
    '''Read the IMU for a while and return how much the acceleration changed (m/s^2).'''
    values = []
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        accel, gyro = read_imu()
        values.append(math.sqrt(accel[0] ** 2 + accel[1] ** 2 + accel[2] ** 2))
        time.sleep(0.02)
    return statistics.stdev(values)


def detect_riding(shake: float) -> bool:
    '''Decide based on IMU data wheter a ride is active or not. Returns a bool wheter it is a ride.'''
    return shake > RIDING_THRESHOLD


if __name__ == "__main__":
    while True:
        shake = measure_shake()
        print(f"shake={shake:.3f}  riding={detect_riding(shake)}")