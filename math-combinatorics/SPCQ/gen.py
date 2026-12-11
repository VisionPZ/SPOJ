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

SAMPLE = "3\n11\n22\n2\n"


def digit_sum(value):
    total = 0
    while value:
        total += value % 10
        value //= 10
    return total


def next_nice(value):
    while value % digit_sum(value):
        value += 1
    return value


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = [str(next_nice(int(tokens[1 + index]))) for index in range(count)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "12\n24\n2\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(str(value) for value in values) + "\n"


def longest_run(start, width):
    best_run = 0
    best_start = start
    run = 0
    for value in range(start, start + width):
        if value % digit_sum(value):
            run += 1
            if run > best_run:
                best_run = run
                best_start = value - run + 1
        else:
            run = 0
    return best_start, best_run


HARD_ONE, RUN_ONE = longest_run(10 ** 18 - 100000, 100000)
HARD_TWO, RUN_TWO = longest_run(5 * 10 ** 17 - 200000, 200000)

MAX_INPUT_VALUES = [10 ** 18] * 10000
MAX_INPUT = document(MAX_INPUT_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_VALUES = [10 ** 18 - 1] * 10000
MAX_OUTPUT = document(MAX_OUTPUT_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SPCQ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([9]),
    document([10]),
    document([1, 2, 3, 4, 5]),
])
suite.add_many("03_boundary", [
    document([10 ** 18]),
    document([10 ** 18 - 1]),
    document([10 ** 18 - 2]),
    document([10 ** 17]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([7] * 50),
    document([1, 2] * 25),
    document([9, 10] * 25),
])
suite.add_many("05_adversarial", [
    document([HARD_ONE]),
    document([HARD_ONE + RUN_ONE - 1]),
    document([HARD_TWO]),
    document([HARD_TWO + RUN_TWO - 1]),
])
suite.random_cases(lambda rng, count: document([
    rng.randint(1, 1000) if index % 4 == 0 else rng.randint(1, 10 ** 18)
    for index in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 2001))
    for index in range(0, len(values), 20):
        yield f"g{index:04d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_prev", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1000000000000000000 \n",
    "2\n  999999999999999999   1000000000000000000  \n",
])
suite.add_many("11_state", [
    document([123456789, 123456789, 123456789]),
    document([999999999999999999, 1, 999999999999999999, 1]),
    document([1, 999999999999999999, 1, 999999999999999999]),
])
suite.add_many("12_numeric", [
    document([999999999999999998, 10 ** 18]),
    document([999999999999999990, 999999999999999991]),
])
suite.add("13_long_run", "repeated", document([123456789012345678] * 10000))
suite.add("14_extreme", "alternating_maxima",
          document([10 ** 18, 10 ** 18 - 1] * 5000))
suite.add_many("15_envelope", [
    "2\n\t10\t\n 20 \n",
    "2\n000000000000000001\n000000000000000010\n",
])
suite.add("15_envelope", "no_final_newline", "2\n1000000000000000000\n999999999999999999",
          raw=True)
suite.add("15_envelope", "crlf", "2\r\n1000000000000000000\r\n999999999999999999\r\n",
          raw=True)
suite.skip("16_recursion", "there is no recursion: the loop reads at most 19 digits")
suite.skip("17_memory", "the whole state is one 64-bit counter and one digit sum")
suite.add("18_precision", "wrap_boundary",
          document([999999999999999997, 999999999999999998, 999999999999999999]))
suite.skip("19_collision", "no hashing or keyed lookup appears in the arithmetic")
suite.add("20_heuristic_trap", "long_gap", document([HARD_ONE - 1]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
