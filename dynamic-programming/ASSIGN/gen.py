#!/usr/bin/env python3
import math
import random
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent

SAMPLE_INPUT = """3
3
1 1 1
1 1 1
1 1 1
11
1 0 0 1 0 0 0 0 0 1 1
1 1 1 1 1 0 1 0 1 0 0
1 0 0 1 0 0 1 1 0 1 0
1 0 1 1 1 0 1 1 0 1 1
0 1 1 1 0 1 0 0 1 1 1
1 1 1 0 0 1 0 0 0 0 0
0 0 0 0 1 0 1 0 0 0 1
1 0 1 1 0 0 0 0 0 0 1
0 0 1 0 1 1 0 0 0 1 1
1 1 1 0 0 0 1 0 1 0 1
1 0 0 0 1 1 1 1 0 0 0
11
0 1 1 1 0 1 0 0 0 1 0
0 0 1 1 1 1 1 1 1 1 1
1 1 0 1 0 0 0 0 0 1 0
0 1 0 1 0 1 0 1 0 1 1
1 0 0 1 0 0 0 0 1 0 1
0 0 1 0 1 1 0 0 0 0 1
1 0 1 0 1 1 1 0 1 1 0
1 0 1 1 0 1 1 0 0 1 0
0 0 1 1 0 1 1 1 1 1 1
0 1 0 0 0 0 0 0 0 1 1
0 1 1 0 0 0 0 0 1 0 1
"""

SAMPLE_OUTPUT = "6\n7588\n7426\n"


def ryser(prefs, size):
    subsets = np.arange(1, 1 << size, dtype=np.uint64)
    parity = (np.bitwise_count(subsets).astype(np.uint8) + size) & 1
    signs = np.where(parity == 0, np.uint64(1), np.uint64(2**64 - 1))
    product = np.ones(subsets.size, dtype=np.uint64)
    for row in prefs:
        row_mask = 0
        for topic, liked in enumerate(row):
            if liked:
                row_mask |= 1 << topic
        product *= np.bitwise_count(subsets & np.uint64(row_mask)).astype(np.uint64)
    return int(np.sum(product * signs, dtype=np.uint64))


def brute(prefs, size):
    total = 0
    for order in __import__("itertools").permutations(range(size)):
        if all(prefs[student][topic] for student, topic in enumerate(order)):
            total += 1
    return total


def oracle(text):
    tokens = list(map(int, text.split()))
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        size = tokens[cursor]
        cursor += 1
        prefs = []
        for _ in range(size):
            prefs.append(tokens[cursor:cursor + size])
            cursor += size
        answers.append(str(ryser(prefs, size)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert ryser([[1] * 3 for _ in range(3)], 3) == 6
assert ryser([[1] * 8 for _ in range(8)], 8) == math.factorial(8)
assert ryser([[0] * 5 for _ in range(5)], 5) == 0
rng_check = random.Random(4242)
for _ in range(30):
    small = [[rng_check.randint(0, 1) for _ in range(6)] for _ in range(6)]
    assert ryser(small, 6) == brute(small, 6)


def write(name, cases):
    input_text = str(len(cases)) + "\n"
    for prefs in cases:
        input_text += str(len(prefs)) + "\n"
        input_text += "".join(" ".join(map(str, row)) + "\n" for row in prefs)
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


def dense(size, probability, rng):
    return [[1 if rng.random() < probability else 0 for _ in range(size)]
            for _ in range(size)]


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)

write("2_edges", [
    [[0]], [[1]], [[1, 0], [0, 1]], [[1, 1], [1, 1]],
    [[0, 0], [0, 0]], [[1] * 5 for _ in range(5)],
    [[0] * 20 for _ in range(20)],
    [[1 if row == topic else 0 for topic in range(20)] for row in range(20)],
])

rng = random.Random(20261129)
write("3_wide", [
    [[1] * 20 for _ in range(20)],
    dense(20, 0.9, rng),
    [[1 if row == topic else 0 for topic in range(20)] for row in range(20)],
    dense(20, 0.6, rng),
])

write("4_random", [dense(rng.randint(8, 20), rng.uniform(0.35, 0.9), rng)
                   for _ in range(12)])

write("5_io", [[[1] * 10 for _ in range(10)] for _ in range(80)])
