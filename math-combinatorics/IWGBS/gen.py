#!/usr/bin/env python3
import itertools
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

SAMPLE = "2\n"
LIMIT = 10000


def count_by_search(n):
    total = 0
    for candidate in itertools.product("01", repeat=n):
        text = ''.join(candidate)
        if "00" not in text:
            total += 1
    return total


def fibonacci(n):
    first, second = 0, 1
    for _ in range(n):
        first, second = second, first + second
    return first


def oracle(text):
    return f"{fibonacci(int(text.split()[0]) + 2)}\n"


assert oracle(SAMPLE) == "3\n"

for n in range(1, 19):
    assert count_by_search(n) == fibonacci(n + 2), n


def document(values):
    return "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(50)]
MAX_INPUT = document(MAX_VALUES[:1])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([9997])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IWGBS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5]),
    document([6]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([1]),
])
suite.add_many("04_structured", [
    document([10]),
    document([100]),
    document([1000]),
])
suite.add_many("05_adversarial", [
    document([9998]),
    document([5000]),
])

suite.random_cases(lambda rng, count: document([rng.randint(1, LIMIT)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    for value in range(500, 601):
        yield f"g{value:03d}", document([value])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "one_value", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_length", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 7 \n",
    "7\r\n",
])
suite.add_many("11_state", [
    document([7]),
    document([8]),
])
suite.add("12_numeric", "largest_value", document([9996]))
suite.add("13_long_run", "thousand_more", document([2000]))
suite.add("14_extreme", "combined_maxima", document([9995]))
suite.add("15_envelope", "no_final_newline", "7", raw=True)
suite.add("15_envelope", "tabs", "7\t\n")
suite.skip("16_recursion", "the Fibonacci loop is iterative")
suite.skip("17_memory", "two big integers of about two thousand digits")
suite.skip("18_precision", "big integers are exact by construction")
suite.skip("19_collision", "there is no hashing, only limb addition")
suite.skip("20_heuristic_trap", "the recurrence is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
