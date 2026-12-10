// reads the trips Python made and checks the TypeScript version gives the same lines
import { readFileSync } from "node:fs";
import { encode, decode } from "../ts/tripline.ts";

const rows: [string, number, number, string][] = JSON.parse(readFileSync(process.argv[2], "utf8"));
let mismatches = 0;
for (const [rider, start, km10, line] of rows) {
  const back = decode(line);
  const same = encode({ rider, start, km10 }) === line
    && back.rider === rider && back.start === start && back.km10 === km10;
  if (!same) mismatches++;
}
console.log("trips", rows.length, "mismatches", mismatches);
