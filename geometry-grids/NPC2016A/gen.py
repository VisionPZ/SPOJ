#!/usr/bin/env python3
import itertools
import math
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

SAMPLE = "6 4 10\n"


def formula(x, y, n):
    return 2.0 * math.sqrt(2.0) * n


def oracle(text):
    tokens = text.split()
    assert len(tokens) == 3, tokens
    x, y, n = (int(token) for token in tokens)
    return f"{formula(x, y, n):.6f}\n"


def document(x, y, n):
    return f"{x} {y} {n}\n"


def folded_hits(x, y, qx, qy, n):
    hit = set()
    if x == 0:
        hit.add("L")
    if x == n:
        hit.add("R")
    if y == 0:
        hit.add("B")
    if y == n:
        hit.add("T")
    for start, end, even, odd in ((x, qx, "L", "R"), (y, qy, "B", "T")):
        low, high = min(start, end), max(start, end)
        k = math.floor(low / n) - 1
        while k * n <= high:
            value = k * n
            if low < value < high:
                hit.add(even if k % 2 == 0 else odd)
            k += 1
    return len(hit) == 4


def unfolded_min(x, y, n, max_length=6):
    best = math.inf
    for length in range(4, max_length + 1):
        for word in itertools.product("LRTB", repeat=length):
            if set(word) != {"L", "R", "T", "B"}:
                continue
            px, py = x, y
            for side in word:
                if side == "L":
                    px = -px
                elif side == "R":
                    px = 2 * n - px
                elif side == "B":
                    py = -py
                else:
                    py = 2 * n - py
            distance = math.hypot(px - x, py - y)
            if distance < best and folded_hits(x, y, px, py, n):
                best = distance
    return best


for trial in range(50):
    generator = random.Random(1200 + trial)
    n = generator.randint(1, 8)
    x = generator.randint(0, n)
    y = generator.randint(0, n)
    assert abs(unfolded_min(x, y, n) - formula(x, y, n)) < 1e-9, (x, y, n)


assert oracle(SAMPLE) == "28.284271\n"

MAX_INPUT = document(1000000, 1000000, 1000000)
MAX_OUTPUT_EXPECTED = oracle(document(0, 0, 1000000))

suite = Suite("NPC2016A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(0, 0, 1),
    document(1, 0, 1),
    document(0, 1, 1),
    document(1, 1, 1),
])
suite.add_many("03_boundary", [
    document(0, 0, 3),
    document(1, 1, 3),
    document(3, 3, 3),
    document(0, 3, 3),
    document(3, 0, 3),
])
suite.add_many("04_structured", [
    document(500000, 500000, 1000000),
    document(0, 500000, 1000000),
    document(1000000, 500000, 1000000),
    document(500000, 0, 1000000),
    document(500000, 1000000, 1000000),
])
suite.add_many("05_adversarial", [
    document(999999, 999999, 1000000),
    document(1, 999999, 1000000),
    document(999999, 1, 1000000),
])


def random_document(rng, count):
    n = rng.randint(1, 1000000)
    return document(rng.randint(0, n), rng.randint(0, n), n)


suite.random_cases(random_document, seeds=32, per_seed=1)


def exhaustive_blocks():
    for x in range(0, 3):
        for y in range(0, 3):
            yield f"g{x}{y}", document(x, y, 2)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_document", MAX_INPUT)
suite.add("09_max_output", "max_value", document(0, 0, 1000000))
suite.add_many("10_format", [
    " 6  4   10 \n",
    "6\r\n4\r\n10\r\n",
])
suite.add_many("11_state", [
    document(4, 6, 10),
    document(10, 4, 6),
])
suite.add("12_numeric", "max_n_zero_coords", document(1000000, 0, 1000000))
suite.add("13_long_run", "half_offset", document(999999, 500000, 1000000))
suite.add("14_extreme", "combined_maxima", document(1000000, 1000000, 999999))
suite.add("15_envelope", "no_final_newline", "6 4 10", raw=True)
suite.add_many("15_envelope", [
    "006 004 010\n",
    "6\t4\t10\n",
    "6 4 10   \n",
])
suite.skip("16_recursion", "there is no recursion in this closed-form geometry answer")
suite.skip("17_memory", "the input is three integers and the program keeps three scalars")
suite.add_many("18_precision", [
    document(123456, 0, 123456),
    document(999983, 1, 999983),
])
suite.skip("19_collision", "nothing is hashed; the answer is a single real number")
suite.add("20_heuristic_trap", "corner_is_not_shorter", document(0, 1000000, 1000000))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
