#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for parent in ROOT.parents:
    candidate = parent / "skills" / "spoj" / "tools"
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

NUMBER_PROMPT = "Please enter numerator: "
DENOMINATOR_PROMPT = "Please enter denominator: "
ZERO_MESSAGE = "The denominator can't be zero!"
MIN_INT32 = -2147483648
MAX_INT32 = 2147483647
MIN_INT64 = -(2 ** 63)
MAX_INT64 = 2 ** 63 - 1
MAX_INPUT_TARGET = 1000000
MAX_OUTPUT_TARGET = 4000000


def render_quotient(numerator, denominator):
    if numerator == 0:
        return "0.000000"
    return "%.6f" % (float(numerator) / float(denominator))


def oracle(text):
    numbers = [int(token) for token in text.split()]
    parts = []
    for index in range(0, len(numbers) - 1, 2):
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
        mode = rng.random()
        if mode < 0.12:
            numerator = rng.choice([0, 1, -1, MIN_INT32, MAX_INT32, rng.randint(-1000, 1000)])
            denominator = rng.choice([0, 1, -1, 2, -2, 3, -3, 7, -7, MIN_INT32, MAX_INT32])
        elif mode < 0.24:
            numerator = rng.randint(-2000000, 2000000)
            denominator = rng.choice([1, -1, 128, -128, 2000000, -2000000, 3, -3])
        else:
            numerator = rng.randint(MIN_INT32, MAX_INT32)
            denominator = rng.randint(MIN_INT32, MAX_INT32)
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
assert oracle("3 128\n") == (
    "Please enter numerator: Please enter denominator: "
    "Result: 3 / 128 = 0.023438\n"
)
assert oracle("0 -5\n") == (
    "Please enter numerator: Please enter denominator: "
    "Result: 0 / -5 = 0.000000\n"
)
assert oracle("7 2000000\n") == (
    "Please enter numerator: Please enter denominator: "
    "Result: 7 / 2000000 = 0.000003\n"
)
assert oracle("1 -2000000\n") == (
    "Please enter numerator: Please enter denominator: "
    "Result: 1 / -2000000 = -0.000000\n"
)

