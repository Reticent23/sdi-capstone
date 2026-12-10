"""Cross-language check (R7). Run from the capstone folder:

    python/.venv/Scripts/python.exe oracle/cross_check.py

Python makes 2000 random trips and their lines, then the TypeScript version
encodes and decodes the same trips and counts any that don't match.
"""

import json
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "python"))
from tripline import Trip, decode, encode  # noqa: E402

rng = random.Random(3103)
EDGES = [0, 1, 9, 10, 99, 100, 999, 1000]
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"


def number(top):
    # about 1 in 3 picks an edge value, the rest are anywhere in range
    if rng.random() < 0.3:
        return rng.choice([e for e in EDGES if e <= top] + [top])
    return rng.randint(0, top)


rows = []
for _ in range(2000):
    rider = "".join(rng.choice(LETTERS) for _ in range(rng.randint(1, 20)))
    trip = Trip(rider, number(1439), number(1000))
    line = encode(trip)
    assert decode(line) == trip
    rows.append([trip.rider, trip.start, trip.km10, line])

trips_file = HERE / "trips.json"
trips_file.write_text(json.dumps(rows))
print("python made", len(rows), "trips", flush=True)
subprocess.run(["node", str(HERE / "check_trips.ts"), str(trips_file)], check=True)
