import csv
import os
from datetime import datetime
from pathlib import Path

LOG_FILEPATH = Path(__file__).resolve().parent.parent / "data"
CSV_HEADER = ["timestamp", "latitude", "longitude", "shaking"]


class Logger():
    def __init__(self, log_dir=LOG_FILEPATH):
        self.log_dir = log_dir
        self.active_file = None

    def create_new_ride(self):
        '''Create new ride file and set it as active. Returns the file path.'''
        os.makedirs(self.log_dir, exist_ok=True)
        name = datetime.now().strftime("ride_%Y-%m-%d_%H-%M-%S.csv")
        self.active_file = os.path.join(self.log_dir, name)
        with open(self.active_file, "w", newline="") as f:
            csv.writer(f).writerow(CSV_HEADER)
        return self.active_file

    def add_data_to_ride(self, timestamp, latitude, longitude, shaking: bool):
        '''Write data to active ride file.'''
        if self.active_file is None:
            raise RuntimeError("No active ride. Call create_new_ride() first.")
        if isinstance(timestamp, datetime):
            timestamp = timestamp.isoformat()
        with open(self.active_file, "a", newline="") as f:
            csv.writer(f).writerow([timestamp, latitude, longitude, bool(shaking)])
