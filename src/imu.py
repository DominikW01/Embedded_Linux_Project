import time
import board
import adafruit_mpu6050

adafruit_mpu6050._MPU6050_DEVICE_ID = 0x70

i2c = board.I2C()  # uses SCL/SDA
mpu = adafruit_mpu6050.MPU6050(i2c)

def read_imu():
    return mpu.acceleration, mpu.gyro

if __name__ == "__main__":
    while True:
        accel, gyro = read_imu()
        print("Accel (m/s^2):", accel)
        print("Gyro (rad/s): ", gyro)
        time.sleep(0.5)