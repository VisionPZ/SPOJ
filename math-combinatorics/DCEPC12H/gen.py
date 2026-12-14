#!/usr/bin/env python3
import itertools
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n3 3\n"


def expected_score(n, k):
    if k % 2 == 0:
        return (n + 1, 2)
    below = (k - 1) // 2
    denominator = math.comb(n, k)
    numerator = 0
    for rank in range(1, n + 1):
        ways = math.comb(rank - 1, below) * math.comb(n - rank, below)
        numerator += rank * ways
    return (numerator, denominator)


def format_ratio(numerator, denominator):
    whole, remainder = divmod(numerator, denominator)
    scaled = remainder * 10000000
    fraction, rest = divmod(scaled, denominator)
    if rest * 2 >= denominator:
        fraction += 1
    if fraction == 10000000:
        fraction = 0
        whole += 1
    return f"{whole}.{fraction:07d}"


def brute(n, k):
    total = Fraction(0)
    count = 0
    for chosen in itertools.combinations(range(1, n + 1), k):
        if k % 2 == 1:
            median = Fraction(chosen[k // 2])
        else:
            median = Fraction(chosen[k // 2 - 1] + chosen[k // 2], 2)
        total += median
        count += 1
    return total / count


for size in range(1, 8):
    for chosen_count in range(1, min(size, 10) + 1):
        numerator, denominator = expected_score(size, chosen_count)
        assert Fraction(numerator, denominator) == brute(size, chosen_count), (size, chosen_count)


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        n = int(tokens[position])
        k = int(tokens[position + 1])
        position += 2
        numerator, denominator = expected_score(n, k)
        lines.append(format_ratio(numerator, denominator))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2.0000000\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, k in cases:
        text += f"{n} {k}\n"
    return text


MAX_INPUT = document([(100, 7)] * 500)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100, 2)] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DCEPC12H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2)]),
    document([(3, 2)]),
    document([(6, 3)]),
    document([(4, 3)]),
    document([(100, 2)]),
])
suite.add_many("03_boundary", [
    document([(2, 2), (3, 3), (5, 5), (7, 7)]),
    document([(100, 7), (100, 5), (100, 3), (100, 2)]),
    document([(100, 10), (100, 9)]),
    document([(1, 1)]),
])
suite.add_many("04_structured", [
    document([(100, k) for k in (2, 3, 5, 7)] * 2),
    document([(n, 3) for n in range(3, 101, 7)]),
    document([(n, 2) for n in range(2, 101, 7)]),
])
suite.add_many("05_adversarial", [
    document([(100, 7), (100, 5)]),
    document([(99, 7)]),
    document([(98, 2)]),
    document([(100, 10)]),
    document([(97, 3)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        n = rng.randint(2, 100)
        k = rng.choice([p for p in (2, 3, 5, 7) if p <= n])
        cases.append((n, k))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(n, k) for n in range(1, 13) for k in range(1, min(n, 10) + 1)]
    for index in range(0, len(cases), 12):
        yield f"g{index:03d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  3 \n",
    "1\r\n3 3\r\n",
    "1\n003 003\n",
    "1\n100\t7\n",
])
suite.add_many("11_state", [
    document([(3, 3), (5, 3), (3, 3)]),
    document([(5, 3), (3, 3)]),
    document([(100, 7), (100, 7)]),
])
suite.add_many("12_numeric", [
    document([(100, 7)]),
    document([(100, 5), (100, 3), (100, 2), (100, 10)]),
    document([(97, 7)]),
])
suite.add("13_long_run", "repeated_mid_cases", document([(99, 5)] * 500))
suite.add("14_extreme", "mixed_maxima", document([(100, 7)] * 250 + [(100, 5)] * 250))
suite.add_many("15_envelope", [
    "1\n8 3",
    "1\n3\t3\n",
    "1\r\n8 3\r\n",
    " 1 \n 3 3 \n",
])
suite.skip("16_recursion", "the closed form has no recursion or deep call chain")
suite.skip("17_memory", "the solution keeps only a handful of scalar variables")
suite.add("18_precision", "halves_and_integers", document([(100, 3), (100, 7), (99, 5), (97, 7)]))
suite.skip("19_collision", "no hashing, maps or keyed containers are involved")
suite.skip("20_heuristic_trap", "the answer follows from symmetry, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
