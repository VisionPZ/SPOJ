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

SAMPLE = "4\n1\n7\n40\n128\n"
MAX_MILES = 10**15


def fibonacci_table(limit):
    values = [1, 2]
    while values[-1] <= limit:
        values.append(values[-1] + values[-2])
    return values


FIB = fibonacci_table(2 * MAX_MILES)
USABLE = [value for value in FIB if value <= MAX_MILES]
TOP = USABLE[-1]


def kilometers(miles):
    total = 0
    for index in range(len(FIB) - 1, -1, -1):
        if FIB[index] <= miles:
            miles -= FIB[index]
            total += FIB[index + 1]
    return total


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    return "\n".join(str(kilometers(int(tokens[position])))
                     for position in range(1, count + 1)) + "\n"


assert oracle(SAMPLE) == "2\n11\n65\n207\n"


def document(cases):
    return f"{len(cases)}\n" + "\n".join(map(str, cases)) + "\n"


MAX_INPUT = document([MAX_MILES] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

candidates = [MAX_MILES - offset for offset in range(1, 64)]
candidates += [value - 1 for value in USABLE if value > 2]
BEST_MILES = max(candidates, key=kilometers)
MAX_OUTPUT = document([BEST_MILES] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADV04L", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
    document([3]),
    document([1, 1, 1]),
    document([1, 2, 3, 5, 8]),
])
suite.add_many("03_boundary", [
    document([MAX_MILES]),
    document([TOP]),
    document([TOP - 1]),
    document([TOP + 1]),
    document([2, 3]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([TOP] * 10),
    document([TOP, TOP - 1] * 5),
    document(FIB[:30]),
])
suite.add_many("05_adversarial", [
    document([TOP - 1] * 5),
    document([MAX_MILES, MAX_MILES - 1] * 3),
    document([MAX_MILES - 2, TOP - 1, TOP - 2]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_MILES) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=40)


def exhaustive_blocks():
    values = list(range(1, 301))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_best", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 1 \n 7 \n 40 \n 128 \n",
    "4\r\n1\r\n7\r\n40\r\n128\r\n",
    "4\n\t1\t\n7 40 128\n",
])
suite.add_many("11_state", [
    document([5, 5, 5, 5]),
    document([FIB[20], FIB[20], FIB[20]]),
    document([FIB[30], FIB[31], FIB[30], FIB[31]]),
])
suite.add_many("12_numeric", [
    document([MAX_MILES, MAX_MILES - 1, MAX_MILES - 2]),
    document([2**50]),
    document([2**50 - 1]),
    document([999999999999999]),
])
suite.add("13_long_run", "ten_thousand_medium", document([FIB[60]] * 10000))
suite.add("14_extreme", "alternating_maxima", document([MAX_MILES, MAX_MILES - 1] * 5000))
suite.add("15_envelope", "no_final_newline", "4\n1\n7\n40\n128", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n000040\n0000000000000007\n")
suite.add("15_envelope", "mixed_line_endings", "2\r\n1000000000000000\r\n999999999999999\r\n")
suite.add("16_recursion", "deepest_chain", document([TOP - 1] * 100))
suite.skip("17_memory", "the solution keeps a fixed 91-entry Fibonacci table and four scalars")
suite.add("18_precision", "top_band", document([MAX_MILES, MAX_MILES - 1, MAX_MILES - 2, MAX_MILES - 3]))
suite.skip("19_collision", "no hashing, maps or unordered containers are used")
suite.skip("20_heuristic_trap", "the greedy largest-Fibonacci partition is Zeckendorf, exactly the partition the statement requires")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
