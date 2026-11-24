import serial
import pynmea2

PORT = "/dev/serial0"
BAUDRATE = 9600  # Change to 115200 for LC86L (B)
KNOTS_TO_KMH = 1.852


def open_gps():
    return serial.Serial(PORT, BAUDRATE, timeout=2)


def read_fix(gps):
    gps.reset_input_buffer()
    while True:
        raw = gps.readline()
        if not raw:
            return None
        sentence = raw.decode("ascii", errors="ignore").strip()
        if not sentence.startswith(("$GNRMC,", "$GPRMC,")):
            continue
        try:
            msg = pynmea2.parse(sentence)
        except pynmea2.ParseError:
            return None
        return msg if msg.status == "A" else None


def speed_kmh(msg):
    return (msg.spd_over_grnd or 0) * KNOTS_TO_KMH


if __name__ == "__main__":
    with open_gps() as gps:
        print("Reading LC86L GNSS data...")
        while True:
            msg = read_fix(gps)
            if msg:
                print(f"{msg.datetime}  {msg.latitude:.6f}, {msg.longitude:.6f}  {speed_kmh(msg):.1f} km/h")
            else:
                print("Waiting for valid GNSS fix...")