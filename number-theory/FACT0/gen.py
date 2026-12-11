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

SAMPLE = "3111989\n13091989\n77145199750673\n0\n"
LARGE_PRIMES = [999999937, 1000000007, 1000003, 1000033, 999999893, 99991,
                999983, 999979, 10000019]


def factor_trial(value):
    factors = []
    divisor = 2
    while divisor * divisor <= value:
        while value % divisor == 0:
            factors.append(divisor)
            value //= divisor
        divisor += 1
    if value > 1:
        factors.append(value)
    return factors


def format_factors(factors):
    ordered = sorted(factors)
    parts = []
    index = 0
    while index < len(ordered):
        end = index
        while end < len(ordered) and ordered[end] == ordered[index]:
            end += 1
        parts.append(f"{ordered[index]}^{end - index}")
        index = end
    return " ".join(parts)


def oracle(text):
    values = [int(token) for token in text.split()]
    lines = [format_factors(factor_trial(value)) for value in values if value != 0]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == ("317^1 9817^1\n17^2 89^1 509^1\n328439^1 234884407^1\n")


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


def build(factors):
    value = 1
    for factor in factors:
        value *= factor
    assert value < 10 ** 15
    return value, format_factors(factors)


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(10):
    value = generator.choice(LARGE_PRIMES)
    factors = [value]
    extra = generator.choice([1, 1, 2, 3, 5, 7])
    if value * extra < 10 ** 15:
        factors.append(extra)
    value, expected = build(factors)
    MAX_CASES.append((value, expected))
MAX_INPUT = document([value for value, _ in MAX_CASES])
MAX_INPUT_EXPECTED = "\n".join(expected for _, expected in MAX_CASES) + "\n"
MAX_OUTPUT = document([999999937 * 999979])
MAX_OUTPUT_EXPECTED = "999979^1 999999937^1\n"

suite = Suite("FACT0", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([4]),
    document([1]),
    document([12]),
    document([36]),
    document([100]),
])
suite.add_many("03_boundary", [
    document([999999937]),
    document([999999937 * 999983]),
    document([999999893 * 2]),
])
suite.add_many("04_structured", [
    document([2 ** 40]),
    document([3 ** 20]),
    document([2 * 3 * 5 * 7 * 11 * 13 * 17]),
])
suite.add_many("05_adversarial", [
    document([999999937 * 99991]),
    document([2 * 999999937]),
    document([999999937 * 3]),
])

random_cases = range(32)


def random_block(generator, count):
    values = [generator.randint(2, 10 ** 6) for _ in range(4)]
    return document(values)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    yield "g000", document(list(range(2, 22)))
    yield "g001", document([value * value for value in range(2, 12)])
    yield "g002", document([2 * value for value in range(2, 12)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_large_numbers", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_large_primes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 12 \n 3111989 \n 0 \n",
    "12\r\n3111989\r\n0\r\n",
])
suite.add("12_numeric", "fifteen_digits", document([10 ** 15 - 1]))
suite.add("13_long_run", "many_values", document([999999937 * 99991] * 5))
suite.add("14_extreme", "combined_maxima", document([10 ** 15 - 1, 999999893 * 99991]))
suite.add("15_envelope", "no_final_newline", "3111989", raw=True)
suite.add("15_envelope", "tabs", "3111989\t13091989\n")
suite.skip("11_state", "one run with no shared state between numbers")
suite.skip("16_recursion", "Pollard rho recursion is bounded by the prime count")
suite.skip("17_memory", "a list of prime factors")
suite.skip("18_precision", "128-bit products keep the modular arithmetic exact")
suite.skip("19_collision", "Pollard rho uses exact gcd steps, never hashing")
suite.skip("20_heuristic_trap", "full factorization is exact, with no heuristic cutoff")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
