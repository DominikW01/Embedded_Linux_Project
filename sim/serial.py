from datetime import timedelta

import fake_world

LAT = 55.36
LON = "01023.5678"
METERS_PER_DEGREE = 111320

def checksum(body):
    total = 0
    for ch in body:
        total ^= ord(ch)
    return f"{total:02X}"

def degrees_minutes(degrees):
    '''55.3687 -> "5522.1220", the way the GPS writes positions.'''
    whole = int(degrees)
    return f"{whole}{(degrees - whole) * 60:07.4f}"

class Serial:
    '''Fake GPS: every second one RMC sentence for where the bike is in the scenario.'''

    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def reset_input_buffer(self):
        pass

    def readline(self):
        fake_world.fake_sleep(1 - fake_world.now % 1)
        t = fake_world.now
        kind = fake_world.doing(t)
        when = fake_world.START + timedelta(seconds=round(t))
        lat = degrees_minutes(LAT + fake_world.meters(t) / METERS_PER_DEGREE)
        knots = fake_world.SPEED_KMH.get(kind, 0) / 1.852
        status = "V" if kind == "ride_no_gps" else "A"
        body = f"GNRMC,{when:%H%M%S}.000,{status},{lat},N,{LON},E,{knots:.2f},0.0,{when:%d%m%y},,,A"
        return f"${body}*{checksum(body)}\r\n".encode()