suite = Suite("PRF0103", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_TARGET,
              max_output_bytes=MAX_OUTPUT_TARGET)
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
    block([(-2, 3)]),
    block([(1, 2), (1, 4), (1, 8)]),
    block([(-1, -2), (-1, -4)]),
])
suite.add_many("03_boundary", [
    block([(MAX_INT32, 1)]),
    block([(MIN_INT32, 1)]),
    block([(MAX_INT32, MAX_INT32)]),
    block([(MIN_INT32, MAX_INT32)]),
    block([(1, MAX_INT32)]),
    block([(-1, MAX_INT32)]),
    block([(MAX_INT32, 3)]),
    block([(MIN_INT32, 3)]),
    block([(0, MIN_INT32)]),
    block([(MIN_INT32, -1)]),
    block([(MAX_INT32, -1)]),
    block([(MAX_INT32, MIN_INT32)]),
    block([(MIN_INT32, MIN_INT32)]),
    block([(MAX_INT64, 1)]),
    block([(MIN_INT64, 1)]),
    block([(MAX_INT64, MAX_INT64)]),
    block([(MIN_INT64, MAX_INT64)]),
    block([(1, MAX_INT64)]),
    block([(-1, MAX_INT64)]),
    block([(MAX_INT64, 3)]),
    block([(MIN_INT64, 3)]),
])
suite.add_many("04_structured", [
    block([(0, 7)] * 20),
    block([(5, 2)] * 20),
    block([(1, 2), (1, 4), (1, 8), (1, 16), (1, 32), (1, 64), (1, 128), (1, 256), (1, 512), (1, 1024)]),
    block([(-1, 3), (1, 3), (-2, 3), (2, 3), (-4, 3), (4, 3)]),
    block([(index, index + 1) for index in range(1, 21)]),
    block([(7, 0), (-7, 0), (0, 7), (0, -7)]),
    block([(MAX_INT32 - index, MAX_INT32 - index - 1) for index in range(10)]),
    block([(index, -index) for index in range(1, 21)]),
    block([(-index, index) for index in range(1, 21)]),
    block([(3, 7)] * 15 + [(7, 3)] * 15),
])
suite.add_many("05_adversarial", [
    block([(1, 128), (3, 128), (5, 128), (7, 128), (9, 128), (11, 128), (13, 128), (15, 128)]),
    block([(1, 2000000), (3, 2000000), (5, 2000000), (7, 2000000), (9, 2000000), (11, 2000000), (13, 2000000), (15, 2000000)]),
    block([(-1, 2000000), (-3, 2000000), (-7, 2000000), (1, -2000000), (3, -2000000), (7, -2000000)]),
    block([(1, 3), (2, 3), (4, 3), (5, 3), (7, 3), (8, 3)]),
    block([(1, 2), (3, 2), (5, 2), (7, 2)]),
    block([(MAX_INT32, 3), (MIN_INT32, 3), (MAX_INT32, 7), (MIN_INT32, 7)]),
    block([(1, 1000000), (1, 999999), (1, 2000001), (1, 1999999)]),
    block([(7, 0), (0, -5), (7, 0), (0, 7)]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_width", repeated_block((MIN_INT32, MIN_INT32), 42000))
suite.add("09_max_output", "long_lines", repeated_block((MIN_INT32, 3), 45000))
suite.add_many("10_format", [
    "\r\n\r\n7\t0 \r\n\r\n",
    "  -8   -5  \n\n\n10\t-2\n",
    "\n\n  1   4  \n   -1   3 \n\n",
    "7\n0\n\n",
    "\t-8\t-5\n",
    "\t0\t-5\t\n",
    "007 005\n",
    "-0012\t0005\n",
])
suite.add("10_format", "no_newline", "12 5", raw=True)
suite.add("10_format", "spaces_only", "  12   5  ", raw=True)
suite.add("10_format", "zero_no_newline", "0 -5", raw=True)
suite.add_many("11_state", [
    block([(7, 0)] * 100),
    block([(7, 0), (-8, -5)] * 50),
    block([(0, -5)] * 100),
    block([(1, 3), (2, 3), (1, 3), (2, 3)] * 30),
    block([(MAX_INT32, 7), (MIN_INT32, 7)] * 40),
    block([(0, 0), (7, 0), (0, -5), (1, 3)] * 40),
    block([(index, 0 if index % 5 == 0 else index) for index in range(1, 201)]),
])
suite.add_many("12_numeric", [
    block([(MIN_INT32, -1), (MAX_INT32, -1), (MIN_INT32, 1), (MAX_INT32, 1)]),
    block([(MIN_INT32, MAX_INT32), (MAX_INT32, MIN_INT32), (-1, MAX_INT32), (1, MIN_INT32)]),
    block([(MAX_INT64, MAX_INT64), (MIN_INT64, MIN_INT64), (MAX_INT64, MIN_INT64), (MIN_INT64, MAX_INT64)]),
    block([(MAX_INT64, -1), (MIN_INT64, -1), (MAX_INT64, 1), (MIN_INT64, 1)]),
    block([(1, 2000000), (3, 2000000), (5, 2000000), (7, 2000000), (9, 2000000), (11, 2000000)]),
    block([(0, MIN_INT64), (0, MAX_INT64), (-1, MAX_INT64), (1, MIN_INT64)]),
    block([(10 ** 18, 7), (-10 ** 18, 7), (10 ** 18, -7), (-10 ** 18, -7)]),
    block([(2 ** 62, 3), (-2 ** 62, 3), (2 ** 62, -3), (-2 ** 62, -3)]),
])
suite.add("13_long_run", "twenty_thousand", block(
    [(MAX_INT32, 7) if index % 2 == 0 else (MIN_INT32, 7) for index in range(20000)]
))
suite.add("14_extreme", "combined", block(
    [
        (MAX_INT32, 3), (MIN_INT32, 7), (0, -5), (1, 128), (7, 0),
        (MAX_INT64, 3), (MIN_INT64, 7), (-1, 2000000), (3, 2000000),
        (MAX_INT32, MIN_INT32),
    ] * 2000
))
suite.add("15_envelope", "no_trailing_newline", "7 0", raw=True)
suite.add("15_envelope", "leading_zeros", "0007 0000\n")
suite.add("15_envelope", "tabs_and_crlf", "\t-8\r\n\r\n-5\t\n")
suite.add("15_envelope", "blank_separators", "\n\n\n1\n\n2\n\n\n")
suite.add("15_envelope", "trailing_spaces", "9 4   \n   \n")
suite.add("17_memory", "wide_alloc", repeated_block((MIN_INT32, MIN_INT32), 35000))
suite.add_many("18_precision", [
    block([(1, 2048), (3, 2048), (5, 2048), (7, 2048), (9, 2048), (11, 2048)]),
    block([(1, 2000000), (2, 2000000), (3, 2000000), (4, 2000000), (5, 2000000), (6, 2000000), (7, 2000000), (8, 2000000), (9, 2000000)]),
    block([(-1, 2000000), (-5, 2000000), (-9, 2000000), (1, -2000000), (5, -2000000), (9, -2000000)]),
    block([(1, 3), (2, 3), (1, 6), (5, 6), (1, 7), (2, 7), (3, 7)]),
    block([(MAX_INT32, 7), (MAX_INT32, 9), (MAX_INT32, 11), (MIN_INT32, 7), (MIN_INT32, 9)]),
    block([(3, 2), (5, 4), (9, 8), (17, 16), (33, 32), (65, 64), (129, 128)]),
])
suite.add_many("20_heuristic_trap", [
    block([(1, 2), (3, 2), (1, 3), (2, 3), (16, 5), (17, 5)]),
    block([(1999999, 2000000), (2000001, 2000000), (-1999999, 2000000), (-2000001, 2000000)]),
    block([(16777217, 1), (16777219, 1), (16777217, 3), (33554431, 1)]),
    block([(1, 2000000), (5, 2000000), (7, 2000000), (9, 2000000)]),
])
suite.skip("16_recursion", "The problem divides independent number pairs in a flat loop, so the statement has no recursive structure to follow.")
suite.skip("19_collision", "The solution keeps no hash table or keyed container, so collision attacks have no target here.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
