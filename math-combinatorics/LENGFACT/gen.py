#!/usr/bin/env python3
import decimal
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

SAMPLE = "3\n1\n10\n100\n"
LIMIT = 5000000000


def exact_digits(n):
    if n <= 1:
        return 1
    total = 0.0
    for value in range(2, n + 1):
        total += math.log10(value)
    return int(math.floor(total)) + 1


def stirling_digits(n):
    if n <= 1:
        return 1
    context = decimal.getcontext()
    context.prec = 60
    value = decimal.Decimal(n)
    logarithms = (value * value.ln() - value
                  + decimal.Decimal(0.5) * (2 * decimal.Decimal(math.pi) * value).ln()
                  + 1 / (12 * value)) / decimal.Decimal(10).ln()
    return int(logarithms) + 1


def oracle(text):
    lines = []
    for token in text.split()[1:]:
        n = int(token)
        lines.append(str(exact_digits(n) if n <= 100000 else stirling_digits(n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n7\n158\n"

for n in range(0, 2000):
    assert stirling_digits(n) == exact_digits(n), n


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(0, LIMIT) for _ in range(10000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LENGFACT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([3]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([5]),
    document([7]),
])
suite.add_many("04_structured", [
    document([10 ** power for power in range(0, 10)]),
    document([2 ** power for power in range(0, 33)]),
    document([index * 1000000 for index in range(1, 20)]),
])
suite.add_many("05_adversarial", [
    document([999999999, 1000000000, 1000000001]),
    document([LIMIT - 1, LIMIT]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(0, 501, 25):
        yield f"g{start:03d}", document(list(range(start, start + 25)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10 \n",
    "1\r\n10\r\n",
])
suite.add("12_numeric", "largest_value", document([LIMIT, LIMIT - 1, 0, 1]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:5000]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 5000))
suite.add("15_envelope", "no_final_newline", "1\n10", raw=True)
suite.add("15_envelope", "tabs", "1\t10\n")
suite.skip("11_state", "each value is an independent formula")
suite.skip("16_recursion", "the formula has no recursion")
suite.skip("17_memory", "two floating point scalars")
suite.skip("18_precision", "long double keeps the Stirling estimate far from rounding boundaries")
suite.skip("19_collision", "no hashing is used anywhere in this formula")
suite.skip("20_heuristic_trap", "the Stirling estimate is accurate far beyond one digit")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
