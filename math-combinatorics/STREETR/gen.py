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

SAMPLE = "4\n1\n3\n7\n13\n"


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    return sorted(int(tokens[index + 1]) for index in range(count))


def oracle(text):
    positions = parse(text)
    spacing = 0
    for index in range(1, len(positions)):
        spacing = math.gcd(spacing, positions[index] - positions[index - 1])
    return f"{sum((positions[index] - positions[index - 1]) // spacing - 1 for index in range(1, len(positions)))}\n"


assert oracle(SAMPLE) == "3\n"


def brute(positions):
    gaps = [positions[index] - positions[index - 1] for index in range(1, len(positions))]
    spacing = 1
    for candidate in range(1, min(gaps) + 1):
        if all(gap % candidate == 0 for gap in gaps):
            spacing = candidate
    return sum(gap // spacing - 1 for gap in gaps)


for trial in range(150):
    generator = random.Random(2900 + trial)
    positions = sorted(generator.sample(range(1, 60), generator.randint(3, 8)))
    text = f"{len(positions)}\n" + "".join(f"{value}\n" for value in positions)
    assert int(oracle(text)) == brute(positions), positions


def document(positions):
    return f"{len(positions)}\n" + "".join(f"{value}\n" for value in positions)


generator = random.Random(20261210)
MAX_POSITIONS = sorted(generator.sample(range(1, 1000000001), 100000))
MAX_INPUT = document(MAX_POSITIONS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1 + index * 10000 for index in range(100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("STREETR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1, 2, 3]),
    document([1, 3, 5]),
    document([1, 2, 4]),
    document([1, 1000000000 // 3, 2 * 1000000000 // 3]),
])
suite.add_many("03_boundary", [
    document([1, 999999999, 1000000000]),
    document([1, 2, 1000000000]),
    document(list(range(1, 101))),
])
suite.add_many("04_structured", [
    document([index * 2 for index in range(1, 101)]),
    document([index * 2 + 1 for index in range(0, 101)]),
    document([1] + [1 + index * 6 for index in range(1, 100)]),
])
suite.add_many("05_adversarial", [
    document([1, 1000000000]),
    document([1, 3, 1000000000]),
])

random_cases = []


def random_block(rng, count):
    positions = sorted(rng.sample(range(1, 1000000001), rng.randint(3, 30)))
    return document(positions)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(1, 5):
        for second in range(first + 1, first + 5):
            for third in range(second + 1, second + 5):
                cases.append([first + 10, second + 10, third + 10])
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_trees", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "regular_spacing", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 1 \n 3 \n 7 \n 13 \n",
    "4\r\n1\r\n3\r\n7\r\n13\r\n",
])
suite.add("12_numeric", "largest_coordinate", document([1, 500000000, 1000000000]))
suite.add("13_long_run", "many_trees", document([index * 10 + 1 for index in range(100000)]))
suite.add("14_extreme", "combined_maxima", document([1 + index * 10000000 for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "3\n1\n3\n5", raw=True)
suite.add("15_envelope", "tabs", "3\t1\t3\t5\n")
suite.skip("11_state", "one run per input with fresh arrays")
suite.skip("16_recursion", "the gcd loop is iterative")
suite.skip("17_memory", "an array of a hundred thousand coordinates")
suite.skip("18_precision", "coordinates below 10^9 are exact in 64-bit integers")
suite.skip("19_collision", "coordinates are sorted directly, never hashed")
suite.skip("20_heuristic_trap", "the gcd spacing is optimal, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
