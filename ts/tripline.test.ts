// Round-trip property for the TypeScript version. Run: npm test

import { test } from "node:test";
import assert from "node:assert/strict";
import fc from "fast-check";
import { encode, decode } from "./tripline.ts";

const riders = fc.stringMatching(/^[A-Za-z0-9]{1,20}$/);
const trips = fc.record({ rider: riders, start: fc.integer({ min: 0, max: 1439 }), km10: fc.integer({ min: 0, max: 1000 }) });

test("round trip", () => {
  fc.assert(fc.property(trips, (trip) => {
    // fc.record makes null-prototype objects, so copy into a plain one before comparing
    assert.deepEqual(decode(encode(trip)), { ...trip });
  }));
});

// hand-checked lines from the spec
test("examples", () => {
  assert.equal(encode({ rider: "Kai", start: 420, km10: 25 }), "Kai,07:00,2.5");
  assert.equal(encode({ rider: "A", start: 0, km10: 0 }), "A,00:00,0.0");
  assert.equal(encode({ rider: "Z9", start: 1439, km10: 1000 }), "Z9,23:59,100.0");
});

// lines encode could never make: decode must reject every one (spec "Bad input")
const badLines = [
  "Kai,24:00,2.5", "Kai,07:60,2.5", "Kai,7:00,2.5", "Kai,07:00,2.50", "Kai,07:00,02.5",
  "Kai,07:00,100.1", "Kai,07:00,2.5\n", "Ka,i,07:00,2.5", "", "Kai,07:00", "Kai,07:00,2.5,x",
  "K ai,07:00,2.5", ",07:00,2.5", "A".repeat(21) + ",07:00,2.5", "Kai,\u0660\u0667:00,2.5",
];
// trips that break a spec rule: encode must reject every one
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const badTrips: any[] = [
  { rider: "", start: 0, km10: 0 }, { rider: "A".repeat(21), start: 0, km10: 0 },
  { rider: "a b", start: 0, km10: 0 }, { rider: "Kai", start: -1, km10: 0 },
  { rider: "Kai", start: 1440, km10: 0 }, { rider: "Kai", start: 0, km10: -1 },
  { rider: "Kai", start: 0, km10: 1001 }, { rider: "Kai", start: 1.5, km10: 0 },
  { rider: null, start: 0, km10: 0 }, { rider: 123, start: 0, km10: 0 },
];

test("rejects bad lines", () => {
  for (const line of badLines) assert.throws(() => decode(line), Error, JSON.stringify(line));
});

test("rejects bad trips", () => {
  for (const trip of badTrips) assert.throws(() => encode(trip), Error, JSON.stringify(trip));
});
