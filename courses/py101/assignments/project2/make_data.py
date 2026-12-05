"""Write readings.csv, a made-up data set of daily weather readings for PY101's Project 2.

Run it with `python make_data.py`. It writes the same file every time, on every computer: it
seeds random with a fixed number and draws only from random.random(), which Python's
documentation promises will give the same sequence for the same seed. The stations and their
readings are invented. The data set is under the Creative Commons Attribution 4.0
International license (CC BY 4.0), like the rest of PY101.
"""

import csv
import random
from datetime import date, timedelta

SEED = 2026
FIRST_DAY = date(2026, 9, 1)
DAYS = 91
# Each station's name, how much warmer than average it is (in °C), and its chance of rain.
STATIONS = [
    ("Harbor", 1.5, 0.40),
    ("Hilltop", -3.0, 0.45),
    ("Airport", 0.5, 0.30),
    ("Riverside", 0.0, 0.35),
]


def make_rows():
    """Return the data set's rows: one reading per station per day, in date order."""
    rows = []
    for day in range(DAYS):
        when = FIRST_DAY + timedelta(days=day)
        # The average falls from about 20 °C at the start of September to about 6 °C at the end
        # of November.
        average = 20 - 14 * day / (DAYS - 1)
        for station, offset, rain_chance in STATIONS:
            temp = f"{average + offset + (random.random() - 0.5) * 8:.1f}"
            if temp == "-0.0":
                temp = "0.0"
            rain = 0.0
            if random.random() < rain_chance:
                rain = random.random() ** 2 * 30
            rows.append([station, when.isoformat(), temp, f"{rain:.1f}"])
    return rows


def main():
    random.seed(SEED)
    with open("readings.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["station", "date", "temp_c", "rain_mm"])
        writer.writerows(make_rows())
    print(f"Wrote readings.csv: {DAYS * len(STATIONS)} readings from {len(STATIONS)} stations.")


if __name__ == "__main__":
    main()
