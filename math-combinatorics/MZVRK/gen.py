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

SAMPLE = "176 177\n"
LIMIT = 10 ** 15


def whirligig_sum(limit):
    total = 0
    bit = 1
    while bit <= limit:
        total += bit * (limit // bit - limit // (bit * 2))
        bit *= 2
    return total


def brute(first, last):
    return sum(value & -value for value in range(first, last + 1))


for first in range(1, 60):
    for last in range(first, 60):
        assert whirligig_sum(last) - whirligig_sum(first - 1) == brute(first, last)


def oracle(text):
    first, last = map(int, text.split())
    return f"{whirligig_sum(last) - whirligig_sum(first - 1)}\n"


assert oracle(SAMPLE) == "17\n"


def document(first, last):
    return f"{first} {last}\n"


MAX_INPUT = document(LIMIT, LIMIT)
MAX_OUTPUT_INPUT = document(1, LIMIT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("MZVRK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, 1),
    document(1, 2),
    document(2, 2),
    document(3, 4),
])
suite.add_many("03_boundary", [
    document(1, 3),
    document(2, 3),
    document(LIMIT - 1, LIMIT),
    document(1, 2 ** 49),
])
suite.add_many("04_structured", [
    document(2 ** 20, 2 ** 21 - 1),
    document(2 ** 21 - 1, 2 ** 21),
    document(3 * 2 ** 30, 5 * 2 ** 30),
    document(LIMIT // 2, LIMIT // 2 + 1),
])
suite.add_many("05_adversarial", [
    document(2 ** 49, 2 ** 49),
    document(2 ** 49 - 1, 2 ** 49),
    document(2 ** 49 + 1, 2 ** 49 + 2),
])
suite.add_many("10_format", [
    "  5   9  \n",
    "5\r\n9\r\n",
    "25 28\n",
])
suite.add_many("12_numeric", [
    document(2 ** 53, 2 ** 53 + 1),
    document(LIMIT - 2, LIMIT),
])
suite.add("13_long_run", "longest_range", document(2, LIMIT))
suite.add("14_extreme", "combined_maxima", document(999999999999990, LIMIT))
suite.add("15_envelope", "no_final_newline", "5 9", raw=True)
suite.add("15_envelope", "tabs", "5\t9\n")
suite.add("15_envelope", "leading_zeros", "0005 0009\n")
suite.add("15_envelope", "crlf", "5 9\r\n")
suite.add("18_precision", "double_boundary", document(2 ** 53 - 1, 2 ** 53 + 1))
suite.add("20_heuristic_trap", "single_block", document(1, 2 ** 20))

def random_block(rng, count):
    first = rng.randint(1, LIMIT)
    return document(first, rng.randint(first, LIMIT))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for index, first in enumerate(range(11, 21)):
        for last in range(first, 21):
            yield f"e{index:02d}_{last:02d}", document(first, last)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "both_max", MAX_INPUT)
suite.add("09_max_output", "full_range", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.skip("11_state", "one input line per run leaves no state that could leak between cases")
suite.skip("16_recursion", "the bit loop runs at most 50 steps, far below any recursion limit")
suite.skip("17_memory", "the whole state is two 64-bit counters, so no allocation is involved")
suite.skip("19_collision", "no hashing or keyed lookup exists in this arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
