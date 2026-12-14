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

SAMPLE = "2 5\n5 10\n"
LOW = -100000000
HIGH = 100000000


def pair_sum(first, second):
    if first > second:
        first, second = second, first
    count = second - first + 1
    return (first + second) * count // 2


for first in range(-5, 6):
    for second in range(-5, 6):
        low, high = min(first, second), max(first, second)
        assert pair_sum(first, second) == sum(range(low, high + 1)), (first, second)


def oracle(text):
    tokens = text.split()
    assert len(tokens) % 2 == 0, "each line holds one pair of integers"
    lines = [str(pair_sum(int(tokens[index]), int(tokens[index + 1])))
             for index in range(0, len(tokens), 2)]
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "14\n45\n"


def document(pairs):
    return "".join(f"{first} {second}\n" for first, second in pairs)


generator = random.Random(20261214)
MAX_CASES = [(LOW, HIGH) if index % 2 == 0 else (HIGH, LOW) for index in range(100000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(LOW, LOW)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
EXTREME = [(LOW, LOW), (LOW, HIGH), (HIGH, LOW), (HIGH, HIGH)] * 25000
MAX_EXTREME = document(EXTREME)
MAX_EXTREME_EXPECTED = oracle(MAX_EXTREME)

suite = Suite("PRADIPSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(0, 0)]),
    document([(-1, -1)]),
    document([(1, 2)]),
    document([(-2, -1)]),
    document([(0, 1)]),
])
suite.add_many("03_boundary", [
    document([(HIGH, HIGH)]),
    document([(LOW, LOW)]),
    document([(LOW, HIGH)]),
    document([(HIGH, LOW)]),
    document([(HIGH - 1, HIGH)]),
    document([(LOW, LOW + 1)]),
])
suite.add_many("04_structured", [
    document([(index, 1000) for index in range(0, 1001, 100)]),
    document([(1000 - index, index) for index in range(0, 1001, 100)]),
    document([(7, 7)] * 50),
    document([(index % 5, index % 5) for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([(5, 2)]),
    document([(HIGH - 5, LOW + 5)]),
    document([(index + 10, index) for index in range(100)]),
])


def random_block(rng, count):
    pairs = []
    for _ in range(rng.randint(1, count)):
        first = rng.randint(LOW, HIGH)
        second = rng.randint(LOW, HIGH)
        pairs.append((first, second))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    pairs = [(first, second) for first in range(-3, 4) for second in range(-3, 4)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "alternating_corners", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_magnitude", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  2   5  \n  5   10  \n",
    "2\t5\r\n5\t10\r\n",
    "2 5 5 10\n",
    "\n\n2 5\n\n5 10\n\n",
])
suite.add_many("11_state", [
    document([(1, 2), (1, 2), (1, 2)]),
    document([(5, 3), (3, 5), (5, 3)]),
])
suite.add_many("12_numeric", [
    document([(LOW, HIGH - 1)]),
    document([(HIGH, LOW + 1)]),
    document([(LOW + 1, HIGH)]),
    document([(HIGH, HIGH - 1)]),
    document([(-1, 0)]),
])
suite.add("13_long_run", "repeated_single_pair", document([(1, 1)] * 100000))
suite.add("14_extreme", "all_corners", MAX_EXTREME, expected=MAX_EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "2 5\n5 10", raw=True)
suite.add("15_envelope", "leading_zeros_and_signs", "0002 0005\n+5 -3\n")
suite.skip("16_recursion", "the input is a flat sequence of integer pairs, so there is no recursion to exercise")
suite.skip("17_memory", "each pair needs only two 64-bit integers, so the state is constant")
suite.add("18_precision", "odd_sum_even_count",
          document([(-99999999, 100000000), (99999999, -100000000), (-100000000, 99999999)]))
suite.skip("19_collision", "there is no hashing or keyed container anywhere in the arithmetic")
suite.add("20_heuristic_trap", "reversed_range", document([(10, 1), (-1, -10)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
