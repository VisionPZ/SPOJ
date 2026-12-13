#!/usr/bin/env python3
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

GRAVITY = 9.8
SAMPLE = "1 0\n10 0\n100 0\n1000 0\n-1 -1\n"


def radius(speed, height):
    return (speed / GRAVITY) * math.sqrt(speed * speed + 2.0 * GRAVITY * height)


def reach(speed, height, vertical):
    horizontal = math.sqrt(speed * speed - vertical * vertical)
    return horizontal * (vertical + math.sqrt(vertical * vertical + 2.0 * GRAVITY * height)) / GRAVITY


def scanned_best(speed, height):
    low = -float(speed)
    high = float(speed)
    for _ in range(200):
        first = low + (high - low) / 3.0
        second = high - (high - low) / 3.0
        if reach(speed, height, first) < reach(speed, height, second):
            low = first
        else:
            high = second
    return reach(speed, height, (low + high) / 2.0)


for trial in range(200):
    generator = random.Random(9100 + trial)
    speed = generator.randint(0, 1000)
    height = generator.randint(0, 1000)
    closed = radius(speed, height)
    assert abs(scanned_best(speed, height) - closed) <= 1e-6 * max(1.0, closed), (speed, height)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(0, len(tokens) - 1, 2):
        speed = int(tokens[index])
        height = int(tokens[index + 1])
        if speed == -1 and height == -1:
            break
        lines.append(f"{radius(speed, height):.6f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0.102041\n10.204082\n1020.408163\n102040.816327\n"


def document(cases):
    return "".join(f"{speed} {height}\n" for speed, height in cases) + "-1 -1\n"


generator = random.Random(20261213)
MAX_CASES = [(1000, 1000)] * 100000
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = "".join("1000\t1000\n" for _ in MAX_CASES) + "-1 -1\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FTHEELF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(1, 0)]),
    document([(0, 1)]),
    document([(1, 1)]),
])
suite.add_many("03_boundary", [
    document([(1000, 0)]),
    document([(0, 1000)]),
    document([(1000, 1000)]),
    document([(999, 1000)]),
    document([(1000, 999)]),
])
suite.add_many("04_structured", [
    document([(value, 0) for value in range(0, 1001, 10)]),
    document([(value, 0) for value in range(1000, -1, -10)]),
    document([(500, value) for value in range(0, 1001, 10)]),
    document([(500, 500)] * 50),
])
suite.add_many("05_adversarial", [
    document([(0, 1000), (1, 1000), (2, 1000), (3, 1000)]),
    document([(1000, 0), (0, 1000)]),
    document([(1, 999), (999, 1)]),
    document([(7, 0)]),
    document([(14, 0)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(0, 1000), rng.randint(0, 1000)) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(speed, height) for speed in range(10) for height in range(10)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "tabbed_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  0 \n 10 0 \n-1 -1 \n",
    "1 0\n\n10 0\n-1 -1\n",
    "1 0\n10 0\n-1 -1",
])
suite.add_many("11_state", [
    document([(1, 2), (1, 2)]),
    document([(1, 2), (2, 1)]),
    document([(1000, 1000), (0, 0), (1000, 1000)]),
])
suite.add("12_numeric", "largest_values", document([(1000, 1000), (1000, 0), (0, 1000), (0, 0)]))
suite.add("13_long_run", "long_run", document([(999, 1000)] * 100000))
suite.add("14_extreme", "combined_maxima", document([(1000, 1000)] * 1000 + [(0, 0)] * 1000))
suite.add("15_envelope", "no_final_newline", "1 0\n10 0\n-1 -1", raw=True)
suite.add("15_envelope", "tabs", "2 3\n4\t5\n-1 -1\n")
suite.add("15_envelope", "crlf", "1 1\r\n-1 -1\r\n")
suite.add("15_envelope", "trailing_spaces", " 100 200 \n-1 -1 \n")
suite.add("18_precision", "exact_values", document([(7, 0), (14, 0), (21, 0), (49, 0), (70, 0)]))
suite.add("20_heuristic_trap", "high_tower", document([(10, 1000), (100, 1000), (1000, 1000), (50, 500)]))
suite.skip("16_recursion", "the solution is a closed-form loop with no recursion or chain")
suite.skip("17_memory", "only two integers and one double are stored at any time")
suite.skip("19_collision", "no hashing, indexing or keyed structure is used anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
