#!/usr/bin/env python3
import random
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent


def total_distance_slow(n, permutation):
    pos = [0] * n
    for idx, val in enumerate(permutation):
        pos[val - 1] = idx
    best = 10 ** 18
    for k in range(n):
        total = 0
        for v in range(n):
            delta = (pos[v] + k - v + n) % n
            total += min(delta, n - delta)
        if total < best:
            best = total
    return best


SAMPLE = """5
1 5 4 3 2
"""
SAMPLE_OUT = "6\n"

assert total_distance_slow(5, [1, 5, 4, 3, 2]) == 6


def oracle(text):
    tokens = [int(v) for v in text.split()]
    n = tokens[0]
    p = tokens[1:1 + n]
    result = total_distance_slow(n, p)
    return f"{result}\n"


assert oracle(SAMPLE) == SAMPLE_OUT

# Additional assertions
assert oracle("1\n1\n") == "0\n"
assert oracle("2\n1 2\n") == "0\n"
assert oracle("2\n2 1\n") == "0\n"
assert oracle("3\n1 2 3\n") == "0\n"
assert oracle("3\n3 2 1\n") == "2\n"


def generate_case(n, permutation):
    return f"{n}\n" + " ".join(str(x) for x in permutation) + "\n"


def write(name, text):
    (ROOT / "in" / f"{name}.txt").write_text(text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(text))


def build():
    rng = random.Random(20261202)

    # Edge cases
    edges = ""
    # Single child
    edges += generate_case(1, [1])
    # Two children, same order
    edges += generate_case(2, [1, 2])
    # Two children, swapped
    edges += generate_case(2, [2, 1])
    # Three children, reversed
    edges += generate_case(3, [3, 2, 1])
    # Monotonic
    edges += generate_case(10, list(range(1, 11)))
    # Reverse monotonic
    edges += generate_case(10, list(range(10, 0, -1)))
    write("2_edges", edges)

    # Wide cases: large n at extremes
    n_wide = 5000
    p_asc = list(range(1, n_wide + 1))
    p_desc = list(range(n_wide, 0, -1))
    write("3_wide", generate_case(n_wide, p_asc) + generate_case(n_wide, p_desc))

    # Random cases
    random_cases = ""
    for n in [50, 100, 200, 500, 1000, 2000]:
        p = list(range(1, n + 1))
        rng.shuffle(p)
        random_cases += generate_case(n, p)
    write("4_random", random_cases)

    # IO stress: many medium-sized cases to maximize output
    io_cases = ""
    for _ in range(1000):
        n = rng.randint(1, 100)
        p = list(range(1, n + 1))
        rng.shuffle(p)
        io_cases += generate_case(n, p)
    write("5_io", io_cases)


os.makedirs(ROOT / "in", exist_ok=True)
os.makedirs(ROOT / "out", exist_ok=True)
write("1_sample", SAMPLE)
build()