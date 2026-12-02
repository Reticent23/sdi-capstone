"""Trip line encoder and decoder (see ../SPEC.md)."""

import re
from typing import NamedTuple


class Trip(NamedTuple):
    rider: str
    start: int  # minute of the day, 0-1439
    km10: int  # tenths of a km, 0-1000


RIDER = re.compile(r"[A-Za-z0-9]{1,20}")
LINE = re.compile(r"([A-Za-z0-9]{1,20}),(\d\d):(\d\d),(\d{1,3})\.(\d)")


def encode(trip: Trip) -> str:
    rider, start, km10 = trip
    if not isinstance(rider, str) or not RIDER.fullmatch(rider):
        raise ValueError(f"bad rider: {rider!r}")
    if type(start) is not int or not 0 <= start <= 1439:
        raise ValueError(f"bad start: {start!r}")
    if type(km10) is not int or not 0 <= km10 <= 1000:
        raise ValueError(f"bad km10: {km10!r}")
    return f"{rider},{start // 60:02d}:{start % 60:02d},{km10 // 10}.{km10 % 10}"


def decode(line: str) -> Trip:
    m = LINE.fullmatch(line)
    if not m:
        raise ValueError(f"bad line: {line!r}")
    rider, hh, mm, whole, tenth = m.groups()
    trip = Trip(rider, int(hh) * 60 + int(mm), int(whole) * 10 + int(tenth))
    # re-encode so anything encode would not make (24:00, 07:60, 01.5) is rejected
    if encode(trip) != line:
        raise ValueError(f"bad line: {line!r}")
    return trip
