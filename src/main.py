# LED pins: 17 and 27

from gpiozero import LED
from time import sleep

# Define LEDs
led1 = LED(17)
led2 = LED(27)

try:
    while True:
        led1.on()
        led2.off()
        sleep(1)

        led1.off()
        led2.on()
        sleep(1)

except KeyboardInterrupt:
    print("Program stopped")

finally:
    led1.off()
    led2.off()
