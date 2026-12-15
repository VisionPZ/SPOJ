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

SAMPLE = "5\n0\n1\n2\n3\n4\n"
LIMIT = 10 ** 17
MAX_CASES = 100000


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        value = int(tokens[index + 1])
        discriminant = 5 * value * value + 2 * value + 1
        root = math.isqrt(discriminant)
        lines.append("1" if root * root == discriminant else "0")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n0\n1\n0\n0\n"


def square_values(limit):
    values = [0]
    previous, current = 0, 2
    while current <= limit:
        values.append(current)
        previous, current = current, 7 * current - previous + 1
    return values


SQUARES = square_values(LIMIT)
BIG_SQUARE = SQUARES[-1]
for square in SQUARES:
    discriminant = 5 * square * square + 2 * square + 1
    assert math.isqrt(discriminant) ** 2 == discriminant


def rational_values(denominator_limit):
    values = set()
    for denominator in range(1, denominator_limit + 1):
        for numerator in range(-2 * denominator, denominator + 1):
            if math.gcd(abs(numerator), denominator) != 1:
                continue
            divisor = denominator * denominator - numerator * denominator - numerator * numerator
            if divisor == 0:
                continue
            product = numerator * denominator
            if product % divisor == 0:
                value = product // divisor
                if value >= 0:
                    values.add(value)
    return values


RATIONAL = rational_values(400)
for value in range(0, 201):
    discriminant = 5 * value * value + 2 * value + 1
    root = math.isqrt(discriminant)
    assert (root * root == discriminant) == (value in RATIONAL), value


def document(values):
    text = f"{len(values)}\n"
    for value in values:
        text += f"{value}\n"
    return text


MAX_INPUT = document([LIMIT] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([2] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FIBPOL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([3, 1]),
    document([0, 0]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([0, LIMIT]),
    document([1, LIMIT]),
    document([BIG_SQUARE - 1, BIG_SQUARE, BIG_SQUARE + 1]),
])
suite.add_many("04_structured", [
    document(list(range(1000))),
    document(list(range(999, -1, -1))),
    document([12345678901234567] * 1000),
    document([0, 2] * 500),
    document(SQUARES * 50),
])
suite.add_many("05_adversarial", [
    document(SQUARES * 100),
    document([BIG_SQUARE] * 1000),
    document([LIMIT, LIMIT - 1, LIMIT - 2, BIG_SQUARE + 2]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, LIMIT) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(300))
    for index in range(0, len(values), 25):
        yield f"g{index:03d}", document(values[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_answers_one", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "3 0 2 15\n",
    "2\t0\t2\n",
])
suite.add_many("11_state", [
    document([2, 0, 2, 0]),
    document([0, 2, 0, 2]),
    document([15, 15, 15]),
    document([BIG_SQUARE, 0, BIG_SQUARE, 0]),
])
suite.add_many("12_numeric", [
    document([LIMIT, LIMIT - 1, LIMIT - 2, LIMIT - 3]),
    document([0, 1, LIMIT]),
    document(SQUARES[-5:]),
    document([BIG_SQUARE + 1000, BIG_SQUARE - 1000]),
])
suite.add("13_long_run", "nearly_max_repeated", document([LIMIT - 1] * MAX_CASES))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * (MAX_CASES - 2) + [0, 2]))
suite.add_many("15_envelope", [
    ("tabs", "1\t2\n", ""),
    ("leading_zeros", "2\n000000000000000002\n000000000000000000\n", ""),
])
suite.add("15_envelope", "no_final_newline", "1\n3", raw=True)
suite.add("15_envelope", "crlf_no_final_newline", "1\r\n2", raw=True)
suite.skip("16_recursion", "the solution is a flat loop with no recursion or chain")
suite.skip("17_memory", "the solution holds only a few 128-bit integers at a time")
suite.add_many("18_precision", [
    document(SQUARES),
    document([BIG_SQUARE] * 3 + [BIG_SQUARE + 1] * 3),
    document([LIMIT, BIG_SQUARE, LIMIT - 1, BIG_SQUARE - 1]),
])
suite.skip("19_collision", "no hashing or keyed containers exist in this arithmetic")
suite.add_many("20_heuristic_trap", [
    document(SQUARES[::-1] * 2),
    document([BIG_SQUARE - 1, BIG_SQUARE, BIG_SQUARE + 1, LIMIT]),
    document([LIMIT - 1, LIMIT, LIMIT - 2, LIMIT - 3, LIMIT - 4]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
