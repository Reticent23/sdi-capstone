"""Round-trip property for the Python version. Run: python -m pytest -q"""

import string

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
