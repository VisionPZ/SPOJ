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

SAMPLE = "2\n2\n10\n"
LIMIT = 10 ** 12


def largest_odd_divisor(value):
    if value == 0:
        return 0
    while value % 2 == 0:
        value //= 2
    return value


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(1, count + 1):
        lines.append(f"Case {index}: {largest_odd_divisor(int(tokens[index]))}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 1\nCase 2: 5\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([LIMIT] * 5000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT - 1] * 5000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DOL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT - 2]),
    document([2 ** 39]),
    document([1, LIMIT, LIMIT - 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 65))),
    document(list(range(64, 0, -1))),
    document([1024] * 32),
    document([7] * 10 + [14] * 10),
    document([1, LIMIT] * 16),
])
suite.add_many("05_adversarial", [
    document([2 ** exponent for exponent in range(1, 40)]),
    document([2 ** 39, 2 ** 38, 2 ** 37, LIMIT]),
    document([LIMIT - 1, LIMIT - 3, LIMIT - 5]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 100))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(0, 256))
    for index in range(0, len(values), 32):
        yield f"g{index:03d}", document(values[index:index + 32])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_odd_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 10 \n",
    "2\r\n2\r\n10\r\n",
])
suite.add_many("11_state", [
    document([2, 2]),
    document([2, 10, 2]),
    document([10, 2]),
    document([8, 4, 2]),
])
suite.add_many("12_numeric", [
    document([LIMIT, LIMIT - 1]),
    document([2 ** 39, 2 ** 39 - 1, 2 ** 39 + 1]),
    document([LIMIT - 2, LIMIT - 4]),
])
suite.add("13_long_run", "same_value", document([2] * 5000))
suite.add("14_extreme", "alternating_max", document(
    [LIMIT if index % 2 == 0 else LIMIT - 1 for index in range(5000)]))
suite.add("15_envelope", "no_final_newline", "1\n10", raw=True)
suite.add("15_envelope", "tabs", "2\n2\t10\n")
suite.add("15_envelope", "leading_zeros", "1\n000000000010\n")
suite.add("15_envelope", "blank_lines", "1\n\n\n10\n\n")
suite.skip("16_recursion", "the halving loop runs at most 40 times, there is no recursion")
suite.skip("17_memory", "the solution keeps one 64-bit value per case in constant space")
suite.skip("18_precision", "N is at most 10^12, exact in 64-bit integers, so no rounding occurs")
suite.skip("19_collision", "no hashing or key comparison is used, only integer halving")
suite.skip("20_heuristic_trap", "dividing out every factor of two is exact, no heuristic is involved")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
