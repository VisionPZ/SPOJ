#!/usr/bin/env python3

import os
import random

MOD = 98777

def mod_pow(base, exp, mod):
    result = 1
    base %= mod
    while exp:
        if exp & 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp >>= 1
    return result

def solve_one(n):
    n_minus_1 = n - 1
    exp = n_minus_1 * n_minus_1
    return mod_pow(2, exp, MOD)

def make_test(name, cases):
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(cases)}\n")
        for n in cases:
            f.write(f"{n}\n")
    with open(f"out/{name}.txt", "w") as f:
        for n in cases:
            f.write(f"{solve_one(n)}\n")

make_test("1_sample", [3])
make_test("2_edges", [1, 2, 100, 1000000000, 1, 2, 500000000])
make_test("3_wide", [1, 1000000000, 999999999, 2, 500000000, 1000000000, 1, 1000000000])
random.seed(42)
rand_cases = [random.randint(1, 1000000000) for _ in range(48)]
make_test("4_random", rand_cases)

def brute_force(n):
    count = 0
    total = 1 << (n * n)
    for mask in range(total):
        valid = True
        for i in range(n):
            row_sum = 0
            col_sum = 0
            for j in range(n):
                bit_ij = (mask >> (i * n + j)) & 1
                bit_ji = (mask >> (j * n + i)) & 1
                row_sum ^= bit_ij
                col_sum ^= bit_ji
            if row_sum != 1 or col_sum != 1:
                valid = False
                break
        if valid:
            count += 1
    return count

for n in range(1, 5):
    bf = brute_force(n)
    formula = solve_one(n)
    assert bf % 98777 == formula
print("All brute-force checks pass for N=1..4")