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

LIMIT = 10000
HARMONIC = [0.0]
for value in range(1, LIMIT + 1):
    HARMONIC.append(HARMONIC[-1] + 1.0 / value)


def replacement_count(order):
    leader = order[0]
    count = 0
    for value in order[1:]:
        if value > leader:
            leader = value
            count += 1
    return count


for size in range(1, 7):
    total = sum(replacement_count(order)
                for order in itertools.permutations(range(size)))
    average = total / math.factorial(size)
    assert abs(average - (HARMONIC[size] - 1.0)) < 1e-12, size


def oracle(text):
    lines = []
    for token in text.split():
        knights = int(token)
        if knights == 0:
            break
        lines.append(
            f"With {knights} competitors, a Jedi Knight will be replaced "
            f"approximately {HARMONIC[knights] - 1.0:.2f} times.")
        lines.append("")
    return "\n".join(lines) + "\n" if lines else ""


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


SAMPLE = "3\n1000\n0\n"
assert oracle(SAMPLE) == (
    "With 3 competitors, a Jedi Knight will be replaced approximately 0.83 times.\n\n"
    "With 1000 competitors, a Jedi Knight will be replaced approximately 6.49 times.\n\n")

MAX_VALUES = [10000] * 20000
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
OUTPUT_VALUES = [9999] * 20000
MAX_OUTPUT = document(OUTPUT_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("KNIGHTSR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    "1\n0\n",
    "2\n0\n",
    "1\n2\n1\n0\n",
])
suite.add_many("03_boundary", [
    document([10000]),
    document([9999]),
    document([10000, 9999, 10000]),
    document([10000, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([500] * 50),
    document([7, 7, 7, 1, 7, 7]),
    document([1, 10000] * 50),
])
suite.add_many("05_adversarial", [
    document(list(range(10000, 0, -1))),
    document([10000, 9999, 1, 9998, 2]),
    document([1, 10000] * 100),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 10000) for _ in range(rng.randint(5, 40))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = list(range(1, 21))
    for index in range(0, len(singles), 5):
        yield f"single{index:02d}", document(singles[index:index + 5])
    pairs = [(a, b) for a in range(1, 6) for b in range(1, 6)]
    for index in range(0, len(pairs), 5):
        flat = [value for pair in pairs[index:index + 5] for value in pair]
        yield f"pair{index:02d}", document(flat)
    triples = [(a, b, c) for a in range(1, 4) for b in range(1, 4)
               for c in range(1, 4)]
    for index in range(0, len(triples), 9):
        flat = [value for triple in triples[index:index + 9] for value in triple]
        yield f"triple{index:02d}", document(flat)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_max", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_thousand_near_max", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1000 \n 0 \n",
    "3\r\n1000\r\n0\r\n",
    "3\n\n1000\n\n0\n",
    "3\t1000\t0\t\n",
])
suite.add_many("11_state", [
    document([10000, 1, 10000, 1, 10000]),
    document([1, 2, 3, 2, 1]),
    document([500, 500, 500]),
])
suite.add_many("12_numeric", [
    document([10000, 9999, 9998]),
    document([1, 2, 3]),
    document([9999] * 3 + [10000] * 3),
])
suite.add("13_long_run", "max_value_five_thousand_times",
          document([10000] * 5000))
suite.add("14_extreme", "combined_maxima",
          document([10000, 1] * 5000 + [9999]))
suite.add("15_envelope", "no_final_newline", "3\n1000\n0", raw=True)
suite.add_many("15_envelope", [
    "0003\n01000\n000\n",
    "\t3\t1000\t0\t\n",
    " 3 \r\n 1000 \r\n 0 \r\n",
])
suite.add_many("18_precision", [
    document([5697, 8248, 6488, 9974, 2054]),
    document(list(range(1, 10001))),
])
suite.skip("16_recursion",
           "the whole computation is a flat harmonic prefix sum with no recursion")
suite.skip("17_memory",
           "one 10001-entry double table is the entire state")
suite.skip("19_collision",
           "the algorithm uses no hashing or keyed lookup at all")
suite.skip("20_heuristic_trap",
           "the expectation is a closed formula, so there is no greedy decision")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
