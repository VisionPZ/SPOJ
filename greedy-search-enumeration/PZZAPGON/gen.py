#!/usr/bin/env python3
import math
import random
import re
import sys
from decimal import Decimal, ROUND_CEILING, getcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

DIRECTIONS = "NSEW"
TOKEN = re.compile(r"([0-9]+)([NSEW])")
getcontext().prec = 50


def displacement(text):
    lines = text.splitlines()
    count = int(lines[0].strip())
    north_south = 0
    east_west = 0
    for line in lines[1:1 + count]:
        for digits, letter in TOKEN.findall(line):
            steps = int(digits)
            if letter == "N":
                north_south += steps
            elif letter == "S":
                north_south -= steps
            elif letter == "E":
                east_west += steps
            else:
                east_west -= steps
    return north_south, east_west


def oracle(text):
    north_south, east_west = displacement(text)
    squared = north_south * north_south + east_west * east_west
    if squared == 0:
        return "0\n"
    root = int(Decimal(squared).sqrt().to_integral_value(rounding=ROUND_CEILING))
    return str(root) + "\n"


def walk_distance(text):
    lines = text.splitlines()
    count = int(lines[0].strip())
    north_south = 0
    east_west = 0
    for line in lines[1:1 + count]:
        for digits, letter in TOKEN.findall(line):
            for _ in range(int(digits)):
                if letter == "N":
                    north_south += 1
                elif letter == "S":
                    north_south -= 1
                elif letter == "E":
                    east_west += 1
                else:
                    east_west -= 1
    squared = north_south * north_south + east_west * east_west
    return str(math.isqrt(squared) + (1 if math.isqrt(squared) ** 2 < squared else 0)) + "\n"


def case(lines):
    return str(len(lines)) + "\n" + "\n".join(lines) + "\n"


def token(rng, low=0, high=999999):
    return f"{rng.randint(low, high)}{rng.choice(DIRECTIONS)}"


def random_case(rng, line_count):
    lines = []
    for _ in range(line_count):
        tokens = [token(rng) for _ in range(rng.randint(1, 4))]
        lines.append(" ".join(tokens))
    return case(lines)


def exhaustive_cases():
    tokens = ["1N", "2S", "3E", "4W"]
    for first in tokens:
        for second in tokens:
            for third in tokens:
                yield f"{first}_{second}_{third}", case([" ".join((first, second, third))])


SAMPLE = """3
4W 4N
3E 5S
2W 4N
"""
SAMPLE_OUT = "5\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2N 4W 3S 2E\n") == "3\n"
assert oracle("3\n1E\n1N 1N\n1E 1E\n") == "4\n"
assert oracle("0\n") == "0\n"
for walk_case in (SAMPLE, "1\n2N 4W 3S 2E\n", "3\n1E\n1N 1N\n1E 1E\n", "1\n0N 5S 5N\n"):
    assert walk_distance(walk_case) == oracle(walk_case)


suite = Suite("PZZAPGON", oracle, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case(["0N"]),
    case(["1N"]),
    case(["1N 1S"]),
    case(["1E 1W"]),
    case(["1N 1E"]),
    case(["3E 4N"]),
    case(["1N", "1S"]),
    case(["0N", "0E", "0S", "0W"]),
])
suite.add_many("03_boundary", [
    case(["2147483647E"]),
    case(["2147483647N 2147483647E"]),
    case(["0N"] * 99),
    case(["1E"] * 99),
    case([" ".join(["1N"] * 99)]),
    case(["1N"] * 98 + ["0E"]),
])
suite.add_many("04_structured", [
    case(["1N"] * 50),
    case(["1S"] * 50),
    case(["1E 1N", "1W 1S"] * 25),
    case(["1N 1E 1S 1W"] * 40),
    case(["9N"] * 30 + ["1S"] * 30 + ["0E"] * 39),
    case(["3E", "4N", "3W", "4S"] * 20),
    case(["2N", "2N", "2S", "2S", "2E", "2W"] * 10),
])
suite.add_many("05_adversarial", [
    case(["1E 1E 1E"]),
    case(["1E", "1N 1N", "1E 1E"]),
    case(["2N 4W 3S 2E"]),
    case(["1N", "1E 1E 1E 1E 1E", "1S", "1N 1N", "1W"]),
    case(["4W", "4N 3E 5S", "2W 4N"]),
    case(["1E 1E 1E 1E 1E 1E 1E 1E 1E"]),
])
suite.random_cases(lambda rng, count: random_case(rng, min(count, 99)), seeds=16, per_seed=50)
suite.exhaustive_cases(exhaustive_cases)
max_input_rng = random.Random(20261203)
suite.add("08_max_input", "lines", case([
    " ".join(token(max_input_rng, 100000, 999999) for _ in range(10)) for _ in range(99)
]))
suite.add("09_max_output", "wide", case(["2147483647E 2147483647N"]))
suite.add_many("10_format", [
    "3\r\n4W 4N\r\n3E 5S\r\n2W 4N\r\n",
    "1\n2N   4W 3S 2E  \n",
    "2\n1E    1N\n1E 1N 1E 1N\n",
])
suite.add_many("11_state", [
    case(["4W 4N"] * 99),
    case(["1E 2N"] * 50 + ["3W 4S"] * 49),
    case(["1N 1E 1S 1W", "2N 2E 2S 2W"] * 30),
])
suite.add_many("12_numeric", [
    case(["2147483647N", "2147483647E"]),
    case(["2147483647N", "2147483647S", "2147483647E", "2147483647W"]),
    case(["2147483647N", "2147483647N"]),
    case(["1000000S 1000000W"]),
    case(["1E 1N", "2E 2N", "3E 3N"]),
    case(["1N", "2147483647E", "1S"]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
