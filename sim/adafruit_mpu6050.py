import random
import fake_world

class MPU6050:
    def __init__(self, i2c):
        pass

    @property
    def acceleration(self):
        shake = fake_world.SHAKE[fake_world.doing(fake_world.now)]
        return (random.gauss(0, shake), random.gauss(0, shake), 9.81 + random.gauss(0, shake))

    @property
    def gyro(self):
        return (0.0, 0.0, 0.0)

    @property
    def temperature(self):
        return 21.0
