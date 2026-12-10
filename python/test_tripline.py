"""Round-trip property for the Python version. Run: python -m pytest -q"""

import string

import pytest
from hypothesis import given, strategies as st

from tripline import Trip, decode, encode

riders = st.text(alphabet=string.ascii_letters + string.digits, min_size=1, max_size=20)
trips = st.builds(Trip, riders, st.integers(0, 1439), st.integers(0, 1000))


@given(trips)
def test_round_trip(trip):
    assert decode(encode(trip)) == trip


# hand-checked lines from the spec
def test_examples():
    assert encode(Trip("Kai", 420, 25)) == "Kai,07:00,2.5"
    assert encode(Trip("A", 0, 0)) == "A,00:00,0.0"
    assert encode(Trip("Z9", 1439, 1000)) == "Z9,23:59,100.0"


# lines encode could never make: decode must reject every one (spec "Bad input")
BAD_LINES = [
    "Kai,24:00,2.5", "Kai,07:60,2.5", "Kai,7:00,2.5", "Kai,07:00,2.50", "Kai,07:00,02.5",
    "Kai,07:00,100.1", "Kai,07:00,2.5\n", "Ka,i,07:00,2.5", "", "Kai,07:00", "Kai,07:00,2.5,x",
    "K ai,07:00,2.5", ",07:00,2.5", "A" * 21 + ",07:00,2.5", "Kai,\u0660\u0667:00,2.5",
]
# trips that break a spec rule: encode must reject every one
BAD_TRIPS = [
    Trip("", 0, 0), Trip("A" * 21, 0, 0), Trip("a b", 0, 0), Trip("Kai", -1, 0), Trip("Kai", 1440, 0),
    Trip("Kai", 0, -1), Trip("Kai", 0, 1001), Trip("Kai", 1.5, 0), Trip(None, 0, 0), Trip(123, 0, 0),
]


@pytest.mark.parametrize("line", BAD_LINES)
def test_rejects_bad_lines(line):
    with pytest.raises(ValueError):
        decode(line)


@pytest.mark.parametrize("trip", BAD_TRIPS)
def test_rejects_bad_trips(trip):
    with pytest.raises(ValueError):
        encode(trip)
