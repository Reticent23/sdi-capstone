// Trip line encoder and decoder (see ../SPEC.md).

export type Trip = {
  rider: string;
  start: number; // minute of the day, 0-1439
  km10: number; // tenths of a km, 0-1000
};

const RIDER = /^[A-Za-z0-9]{1,20}$/;
const LINE = /^([A-Za-z0-9]{1,20}),(\d\d):(\d\d),(\d{1,3})\.(\d)$/;

function wholeIn(n: number, lo: number, hi: number): boolean {
  return Number.isInteger(n) && n >= lo && n <= hi;
}

export function encode(trip: Trip): string {
  const { rider, start, km10 } = trip;
  if (typeof rider !== "string" || !RIDER.test(rider)) throw new Error(`bad rider: ${rider}`);
  if (!wholeIn(start, 0, 1439)) throw new Error(`bad start: ${start}`);
  if (!wholeIn(km10, 0, 1000)) throw new Error(`bad km10: ${km10}`);
  const hh = String(Math.floor(start / 60)).padStart(2, "0");
  const mm = String(start % 60).padStart(2, "0");
  return `${rider},${hh}:${mm},${Math.floor(km10 / 10)}.${km10 % 10}`;
}

export function decode(line: string): Trip {
  const m = LINE.exec(line);
  if (!m) throw new Error(`bad line: ${line}`);
  const [, rider, hh, mm, whole, tenth] = m;
  const trip = { rider, start: Number(hh) * 60 + Number(mm), km10: Number(whole) * 10 + Number(tenth) };
  // re-encode so anything encode would not make (24:00, 07:60, 01.5) is rejected
  if (encode(trip) !== line) throw new Error(`bad line: ${line}`);
  return trip;
}
