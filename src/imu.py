import time
import board
import adafruit_mpu6050

i2c = board.I2C()  # uses SCL/SDA
mpu = adafruit_mpu6050.MPU6050(i2c)

# while True:
#     print("Accel (m/s^2):", mpu.acceleration)
#     print("Gyro (rad/s): ", mpu.gyro)
#     print("Temp (C):     ", mpu.temperature)
#     time.sleep(0.5)

def read_imu():
    '''Return the readings of the IMU.'''
    return f"accel = {mpu.acceleration}, gyro = {mpu.gyro}, temp = {mpu.temperature}"