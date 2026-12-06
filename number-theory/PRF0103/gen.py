#!/usr/bin/env python3
import random
import sys
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

NUMBER_PROMPT = "Please enter numerator: "
DENOMINATOR_PROMPT = "Please enter denominator: "
ZERO_MESSAGE = "The denominator can't be zero!"
SIX_PLACES = Decimal("0.000001")
MIN_INT = -2147483648
MAX_INT = 2147483647


def render_quotient(numerator, denominator):
    quotient = float(numerator) / float(denominator)
    if quotient == 0.0:
        quotient = 0.0
    rounded = Decimal.from_float(quotient).quantize(SIX_PLACES, rounding=ROUND_HALF_EVEN)
    return f"{rounded:.6f}"


def oracle(text):
    numbers = [int(token) for token in text.split()]
    parts = []
    for index in range(0, len(numbers), 2):
        numerator = numbers[index]
        denominator = numbers[index + 1]
        parts.append(NUMBER_PROMPT)
        parts.append(DENOMINATOR_PROMPT)
        if denominator == 0:
            parts.append(ZERO_MESSAGE)
        else:
            parts.append(
                f"Result: {numerator} / {denominator} = "
                f"{render_quotient(numerator, denominator)}"
            )
        parts.append("\n")
    return "".join(parts)


def block(pairs):
    return "".join(f"{numerator} {denominator}\n" for numerator, denominator in pairs)


def repeated_block(pair, count):
    numerator, denominator = pair
    return f"{numerator} {denominator}\n" * count


def random_block(rng, count):
    pairs = []
    for _ in range(count):
        if rng.random() < 0.5:
            numerator = rng.randint(MIN_INT, MAX_INT)
            denominator = rng.randint(MIN_INT, MAX_INT)
        else:
            numerator = rng.randint(-1000, 1000)
            denominator = rng.randint(-1000, 1000)
        pairs.append((numerator, denominator))
    return block(pairs)


def exhaustive_blocks():
    for denominator in range(-4, 5):
        pairs = [(numerator, denominator) for numerator in range(-4, 5)]
        label = "d" + ("m" if denominator < 0 else "p") + str(abs(denominator))
        yield label, block(pairs)


assert oracle("7 0\n") == (
    "Please enter numerator: Please enter denominator: "
    "The denominator can't be zero!\n"
)
assert oracle("-8 -5\n") == (
    "Please enter numerator: Please enter denominator: "
    "Result: -8 / -5 = 1.600000\n"
)
assert oracle("1 128\n") == (
    "Please enter numerator: Please enter denominator: "
    "Result: 1 / 128 = 0.007812\n"
)
assert oracle("0 -5\n") == (
    "Please enter numerator: Please enter denominator: "
    "Result: 0 / -5 = 0.000000\n"
)

suite = Suite("PRF0103", oracle, ROOT)
suite.sample("7\n0\n")
suite.add_many("02_tiny", [
    block([(0, 0)]),
    block([(0, 1)]),
    block([(0, -5)]),
    block([(1, 1)]),
    block([(-1, 1)]),
    block([(1, -1)]),
    block([(-1, -1)]),
    block([(2, 3)]),
])
suite.add_many("03_boundary", [
    block([(MAX_INT, 1)]),
    block([(MIN_INT, 1)]),
    block([(MAX_INT, MAX_INT)]),
    block([(MIN_INT, MAX_INT)]),
    block([(1, MAX_INT)]),
    block([(-1, MAX_INT)]),
    block([(MAX_INT, 3)]),
    block([(MIN_INT, 3)]),
    block([(0, MIN_INT)]),
    block([(MIN_INT, -1)]),
    block([(MAX_INT, -1)]),
])
suite.add_many("04_structured", [
    block([(0, 7)] * 20),
    block([(5, 2)] * 20),
    block([(1, 2), (1, 4), (1, 8), (1, 16), (1, 32), (1, 64), (1, 128), (1, 256)]),
    block([(-1, 3), (1, 3), (-2, 3), (2, 3), (-4, 3), (4, 3)]),
    block([(index, index + 1) for index in range(1, 21)]),
    block([(7, 0), (-7, 0), (0, 7), (0, -7)]),
])
suite.add_many("05_adversarial", [
    block([(-8, -5), (10, -2)]),
    block([(1, 128), (3, 128), (5, 128), (7, 128)]),
    block([(9, 2000000), (11, 2000000), (1, 2000000), (3, 2000000)]),
    block([(0, -5), (0, MIN_INT), (-7, 0)]),
    block([(MAX_INT, 3), (MIN_INT, 3), (MAX_INT, 7), (MIN_INT, 7)]),
    block([(1, 3), (2, 3), (1, 6), (5, 6)]),
])
suite.random_cases(random_block, seeds=16, per_seed=120)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "wide", repeated_block((MIN_INT, MIN_INT), 120000))
suite.add("09_max_output", "wide", repeated_block((MIN_INT, 3), 180000))
suite.add_many("10_format", [
    "\r\n\r\n7\t0 \r\n\r\n",
    "  -8   -5  \n\n\n10\t-2\n",
    "\n\n  1   4  \n   -1   3 \n\n",
    "7\n0\n\n",
    "\t-8\t-5\n",
])
suite.add_many("11_state", [
    block([(7, 0)] * 100),
    block([(7, 0), (-8, -5)] * 50),
    block([(0, -5)] * 100),
    block([(1, 3), (2, 3), (1, 3), (2, 3)] * 30),
    block([(MAX_INT, 7), (MIN_INT, 7)] * 40),
])
suite.add_many("12_numeric", [
    block([(MIN_INT, -1), (MAX_INT, -1), (MIN_INT, 1), (MAX_INT, 1)]),
    block([(MIN_INT, MAX_INT), (MAX_INT, MIN_INT), (-1, MAX_INT), (1, MIN_INT)]),
    block([(1, 128), (3, 128), (5, 128), (7, 128), (9, 128), (11, 128)]),
    block([(1, 2000000), (3, 2000000), (5, 2000000), (7, 2000000), (9, 2000000), (11, 2000000)]),
    block([(0, MIN_INT), (0, MAX_INT), (-1, MAX_INT), (1, MIN_INT)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
