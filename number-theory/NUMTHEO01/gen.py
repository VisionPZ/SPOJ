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

INDEX_BOUND = 8388700
BLOCK = 1024
SAMPLE = """3
5 7
10 231
1 1
"""
SAMPLE_OUT = """1
21
0
"""


def factorial_mod(factorial_index, modulus_value):
    if modulus_value <= 1:
        return 0
    if factorial_index >= modulus_value:
        return 0
    if factorial_index <= 4000:
        return math.factorial(factorial_index) % modulus_value
    product_value = 1
    low = 2
    while low <= factorial_index:
        high = min(low + BLOCK - 1, factorial_index)
        product_value = (product_value * (math.prod(range(low, high + 1)) % modulus_value)) % modulus_value
        if product_value == 0:
            return 0
        low = high + 1
    return product_value


def oracle(text):
    tokens = [int(token) for token in text.split()]
    if not tokens:
        return ""
    query_count = tokens[0]
    answers = []
    cursor = 1
    for _ in range(query_count):
        factorial_index = tokens[cursor]
        modulus_value = tokens[cursor + 1]
        cursor += 2
        answers.append(str(factorial_mod(factorial_index, modulus_value)))
    return "\n".join(answers) + "\n"


def make_input(pairs):
    return str(len(pairs)) + "\n" + "".join(f"{index} {modulus}\n" for index, modulus in pairs)


def covered_modulus(rng, exponent_limit=4):
    bases = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    value = 1
    while value * bases[0] < 10 ** 15:
        base = rng.choice(bases)
        exponent = rng.randint(1, exponent_limit)
        candidate = value * base ** exponent
        if candidate >= 10 ** 15:
            break
        value = candidate
        if rng.random() < 0.35:
            break
    return value


def make_random_block(rng, count):
    pairs = []
    for _ in range(count):
        style = rng.random()
        if style < 0.35:
            index = rng.randint(0, 4000)
            modulus = rng.randint(2, 10 ** 15 - 1)
        elif style < 0.6:
            index = rng.randint(0, 200000)
            modulus = rng.randint(2, 10 ** 9)
        elif style < 0.8:
            index = rng.randint(200000, INDEX_BOUND - 1)
            modulus = covered_modulus(rng)
        else:
            index = rng.randint(0, INDEX_BOUND - 1)
            modulus = rng.randint(2, index + 1)
        pairs.append((index, modulus))
    return make_input(pairs)


def exhaustive_blocks():
    pairs = [(index, modulus) for index in range(0, 7) for modulus in range(1, 9)]
    group_size = 14
    for start in range(0, len(pairs), group_size):
        group = pairs[start:start + group_size]
        yield f"g{start // group_size:02d}", make_input(group)


assert oracle(SAMPLE) == SAMPLE_OUT
assert factorial_mod(5, 7) == 1
assert factorial_mod(10, 231) == 21
assert factorial_mod(1, 1) == 0
assert factorial_mod(20, 999999999999999) == 902008176642432
for probe_index in range(0, 60):
    for probe_modulus in range(1, 40):
        assert factorial_mod(probe_index, probe_modulus) == math.factorial(probe_index) % probe_modulus

suite = Suite("NUMTHEO01", oracle, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n0 5\n",
    "1\n0 1\n",
    "1\n1 2\n",
    "1\n2 2\n",
    "1\n2 4\n",
    "1\n3 9\n",
    "2\n0 7\n1 7\n",
    "2\n0 2\n0 3\n",
    "3\n0 1\n1 1\n2 1\n",
    "3\n4 5\n5 6\n6 7\n",
])
suite.add_many("03_boundary", [
    "1\n8388699 999999999999989\n",
    "1\n8388699 999999999999999\n",
    "1\n8388699 8388699\n",
    "1\n8388699 1\n",
    "1\n0 999999999999999\n",
    "1\n8388698 999999999999989\n",
    "2\n8388699 2\n8388699 999999999999999\n",
])
suite.add_many("04_structured", [
    make_input([(100, 1000)] * 15),
    make_input([(index, index + 1) for index in range(1, 16)]),
    make_input([(index, index + 1) for index in range(15, 0, -1)]),
    make_input([(50, 97), (50, 98), (51, 97), (51, 98), (52, 99), (52, 100)]),
    make_input([(1000, 999999999999989), (1000, 2), (1000, 1000003), (1000, 999999999999999)]),
    make_input([(8388699 - step, 2 + step) for step in range(6)]),
    make_input([(17, 999999999999999), (18, 999999999999999), (19, 999999999999999), (20, 999999999999999)]),
])
suite.add_many("05_adversarial", [
    make_input([(8388699, 999999999999989), (8388699, 999999999999999), (8388699, 999999999999937), (8388699, 2), (8388699, 3)]),
    make_input([(8388699, 999999999999998), (8388699, 999999999999990), (8388699, 7), (8388699, 11)]),
    make_input([(1000, 994009), (1000, 994009 + 1), (1999, 994009), (8388699, 994009), (8388699, 999983)]),
    make_input([(100000, 999999999999989), (200000, 999999999999989), (300000, 999999999999989), (400000, 999999999999989)]),
])
suite.random_cases(make_random_block, seeds=16, per_seed=15)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "maxbytes", make_input([(8388699, 999999999999999)] * 15))
suite.add("09_max_output", "wide", make_input([(index, 999999999999989) for index in range(17, 32)]))
suite.add_many("10_format", [
    "3\r\n5 7\r\n10 231\r\n1 1\r\n",
    "3\n\n5 7\n\n10 231\n\n1 1\n\n",
    "  3  \n  5   7  \n\t10\t231\t\n 1 1 \n",
    "\n\n3\n5 7\n10 231\n1 1\n\n\n",
])
suite.add_many("11_state", [
    make_input([(10, 231)] * 15),
    make_input([(5, 7), (10, 231), (1, 1)] * 5),
    make_input([(10, 231), (231, 10), (10, 231), (231, 10)] * 3),
    make_input([(100, 999999999999989), (100, 999999999999999), (100, 999999999999989), (100, 999999999999989)]),
])
suite.add_many("12_numeric", [
    make_input([(9201, 999999999999989), (9200, 999999999999989), (100000, 999999999999989), (0, 999999999999999)]),
    make_input([(200000, 999999999999999), (300000, 999999999999999), (8388699, 999999999999999), (8388699, 999999999999989)]),
    make_input([(1000000, 999999999999989), (1000000, 1000000007), (1000000, 2)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
