#!/usr/bin/env python3
import random
import sys
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n2\n5\n"
LIMIT = 10 ** 9


def exact(n):
    return Fraction(3, 4) - Fraction(1, 2 * (n + 1) * (n + 2))


def format_fraction(value):
    with localcontext() as context:
        context.prec = 60
        decimal = Decimal(value.numerator) / Decimal(value.denominator)
        return str(decimal.quantize(Decimal("1.00000000000"), rounding=ROUND_HALF_EVEN))


def oracle(text):
    return "\n".join(format_fraction(exact(int(token))) for token in text.split()[1:]) + "\n"


assert oracle(SAMPLE) == "0.70833333333\n0.73809523810\n"


def partial_sums(n):
    total = Fraction(0)
    for k in range(1, n + 1):
        total += Fraction(1, k * (k + 1) * (k + 2)) if k > 1 else Fraction(2, 3)
    return total


for n in range(1, 200):
    assert partial_sums(n) == exact(n), n


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(20000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TOHU", oracle, ROOT, level=2,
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
    document([LIMIT]),
    document([9]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document([10 ** power for power in range(0, 10)]),
    document([index for index in range(1, 101)]),
    document([index * 1000000 for index in range(1, 101)]),
])
suite.add_many("05_adversarial", [
    document([LIMIT] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 1001, 50):
        yield f"g{start:04d}", document(list(range(start, start + 50)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "1\r\n5\r\n",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "largest_value", document([LIMIT, LIMIT - 1]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:5000]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 5000))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "tabs", "1\t5\n")
suite.skip("16_recursion", "a closed formula with no recursion")
suite.skip("17_memory", "one 64-bit scalar is the whole state")
suite.skip("18_precision", "the exact fraction is rounded only when printed")
suite.skip("19_collision", "no hashing is used anywhere in this formula")
suite.skip("20_heuristic_trap", "the telescoping formula is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
