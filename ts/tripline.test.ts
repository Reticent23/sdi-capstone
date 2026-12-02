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
