#!/usr/bin/env python3
import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)


def compute_expected(side_count):
    harmonic = 0.0
    for i in range(1, side_count + 1):
        harmonic += 1.0 / i
    return side_count * harmonic


def format_expected(value):
    truncated = int(value * 100.0 + 0.5)
    integer_part = truncated // 100
    fractional_part = truncated % 100
    return f"{integer_part}.{fractional_part:02d}"


test_cases = [1, 6]
with open("in/1_sample.txt", "w") as f:
    f.write(f"{len(test_cases)}\n")
    for n in test_cases:
        f.write(f"{n}\n")
with open("out/1_sample.out", "w") as f:
    for n in test_cases:
        f.write(f"{format_expected(compute_expected(n))}\n")

test_cases = [1, 2, 1000]
with open("in/2_edges.txt", "w") as f:
    f.write(f"{len(test_cases)}\n")
    for n in test_cases:
        f.write(f"{n}\n")
with open("out/2_edges.out", "w") as f:
    for n in test_cases:
        f.write(f"{format_expected(compute_expected(n))}\n")

test_cases = list(range(1, 1001))
with open("in/3_wide.txt", "w") as f:
    f.write(f"{len(test_cases)}\n")
    for n in test_cases:
        f.write(f"{n}\n")
with open("out/3_wide.out", "w") as f:
    for n in test_cases:
        f.write(f"{format_expected(compute_expected(n))}\n")

random.seed(42)
test_cases = [random.randint(1, 1000) for _ in range(100)]
with open("in/4_random.txt", "w") as f:
    f.write(f"{len(test_cases)}\n")
    for n in test_cases:
        f.write(f"{n}\n")
with open("out/4_random.out", "w") as f:
    for n in test_cases:
        f.write(f"{format_expected(compute_expected(n))}\n")

test_cases = [1000] * 5
with open("in/5_io.txt", "w") as f:
    f.write(f"{len(test_cases)}\n")
    for n in test_cases:
        f.write(f"{n}\n")
with open("out/5_io.out", "w") as f:
    for n in test_cases:
        f.write(f"{format_expected(compute_expected(n))}\n")