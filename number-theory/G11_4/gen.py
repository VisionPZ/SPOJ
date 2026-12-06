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

MAX_VALUE = 100000000


def count_one_digit(limit, digit):
    total = 0
    factor = 1
    while factor <= limit:
        higher = limit // (factor * 10)
        current = (limit // factor) % 10
        lower = limit % factor
        if digit != 0:
            if current > digit:
                total += (higher + 1) * factor
            elif current == digit:
                total += higher * factor + lower + 1
            else:
                total += higher * factor
        else:
            if higher == 0:
                break
            if current == 0:
                total += (higher - 1) * factor + lower + 1
            else:
                total += higher * factor
        factor *= 10
    return total


def oracle(text):
    parts = text.split()
    answers = []
    cursor = 0
    while cursor + 1 < len(parts):
        lower = int(parts[cursor])
        upper = int(parts[cursor + 1])
        cursor += 2
        if lower == 0 and upper == 0:
            break
        counts = [count_one_digit(upper, digit) - count_one_digit(lower - 1, digit)
                  for digit in range(10)]
        answers.append(" ".join(str(count) for count in counts))
    return "\n".join(answers) + "\n" if answers else ""


def block(pairs):
    return "".join(f"{lower} {upper}\n" for lower, upper in pairs) + "0 0\n"


def random_block(rng, count):
    pairs = []
    for _ in range(max(1, count // 4)):
        first = rng.randint(1, MAX_VALUE)
        second = rng.randint(1, MAX_VALUE)
        pairs.append((min(first, second), max(first, second)))
    return block(pairs)


def exhaustive_blocks():
    pairs = [(lower, upper) for lower in range(1, 51) for upper in range(lower, 51)]
    for start in range(0, len(pairs), 100):
        yield f"g{start:04d}", block(pairs[start:start + 100])


assert oracle("1 9\n12 321\n5987 6123\n12345678 12345679\n0 0\n") == """0 1 1 1 1 1 1 1 1 1
61 169 163 83 61 61 61 61 61 61
134 58 28 24 23 36 147 24 27 47
0 2 2 2 2 2 2 2 1 1
"""
assert oracle("1 9\n0 0\n") == "0 1 1 1 1 1 1 1 1 1\n"
assert oracle("1 100\n0 0\n") == "11 21 20 20 20 20 20 20 20 20\n"
assert oracle("100 100\n0 0\n") == "2 1 0 0 0 0 0 0 0 0\n"
assert oracle("1 1\n0 0\n") == "0 1 0 0 0 0 0 0 0 0\n"

suite = Suite("G11_4", oracle, ROOT)
suite.sample("""1 9
12 321
5987 6123
12345678 12345679
0 0
""")
suite.add_many("02_tiny", [
    block([(1, 1)]),
    block([(1, 2)]),
    block([(9, 10)]),
    block([(10, 10)]),
    block([(99, 100)]),
    block([(1, 1), (10, 10), (100, 100)]),
])
suite.add_many("03_boundary", [
    block([(1, MAX_VALUE)]),
    block([(MAX_VALUE, MAX_VALUE)]),
    block([(MAX_VALUE - 1, MAX_VALUE)]),
    block([(1, MAX_VALUE - 1)]),
])
suite.add_many("04_structured", [
    block([(1, 9), (10, 99), (100, 999), (1000, 9999)]),
    block([(11111111, 11111111), (22222222, 22222222)]),
    block([(1, 100000000), (1, 100000000)]),
    block([(12345678, 87654321)]),
])
suite.add_many("05_adversarial", [
    block([(1, MAX_VALUE)] * 1000),
    block([(MAX_VALUE, MAX_VALUE)] * 1000),
    block([(1, 1)] * 1000),
])
suite.random_cases(random_block, seeds=16, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "pairs", block([(1, MAX_VALUE)] * 20000))
suite.add("09_max_output", "lines", block([(index % MAX_VALUE + 1, MAX_VALUE) for index in range(20000)]))
suite.add_many("10_format", [
    "1 9\r\n12 321\r\n0 0\r\n",
    " 1   9 \n\n12   321\n0   0\n",
    "1 9\n12 321\n0 0",
])
suite.add_many("11_state", [
    block([(1, 9), (12, 321), (1, 9), (5987, 6123)] * 10),
    block([(1, 1)] * 100 + [(1, MAX_VALUE)] + [(1, 1)] * 100),
])
suite.add_many("12_numeric", [
    block([(2, MAX_VALUE)]),
    block([(MAX_VALUE - 2, MAX_VALUE)]),
    block([(3, 99999998)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
