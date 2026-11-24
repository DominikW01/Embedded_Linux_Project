import serial
import pynmea2

PORT = "/dev/serial0"
BAUDRATE = 9600  # Change to 115200 for LC86L (B)

with serial.Serial(PORT, BAUDRATE, timeout=2) as gps:
    print("Reading LC86L GNSS data...")

    while True:
        raw = gps.readline()
        sentence = raw.decode("ascii", errors="ignore").strip()

        if sentence.startswith(("$GNRMC,", "$GPRMC,")):
            try:
                msg = pynmea2.parse(sentence)

                if msg.status == "A":
                    print(f"Latitude:  {msg.latitude:.6f}")
                    print(f"Longitude: {msg.longitude:.6f}")
                    print(f"UTC time:  {msg.timestamp}")
                    print("------------------------")
                else:
                    print("Waiting for valid GNSS fix...")

            except pynmea2.ParseError:
                print("Invalid NMEA sentence")
