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

SAMPLE = "2\n2 4 8\n3 6 7\n"


def formula(a, b, c):
    return c % math.gcd(a, b) == 0


def brute(a, b, c):
    for x in range(-b, b + 1):
        if (c - a * x) % b == 0:
            return True
    return False


for first in range(1, 21):
    for second in range(1, 21):
        for target in range(0, 41):
            assert formula(first, second, target) == brute(first, second, target), (first, second, target)


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in cases)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for index in range(1, count + 1):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        c = int(tokens[position + 2])
        position += 3
        lines.append(f"Case {index}: {'Yes' if formula(a, b, c) else 'No'}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: Yes\nCase 2: No\n"

generator = random.Random(20261213)
MAX_INPUT = document([(generator.randint(1, 1000000), generator.randint(1, 1000000),
                       generator.randint(1, 1000000)) for _ in range(100000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 1, 1)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CEQU", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(2, 2, 1)]),
    document([(1, 1, 2)]),
    document([(2, 3, 1)]),
])
suite.add_many("03_boundary", [
    document([(1000000, 1000000, 1000000)]),
    document([(999983, 1, 1)]),
    document([(1000000, 999999, 1)]),
    document([(4, 6, 2)]),
    document([(4, 6, 1)]),
    document([(1, 1000000, 999999)]),
])
suite.add_many("04_structured", [
    document([(2, 2, 2), (4, 4, 8), (6, 6, 12)]),
    document([(1, 2, 3), (2, 3, 5), (3, 5, 8)]),
    document([(12, 18, 30), (18, 12, 30), (30, 12, 18)]),
    document([(7, 7, 7), (7, 7, 8), (7, 7, 14)]),
])
suite.add_many("05_adversarial", [
    document([(500000, 500000, 1)]),
    document([(999983, 999979, 1)]),
    document([(2, 1000000, 1)]),
    document([(500000, 250000, 125000)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000000), rng.randint(1, 1000000), rng.randint(1, 1000000))
     for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b, c) for a in range(1, 11) for b in range(1, 11) for c in range(1, 21)]
    for index in range(0, len(cases), 200):
        yield f"g{index:03d}", document(cases[index:index + 200])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 4 8 \n 3  6  7 \n",
    "2\r\n2 4 8\r\n3 6 7\r\n",
    "2\n2\t4\t8\n3\t6\t7\n",
])
suite.add_many("11_state", [
    document([(4, 8, 16), (4, 8, 16)]),
    document([(4, 8, 16), (6, 12, 14)]),
    document([(6, 12, 14), (4, 8, 16)]),
])
suite.add_many("12_numeric", [
    document([(999999, 999999, 999999)]),
    document([(1000000, 999998, 1000000)]),
    document([(999983, 999979, 999983)]),
])
suite.add("13_long_run", "small_many", document(
    [(generator.randint(1, 2), generator.randint(1, 2), generator.randint(1, 2))
     for _ in range(100000)]))
suite.add("14_extreme", "max_values_many", document(
    [(1000000, 999998, 1000000)] * 100000))
suite.add("15_envelope", "no_final_newline", "1\n2 4 8", raw=True)
suite.add("15_envelope", "blank_lines", "2\n\n2 4 8\n\n3 6 7\n\n")
suite.add("15_envelope", "trailing_spaces", "2\n2 4 8   \n3 6 7   \n")
suite.skip("16_recursion", "the gcd is an iterative loop, with no recursion at all")
suite.skip("17_memory", "only a few integers are live at any time, so nothing is allocated")
suite.skip("18_precision", "all values are integers below 10^6, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the divisibility test is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
