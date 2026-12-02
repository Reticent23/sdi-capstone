# Trip line encoder and decoder: spec

Written before any code was generated. Both versions (Python and TypeScript) are built from this text only.

## A trip

- `rider`: 1 to 20 characters, only letters A-Z, a-z and digits 0-9.
- `start`: the minute of the day the trip starts, a whole number from 0 to 1439 (00:00 to 23:59).
- `km10`: the distance in tenths of a km, a whole number from 0 to 1000 (0.0 to 100.0 km).

## The line

`encode(trip)` gives one line: `rider,HH:MM,K.T`

- `HH:MM` is `start` as hours and minutes, each two digits (`420` -> `07:00`).
- `K.T` is `km10 / 10` with exactly one digit after the point (`25` -> `2.5`, `0` -> `0.0`, `1000` -> `100.0`).
- No spaces, no line ending.

Example: rider `Kai`, start `420`, km10 `25` -> `Kai,07:00,2.5`

`decode(line)` turns a line back into a trip.

## Bad input

- `encode` rejects a trip that breaks any rule above.
- `decode` rejects any line that `encode` could not have made (wrong number of parts, `7:00` instead of `07:00`, `2.50`, `24:00`, a comma in the name, and so on).
- Python raises `ValueError`. TypeScript throws an `Error`.

## Round trip

- For every valid trip: `decode(encode(trip)) == trip`.
- For every line `encode` can make: `encode(decode(line)) == line`.
