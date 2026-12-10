"""Seeded-bug runner. Run from the capstone folder:

    python/.venv/Scripts/python.exe seeded/run_seeded.py

Puts one bug at a time into a COPY of each tripline file (originals are never touched),
runs the checks against it, and saves every raw output to seeded/output/.
Checks per language: type check, hand-checked examples, round-trip property, reject tests.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "seeded" / "output"
PY_DIR, TS_DIR = ROOT / "python", ROOT / "ts"
MYPY = ROOT.parent / "reading" / ".venv" / "Scripts" / "python.exe"  # has the pinned mypy 2.4.1
PY = PY_DIR / ".venv" / "Scripts" / "python.exe"

# id, what the bug is, (python old, python new), (ts old, ts new)
BUGS = [
    ("B1", "minutes off by one (% 60 -> % 59)",
     ("start % 60", "start % 59"), ("start % 60", "start % 59")),
    ("B2", "hours lose the leading zero",
     ("{start // 60:02d}", "{start // 60}"),
     ('String(Math.floor(start / 60)).padStart(2, "0")', "String(Math.floor(start / 60))")),
    ("B3", "km written through a float (x/10 with one decimal)",
     ("{km10 // 10}.{km10 % 10}", "{km10 / 10:.1f}"),
     ("${Math.floor(km10 / 10)}.${km10 % 10}", "${(km10 / 10).toFixed(1)}")),
    ("B4", "last minute of the day rejected (1439 -> 1438)",
     ("<= 1439", "<= 1438"), ("wholeIn(start, 0, 1439)", "wholeIn(start, 0, 1438)")),
    ("B5", "encode accepts a 21-char rider",
     ('RIDER = re.compile(r"[A-Za-z0-9]{1,20}")', 'RIDER = re.compile(r"[A-Za-z0-9]{1,21}")'),
     ("const RIDER = /^[A-Za-z0-9]{1,20}$/;", "const RIDER = /^[A-Za-z0-9]{1,21}$/;")),
    ("B6", "decode no longer re-encodes to reject 24:00 and friends",
     ('    if encode(trip) != line:\n        raise ValueError(f"bad line: {line!r}")\n', ""),
     ("  if (encode(trip) !== line) throw new Error(`bad line: ${line}`);\n", "")),
    ("B7", "type slip: number mixed with a string",
     ("{km10 % 10}", "{km10 % '10'}"), ("${km10 % 10}", '${km10 % "10"}')),
]


def run(cmd, cwd, log):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=isinstance(cmd, str))
    log.write_text(f"$ {cmd if isinstance(cmd, str) else ' '.join(map(str, cmd))}\n(exit {p.returncode})\n{p.stdout}{p.stderr}", encoding="utf-8")
    return p.returncode


def mutate(src, old, new, label):
    n = src.count(old)
    if n != 1:
        sys.exit(f"{label}: expected the bug target exactly once, found {n}")
    return src.replace(old, new)


def verdict(code):
    return "caught" if code else "passed"


def clear_copies():
    # removes the bug copies, also ones left behind by a run that got stopped
    shutil.rmtree(PY_DIR / "_mut", ignore_errors=True)
    shutil.rmtree(TS_DIR / "_mut", ignore_errors=True)


def main():
    clear_copies()
    try:
        run_all()
    finally:
        clear_copies()


def run_all():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    py_src = (PY_DIR / "tripline.py").read_text(encoding="utf-8")
    ts_src = (TS_DIR / "tripline.ts").read_text(encoding="utf-8")
    cases = [("clean", "no bug (control)", None, None)] + [(b[0], b[1], b[2], b[3]) for b in BUGS]

    for bid, what, pyfix, tsfix in cases:
        row = {"id": bid, "what": what}

        # python copy lives under python/_mut so the same folder rules apply
        d = PY_DIR / "_mut" / bid
        d.mkdir(parents=True, exist_ok=True)
        (d / "tripline.py").write_text(mutate(py_src, *pyfix, f"{bid} py") if pyfix else py_src, encoding="utf-8")
        shutil.copy(PY_DIR / "test_tripline.py", d / "test_tripline.py")
        base = ["-m", "pytest", "-q", "-p", "no:cacheprovider", "--hypothesis-seed=0"]
        row["py_type"] = verdict(run([MYPY, "-m", "mypy", "--strict", "tripline.py"], d, OUT / f"{bid}_py_mypy.txt"))
        row["py_examples"] = verdict(run([PY, *base, "-k", "examples"], d, OUT / f"{bid}_py_examples.txt"))
        row["py_property"] = verdict(run([PY, *base, "-k", "round_trip"], d, OUT / f"{bid}_py_property.txt"))
        row["py_reject"] = verdict(run([PY, *base, "-k", "rejects"], d, OUT / f"{bid}_py_reject.txt"))

        d = TS_DIR / "_mut" / bid
        d.mkdir(parents=True, exist_ok=True)
        (d / "tripline.ts").write_text(mutate(ts_src, *tsfix, f"{bid} ts") if tsfix else ts_src, encoding="utf-8")
        shutil.copy(TS_DIR / "tripline.test.ts", d / "tripline.test.ts")
        shutil.copy(TS_DIR / "tsconfig.json", d / "tsconfig.json")
        row["ts_type"] = verdict(run("npx tsc -p tsconfig.json", d, OUT / f"{bid}_ts_tsc.txt"))
        row["ts_examples"] = verdict(run("node --test --test-name-pattern=examples tripline.test.ts", d, OUT / f"{bid}_ts_examples.txt"))
        row["ts_property"] = verdict(run('node --test --test-name-pattern="round trip" tripline.test.ts', d, OUT / f"{bid}_ts_property.txt"))
        row["ts_reject"] = verdict(run('node --test --test-name-pattern=rejects tripline.test.ts', d, OUT / f"{bid}_ts_reject.txt"))
        rows.append(row)

    cols = ["py_type", "py_examples", "py_property", "py_reject", "ts_type", "ts_examples", "ts_property", "ts_reject"]
    lines = ["id    " + "  ".join(f"{c:<11}" for c in cols) + "  bug"]
    for r in rows:
        lines.append(f"{r['id']:<5} " + "  ".join(f"{r[c]:<11}" for c in cols) + f"  {r['what']}")
    table = "\n".join(lines)
    (OUT / "SUMMARY.txt").write_text(table + "\n", encoding="utf-8")
    print(table)


main()
