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

SAMPLE = "321\n20\n960687301\n"


def solve_one(n):
    steps = 0
    while n > 0:
        counts = [0] * 10
        x = n
        while x > 0:
            counts[x % 10] += 1
            x //= 10
        m = 0
        for digit in range(10):
            for _ in range(counts[digit]):
                m = m * 10 + digit
        n -= m
        steps += 1
    return steps


def oracle(text):
    return "".join(f"{solve_one(int(token))}\n" for token in text.split())


assert oracle(SAMPLE) == "3\n2\n91\n"


def document(values):
    return "".join(f"{value}\n" for value in values)


generator = random.Random(20261214)
MAX_INPUT = document([generator.randint(1, 1000000000) for _ in range(100000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

output_generator = random.Random(20261215)
MAX_OUTPUT_VALUES = []
while len(MAX_OUTPUT_VALUES) < 100000:
    value = output_generator.randint(1, 1000000000)
    if solve_one(value) >= 10:
        MAX_OUTPUT_VALUES.append(value)
MAX_OUTPUT = document(MAX_OUTPUT_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

LONG_RUN = "960687301\n" * 50000
LONG_RUN_EXPECTED = "91\n" * 50000

extreme_generator = random.Random(20261216)
EXTREME_VALUES = [1000000000, 960687301, 1, 999999999]
EXTREME_VALUES += [extreme_generator.randint(1, 1000000000) for _ in range(99996)]
EXTREME = document(EXTREME_VALUES)
EXTREME_EXPECTED = oracle(EXTREME)

suite = Suite("TAP2015H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n",
    "2\n",
    "9\n",
    "10\n",
])
suite.add_many("03_boundary", [
    "1000000000\n",
    "999999999\n",
    "100000000\n",
    "999999998\n",
    "1\n1000000000\n",
])
suite.add_many("04_structured", [
    "987654321\n",
    "123456789\n",
    "111111111\n",
    "909090909\n",
    "100000001\n",
    "555555555\n",
])
suite.add_many("05_adversarial", [
    "960687301\n",
    "920275654\n",
    "903655\n",
    "960687301\n920275654\n",
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000000) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), 20):
        yield f"e{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 321 \n",
    "321\r\n20\r\n",
    "321\t20\n",
    "  321   20  \n",
    "000321\n",
])
suite.add_many("11_state", [
    "321\n321\n321\n",
    "20\n321\n20\n",
    "960687301\n960687301\n",
])
suite.add_many("12_numeric", [
    "1000000000\n999999999\n1\n",
    "536870912\n268435456\n",
    "100000000\n200000000\n300000000\n",
    "999999999\n1000000000\n960687301\n",
])
suite.add("13_long_run", "worst_repeated", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "321", raw=True)
suite.add("15_envelope", "tabs_inside", "20\t321\n")
suite.add("15_envelope", "crlf", "20\r\n321\r\n")
suite.add("15_envelope", "trailing_spaces", "321  \n20  \n")
suite.add("15_envelope", "blank_lines", "321\n\n20\n\n")
suite.skip("16_recursion", "the subtraction chain is iterative, with no recursive call")
suite.skip("17_memory", "ten digit counters and one 64-bit value are the whole state")
suite.skip("18_precision", "every value stays below 10^10, so 64-bit subtraction is exact")
suite.skip("19_collision", "no hashing or keyed container is used in the simulation")
suite.skip("20_heuristic_trap", "the process is simulated exactly, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
