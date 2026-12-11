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

SAMPLE = "2\n2 6\n10 11\n"


def brute(small, big):
    if small == 0 or big == 0:
        return max(small, big)
    divisor = 1
    for candidate in range(1, min(small, big) + 1):
        if small % candidate == 0 and big % candidate == 0:
            divisor = candidate
    return divisor


for first in range(0, 13):
    for second in range(0, 13):
        assert math.gcd(first, second) == brute(first, second)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        small = int(tokens[position])
        big = int(tokens[position + 1])
        position += 2
        lines.append(str(math.gcd(small, big)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for small, big in cases:
        text += f"{small} {big}\n"
    return text


generator = random.Random(20261210)


def long_number():
    return int(str(generator.randint(1, 9)) +
               "".join(generator.choice("0123456789") for _ in range(249)))


MAX_INPUT = document([(40000, long_number()) for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, long_number()) for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GCD2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(0, 1)]),
    document([(1, 1)]),
    document([(2, 4)]),
])
suite.add_many("03_boundary", [
    document([(0, 10 ** 250 - 1)]),
    document([(40000, 40000)]),
    document([(1, 10 ** 250 - 1)]),
    document([(40000, 10 ** 250 - 1)]),
])
suite.add_many("04_structured", [
    document([(index, index * 7) for index in range(1, 41)]),
    document([(2, 2 ** exponent) for exponent in range(1, 60)]),
    document([(10, 10 ** exponent) for exponent in range(1, 40)]),
    document([(40000, 40000 * index) for index in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(40000, 10 ** 250 - 3)]),
    document([(0, 10 ** 250 - 7)]),
    document([(7, 10 ** 250 - 1)]),
    document([(39999, 10 ** 250)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        small = rng.randint(0, 40000)
        digits = rng.randint(1, 40)
        big = int(str(rng.randint(1, 9)) +
                  "".join(rng.choice("0123456789") for _ in range(digits - 1)))
        if big < small:
            big += small
        cases.append((small, big))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for small in range(0, 6):
        for big in range(0, 13):
            if big >= small:
                cases.append((small, big))
    for index in range(0, len(cases), 12):
        yield f"g{index:03d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_small", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_zero_small", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2  6 \n 10 \t 11 \n",
    SAMPLE.replace("\n", "\r\n"),
    "1\n0002 0006\n",
])
suite.add_many("11_state", [
    document([(2, 6), (2, 6)]),
    document([(2, 6), (6, 2)]),
])
suite.add_many("12_numeric", [
    document([(40000, 10 ** 250 - 5)]),
    document([(39999, 39999 ** 2)]),
])
suite.add("13_long_run", "hundred_small_pairs",
          document([(index, index * 3) for index in range(1, 101)]))
suite.add("14_extreme", "alternating", document(
    [(0, long_number())] * 50 + [(40000, long_number())] * 50))
suite.add_many("15_envelope", [
    " 1 \n 0 \t 12345 \n",
    "1\n0 12345",
])
suite.skip("16_recursion", "the digit scan and euclid are flat loops")
suite.skip("17_memory", "one 250-character buffer is the whole state")
suite.skip("18_precision", "all arithmetic is exact integer remainder")
suite.skip("19_collision", "no hashing or keyed lookup is used")
suite.add_many("20_heuristic_trap", [
    document([(0, 8)]),
    document([(1, 10 ** 250 - 9)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
