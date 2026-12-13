#!/usr/bin/env python3
import bisect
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

SAMPLE = "3\n3 2 49\n9 1 100\n5 55 235\n"

LIMIT = 100000
MAX_K = 9999
MAX_VALUE = 9999999999


def build_buckets():
    smallest = list(range(LIMIT + 1))
    smallest[0] = 0
    smallest[1] = 0
    for value in range(2, math.isqrt(LIMIT) + 1):
        if smallest[value] != value:
            continue
        for multiple in range(value * value, LIMIT + 1, value):
            if smallest[multiple] == multiple:
                smallest[multiple] = value
    buckets = {}
    for value in range(1, LIMIT + 1):
        remaining = value
        count = 1
        while remaining > 1:
            prime = smallest[remaining]
            exponent = 0
            while remaining % prime == 0:
                remaining //= prime
                exponent += 1
            count *= 2 * exponent + 1
        buckets.setdefault(count, []).append(value)
    return buckets


BUCKETS = build_buckets()


def count_range(divisor_target, low, high):
    roots = BUCKETS.get(divisor_target)
    if not roots:
        return 0
    first = math.isqrt(low - 1) + 1
    last = math.isqrt(high)
    return bisect.bisect_right(roots, last) - bisect.bisect_left(roots, first)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        divisor_target = int(tokens[position])
        low = int(tokens[position + 1])
        high = int(tokens[position + 2])
        position += 3
        answers.append(str(count_range(divisor_target, low, high)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "4\n2\n1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for divisor_target, low, high in cases:
        text += f"{divisor_target} {low} {high}\n"
    return text


MAX_CASES = [(1001 + 2 * (index % 4500), MAX_VALUE - index, MAX_VALUE)
             for index in range(99999)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

BEST_K = max((key for key in BUCKETS if key <= MAX_K),
             key=lambda key: len(BUCKETS[key]))
MAX_OUTPUT = document([(BEST_K, 1, MAX_VALUE)] * 99999)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ODDDIV", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n3 1 1\n",
    "1\n3 1 4\n",
    "1\n3 4 4\n",
    "1\n5 1 16\n",
])
suite.add_many("03_boundary", [
    f"1\n3 1 {MAX_VALUE}\n",
    f"1\n9999 1 {MAX_VALUE}\n",
    f"1\n3 {MAX_VALUE} {MAX_VALUE}\n",
    f"1\n9999 {MAX_VALUE} {MAX_VALUE}\n",
    "1\n9 9999800001 9999800001\n",
    "1\n3 9999800002 9999999999\n",
])
suite.add_many("04_structured", [
    document([(3, 1, 100), (3, 100, 10000), (3, 10000, 1000000)]),
    document([(9, 1, 100), (9, 100, 10000), (9, 10000, 1000000)]),
    document([(5, 1, MAX_VALUE), (9, 1, MAX_VALUE), (15, 1, MAX_VALUE), (25, 1, MAX_VALUE)]),
    document([(45, 1, MAX_VALUE)] * 5),
    document([(3, 2, 3), (5, 3, 4), (3, 4, 5), (5, 5, 6), (3, 6, 7)]),
])
suite.add_many("05_adversarial", [
    f"1\n9997 1 {MAX_VALUE}\n",
    f"1\n9997 {MAX_VALUE} {MAX_VALUE}\n",
    "1\n9 9999800002 9999999999\n",
    document([(3, 9999800002, MAX_VALUE), (9, 9999800002, MAX_VALUE),
              (15, 9999800002, MAX_VALUE), (45, 9999800002, MAX_VALUE)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        divisor_target = 2 * rng.randrange(2, 5000) + 1
        low = rng.randint(1, MAX_VALUE)
        span = rng.choice([0, 1, 2, 10, 1000, 100000, MAX_VALUE])
        high = min(MAX_VALUE, low + rng.randint(0, span))
        cases.append((divisor_target, low, high))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for divisor_target in range(3, 20, 2):
        for low in (1, 2, 3, 4, 5, 9, 10, 15, 16, 17, 24, 25, 26, 35, 36, 49, 50, 64, 81, 100):
            for high in (low, low + 1, low + 5):
                cases.append((divisor_target, low, min(high, MAX_VALUE)))
    for index in range(0, len(cases), 60):
        yield f"g{index:04d}", document(cases[index:index + 60])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "interleaved_maxima", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "best_divisor_count", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 3  2  49 \n9 1 100\n 5 55 235 \n",
    "3\r\n3 2 49\r\n9 1 100\r\n5 55 235\r\n",
    "3\n\n3\t2\t49\n\n9 1 100\n5 55 235\n",
    "\n\n3\n3 2 49\n9 1 100\n5 55 235\n",
])
suite.add_many("11_state", [
    "4\n3 2 49\n3 2 49\n3 2 49\n3 2 49\n",
    "4\n3 2 49\n9 2 49\n3 2 49\n9 2 49\n",
    document([(9, 1, MAX_VALUE), (3, 1, MAX_VALUE),
              (9, 1, MAX_VALUE), (3, 1, MAX_VALUE)]),
])
suite.add_many("12_numeric", [
    f"1\n9999 1 {MAX_VALUE - 1}\n",
    f"1\n3 {MAX_VALUE - 1} {MAX_VALUE}\n",
    "1\n9 9999800001 9999800002\n",
    f"1\n45 1 {MAX_VALUE}\n",
])
suite.add("13_long_run", "prime_target_max_range",
          document([(3, 2, MAX_VALUE)] * 99999))
suite.add("14_extreme", "largest_target_max_range",
          document([(9999, 1, MAX_VALUE)] * 99999))
suite.add_many("15_envelope", [
    "2\n3 2 49\n9 1 100",
    "1\n3\t2\t49\n",
    "1\n0003 0002 0049\n",
    "1\n3 2 49 \n",
])
suite.skip("16_recursion", "the solution is an iterative sieve with no recursion anywhere")
suite.skip("17_memory", "the largest allocation is three arrays of 100001 ints, under two megabytes")
suite.add_many("18_precision", [
    "1\n9 9999800000 9999800002\n",
    "1\n3 9999600003 9999600005\n",
    "1\n3 9999600004 9999600004\n",
])
suite.skip("19_collision", "the solution indexes buckets by K, so no hash function exists to collide")
suite.add_many("20_heuristic_trap", [
    document([(9, 1, 1000)]),
    document([(15, 1, 100000), (45, 1, 100000)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
