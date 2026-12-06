#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_BASE = 100


def solve_brute(limit):
    results = []
    cubes = [value * value * value for value in range(limit + 1)]
    for a in range(2, limit + 1):
        a3 = cubes[a]
        for b in range(2, a):
            b3 = cubes[b]
            if b3 >= a3:
                break
            for c in range(b, a):
                c3 = cubes[c]
                if b3 + c3 >= a3:
                    break
                for d in range(c, a):
                    d3 = cubes[d]
                    total = b3 + c3 + d3
                    if total > a3:
                        break
                    if total == a3:
                        results.append((a, b, c, d))
    return results


FOUND = solve_brute(MAX_BASE)
LISTING = "".join(
    f"Cube = {a}, Triple = ({b},{c},{d})\n" for a, b, c, d in FOUND)
STATEMENT_SAMPLE = """Cube = 6, Triple = (3,4,5)
Cube = 12, Triple = (6,8,10)
Cube = 18, Triple = (2,12,16)
Cube = 18, Triple = (9,12,15)
Cube = 19, Triple = (3,10,18)
Cube = 20, Triple = (7,14,17)
Cube = 24, Triple = (12,16,20)""".splitlines()

assert LISTING.splitlines()[:7] == STATEMENT_SAMPLE
assert len(FOUND) == 81 and FOUND[-1] == (100, 35, 70, 85)
assert all(a ** 3 == b ** 3 + c ** 3 + d ** 3 and 1 < b <= c <= d
           for a, b, c, d in FOUND)
assert FOUND == sorted(FOUND)


def oracle(stdin_text):
    return LISTING


def random_stray(rng, count):
    pieces = []
    for _ in range(count):
        kind = rng.randrange(3)
        if kind == 0:
            pieces.append(str(rng.randint(-1000000, 2147483647)))
        elif kind == 1:
            alphabet = "0123456789abcdefXYZ \t\r"
            pieces.append("".join(rng.choice(alphabet)
                                  for _ in range(rng.randint(1, 24))))
        else:
            pieces.append(str(rng.randint(0, 10 ** 12)))
    return "\n".join(pieces) + "\n"


def byte_rows():
    for block in range(2):
        values = [chr(code) for code in range(block * 64, block * 64 + 64)]
        yield f"b{block}", "".join(value + "\n" for value in values)


suite = Suite("CUBES", oracle, ROOT)
suite.sample("")
suite.add_many("02_tiny", [
    "\n",
    " \n",
    "\t\t\n",
])
suite.add_many("03_boundary", [
    "2\n",
    "5\n",
    "6\n",
    "100\n",
    "101\n",
    "1000\n",
])
suite.add_many("04_structured", [
    "Cube = 6, Triple = (3,4,5)\n",
    "Cube = 6, Triple = (3,4,5)\nCube = 12, Triple = (6,8,10)\n",
    "6 3 4 5\n12 6 8 10\n18 2 12 16\n",
    "100 35 70 85\n6 3 4 5\n",
    "6 6 6 6\n",
])
suite.add_many("05_adversarial", [
    "  \n",
    "1000000\n",
    "2147483647\n",
])
suite.random_cases(random_stray, seeds=16, per_seed=40)
suite.exhaustive_cases(byte_rows)
suite.add("08_max_input", "padding", " \t\r\n" * 1024)
suite.add("09_max_output", "listing", "100\n\n")
suite.add_many("10_format", [
    "\r\n",
    "100\r\n",
    "   100   \n",
    "\n\n\n",
    "100 100 100\n",
])
suite.add_many("11_state", [
    "100\n" * 8,
    "6 12 18\n" * 10,
    "\n" * 5 + "100\n",
])
suite.add_many("12_numeric", [
    "2147483647\n-2147483648\n",
    "9223372036854775807\n-9223372036854775808\n",
    "18446744073709551616\n",
    "0\n-1\n",
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
