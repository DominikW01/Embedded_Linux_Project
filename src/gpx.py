import csv
import sys
from pathlib import Path

# venv/bin/python src/gpx.py data/trip-*_gps.csv for existing

HEADER = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<gpx version="1.1" creator="bike-tracker" xmlns="http://www.topografix.com/GPX/1/1">\n'
    "<trk><type>cycling</type><trkseg>\n"
)
FOOTER = "</trkseg></trk>\n</gpx>\n"


def csv_to_gpx(csv_path):
    csv_path = Path(csv_path)
    with open(csv_path) as f:
        rows = list(csv.DictReader(f))

    gpx_path = csv_path.with_name(csv_path.name.replace("_gps.csv", ".gpx"))
    with open(gpx_path, "w") as f:
        f.write(HEADER)
        for row in rows:
            f.write(f'<trkpt lat="{row["lat"]}" lon="{row["lon"]}"><time>{row["time"]}</time></trkpt>\n')
        f.write(FOOTER)
    return gpx_path


if __name__ == "__main__":
    for name in sys.argv[1:]:
        print(csv_to_gpx(name))
