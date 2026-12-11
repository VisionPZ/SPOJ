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

SAMPLE = "4\n3\n4\n5\n100\n"
LIMIT = 10 ** 12


def answer(value):
    candidate = value // 2
    while math.gcd(candidate, value) != 1:
        candidate -= 1
    return candidate


def oracle(text):
    return "\n".join(str(answer(int(token))) for token in text.split()[1:]) + "\n"


assert oracle(SAMPLE) == "1\n1\n2\n49\n"

for value in range(1, 2000):
    full_scan = max(candidate for candidate in range(value // 2, -1, -1)
                    if math.gcd(candidate, value) == 1)
    assert answer(value) == full_scan, value


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(1000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITKWPCB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([6]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([999999999989]),
    document([12]),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(1, 40)]),
    document([index * 10 for index in range(1, 100)]),
    document([index for index in range(990, 1010)]),
])
suite.add_many("05_adversarial", [
    document([223092870 * 4469]),
    document([510510 * 1958093]),
    document([30030] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 501, 25):
        yield f"g{start:03d}", document(list(range(start, start + 25)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 100 \n",
    "1\r\n100\r\n",
])
suite.add("12_numeric", "largest_value", document([LIMIT, LIMIT - 1]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:500]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 500))
suite.add("15_envelope", "no_final_newline", "1\n100", raw=True)
suite.add("15_envelope", "tabs", "1\t100\n")
suite.skip("11_state", "each value is an independent computation")
suite.skip("16_recursion", "the scan is a loop with no recursion")
suite.skip("17_memory", "one 64-bit scalar is the whole state")
suite.skip("18_precision", "values below 10^12 are exact in 64-bit integers")
suite.skip("19_collision", "no hashing is used, only gcd steps")
suite.skip("20_heuristic_trap", "scanning downward from N/2 is exact, with no heuristic cutoff")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
