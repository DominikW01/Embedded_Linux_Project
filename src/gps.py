import serial
import pynmea2

PORT = "/dev/serial0"
BAUDRATE = 9600  # Change to 115200 for LC86L (B)


def open_gps():
    '''Open the serial port the GPS is connected to.'''
    return serial.Serial(PORT, BAUDRATE, timeout=2)


def read_fix(gps):
    '''Wait for the next RMC sentence. Return it if the GPS has a fix, otherwise None.'''
    gps.reset_input_buffer()
    while True:
        raw = gps.readline()
        if not raw:
            return None
        sentence = raw.decode("ascii", errors="ignore").strip()
        if sentence.startswith(("$GNRMC,", "$GPRMC,")):
            try:
                msg = pynmea2.parse(sentence)
            except pynmea2.ParseError:
                return None
            if msg.status == "A":
                return msg
            return None


if __name__ == "__main__":
    with open_gps() as gps:
        print("Reading LC86L GNSS data...")
        while True:
            msg = read_fix(gps)
            if msg:
                print(f"{msg.datetime}  {msg.latitude:.6f}, {msg.longitude:.6f}  {(msg.spd_over_grnd or 0) * 1.852:.1f} km/h")
            else:
                print("Waiting for valid GNSS fix...")