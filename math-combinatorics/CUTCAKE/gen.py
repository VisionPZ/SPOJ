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

SAMPLE = "2\n1\n2\n"
MAX_N = 10 ** 11


def cuts(n):
    low, high = 0, 2000000
    while low < high:
        mid = (low + high) // 2
        if mid * (mid + 1) // 2 + 1 >= n:
            high = mid
        else:
            low = mid + 1
    return low


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    return "\n".join(str(cuts(int(tokens[1 + index]))) for index in range(count)) + "\n"


assert oracle(SAMPLE) == "0\n1\n"

MAX_INPUT = document([MAX_N] * 999 + [MAX_N - 1])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_N] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CUTCAKE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([1, MAX_N]),
    document([MAX_N, 1]),
    document([MAX_N]),
    document([MAX_N - 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document(list(range(10, 0, -1))),
    document([7] * 10),
    document([1, MAX_N, 2, MAX_N - 1, 3, MAX_N - 2]),
    document([5] * 999),
])
thresholds = []
for c in (1, 2, 3, 10, 100, 1000, 10000, 100000):
    pieces = c * (c + 1) // 2 + 1
    thresholds.extend([pieces - 1, pieces, pieces + 1])
suite.add("05_adversarial", "triangular_thresholds", document(thresholds))
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_N) for _ in range(rng.randint(1, 100))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 61))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_max_guests", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "1\r\n5\r\n",
    "1\n5 \n",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([5, 3, 5]),
    document([MAX_N, MAX_N, MAX_N]),
])
suite.add_many("12_numeric", [
    document([MAX_N, MAX_N - 1, MAX_N - 2]),
    document([MAX_N - 2, MAX_N - 1, MAX_N]),
])
suite.add("13_long_run", "thousand_repeated", document([123456789] * 1000))
suite.add("14_extreme", "max_then_min", document([MAX_N] * 500 + [1] * 500))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add_many("15_envelope", [
    "1\n\t5\t\n",
    "1\n000000000005\n",
])
precision = []
for c in (447212, 447213):
    pieces = c * (c + 1) // 2 + 1
    precision.extend([value for value in (pieces - 1, pieces, pieces + 1) if 1 <= value <= MAX_N])
suite.add("18_precision", "near_max_threshold", document(precision))
suite.skip("16_recursion", "the answer is a closed-form binary search with no recursion")
suite.skip("17_memory", "only a handful of 64-bit integers are live at any moment")
suite.skip("19_collision", "no hashing or keyed container is used in this arithmetic")
suite.skip("20_heuristic_trap", "the piece count is monotone in the cut count, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
