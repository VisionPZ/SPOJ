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

SAMPLE = "2\n1 4\n25 49\n"

MAX_SQUARE = 1000000
MAX_ROOT = 1000


def key_of_pair(first_square, last_square):
    first_root = math.isqrt(first_square)
    last_root = math.isqrt(last_square)
    differences = [(root + 1) * (root + 1) - root * root
                   for root in range(first_root, last_root)]
    and_value = -1
    xor_value = 0
    for difference in differences:
        and_value &= difference
        xor_value ^= difference
    return and_value & xor_value


def brute_key(first_square, last_square):
    squares = [value * value for value in range(1, math.isqrt(last_square) + 1)
               if first_square <= value * value <= last_square]
    differences = [later - earlier for earlier, later in zip(squares, squares[1:])]
    and_value = -1
    xor_value = 0
    for difference in differences:
        and_value &= difference
        xor_value ^= difference
    return and_value & xor_value


for first_root in range(1, 30):
    for last_root in range(first_root, 30):
        pair = (first_root * first_root, last_root * last_root)
        assert key_of_pair(*pair) == brute_key(*pair), pair

assert key_of_pair(1, 4) == 3
assert key_of_pair(25, 49) == 0


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        first = int(tokens[position])
        last = int(tokens[position + 1])
        position += 2
        lines.append(str(key_of_pair(first, last)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for first, last in cases:
        text += f"{first} {last}\n"
    return text


MAX_INPUT = document([(MAX_SQUARE, MAX_SQUARE)] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

best_key = -1
best_pair = (1, 4)
for first_root in range(1, MAX_ROOT + 1):
    and_value = -1
    xor_value = 0
    for last_root in range(first_root + 1, MAX_ROOT + 1):
        difference = 2 * last_root - 1
        and_value &= difference
        xor_value ^= difference
        if and_value & xor_value > best_key:
            best_key = and_value & xor_value
            best_pair = (first_root * first_root, last_root * last_root)

MAX_OUTPUT = document([best_pair] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)


def random_block(rng, count):
    cases = []
    for _ in range(count):
        first_root = rng.randint(1, MAX_ROOT)
        last_root = rng.randint(first_root, MAX_ROOT)
        cases.append((first_root * first_root, last_root * last_root))
    return document(cases)


def exhaustive_blocks():
    cases = [(first * first, last * last)
             for first in range(1, 13) for last in range(first, 13)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite = Suite("OPBIT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 4), (4, 4)]),
    document([(4, 9)]),
    document([(9, 16), (16, 25)]),
])
suite.add_many("03_boundary", [
    document([(1, MAX_SQUARE)]),
    document([(MAX_SQUARE, MAX_SQUARE)]),
    document([(998001, MAX_SQUARE)]),
    document([(961, 1024)]),
])
suite.add_many("04_structured", [
    document([(root * root, (root + 1) * (root + 1)) for root in range(1, 101)]),
    document([((101 - offset) ** 2, (201 - offset) ** 2) for offset in range(1, 51)]),
    document([(4900, 4900)] * 10),
    document([(2500, 3600)] * 5),
    document([(1, 4), (MAX_SQUARE, MAX_SQUARE), (1, 4), (MAX_SQUARE, MAX_SQUARE)]),
    document([((MAX_ROOT - offset) ** 2, MAX_SQUARE) for offset in range(50)]),
])
suite.add_many("05_adversarial", [
    document([(1, MAX_SQUARE), (1, MAX_SQUARE)]),
    document([(1, 998001)]),
    document([(4, MAX_SQUARE)]),
])
suite.random_cases(random_block, seeds=32, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "longest_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_keys", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  4 \n 25   49 \n",
    "2\r\n1 4\r\n25 49\r\n",
    "2\n\n1 4\n\n25 49\n",
])
suite.add_many("11_state", [
    document([(25, 49), (1, 4), (25, 49)]),
    document([(1, 4), (1, 4)]),
])
suite.add_many("12_numeric", [
    document([(998001, 998001)]),
    document([(994009, MAX_SQUARE)]),
])
suite.add("13_long_run", "full_range_thousand_times",
          document([(1, MAX_SQUARE)] * 1000))
suite.add("14_extreme", "mixed_maxima",
          document([(1, MAX_SQUARE)] * 500 + [(MAX_SQUARE, MAX_SQUARE)] * 500))
suite.add("15_envelope", "no_final_newline", "1\n1 4", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t4\n")
suite.add("15_envelope", "leading_zeros", "1\n000001 000004\n")
suite.skip("16_recursion", "the program is a flat loop over square roots with no recursion at all")
suite.skip("17_memory", "only a few scalar counters are held; no array or table is allocated")
suite.skip("18_precision", "every value is an exact integer below ten million; no floating point")
suite.skip("19_collision", "no hash container or keyed lookup exists; two bitwise accumulators")
suite.skip("20_heuristic_trap", "the scan is exhaustive over every adjacent square pair, no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes, "
      f"best pair {best_pair} key {best_key}")
