#!/usr/bin/env python3
import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def to_base_neg2(n):
    if n == 0:
        return "0"
    result = ""
    while n != 0:
        remainder = n % -2
        n = n // -2
        if remainder < 0:
            remainder += 2
            n += 1
        result = str(remainder) + result
    return result

def oracle_to_base_neg2(n):
    k = 1
    ans = []
    while n:
        if n % 2:
            ans.append('1')
            n -= k
        else:
            ans.append('0')
        n //= 2
        k = -k
    return ''.join(reversed(ans)) or '0'

assert oracle_to_base_neg2(0) == "0"
assert oracle_to_base_neg2(1) == "1"
assert oracle_to_base_neg2(2) == "110"
assert oracle_to_base_neg2(3) == "111"
assert oracle_to_base_neg2(6) == "11010"
assert oracle_to_base_neg2(-1) == "11"
assert oracle_to_base_neg2(-2) == "10"
assert oracle_to_base_neg2(-3) == "1101"
assert oracle_to_base_neg2(-5) == "1111"
assert oracle_to_base_neg2(2000000000) is not None
assert oracle_to_base_neg2(-2000000000) is not None

# 1_sample from the problem statement
with open("in/1_sample.txt", "w") as f:
    f.write("2\n")
with open("out/1_sample.out", "w") as f:
    f.write("110\n")

# 2_edges: boundary cases (each file one value)
edges = [0, 1, -1, 2, -2, 2147483647, -2147483648]
for i, v in enumerate(edges):
    with open(f"in/2_edge_{i}.txt", "w") as f:
        f.write(f"{v}\n")
    with open(f"out/2_edge_{i}.out", "w") as f:
        f.write(f"{oracle_to_base_neg2(v)}\n")

# 3_wide: extremes of the range
wide = [2000000000, -2000000000, 1999999999, -1999999999]
for i, v in enumerate(wide):
    with open(f"in/3_wide_{i}.txt", "w") as f:
        f.write(f"{v}\n")
    with open(f"out/3_wide_{i}.out", "w") as f:
        f.write(f"{oracle_to_base_neg2(v)}\n")

# 4_random: various values from a seeded rng
random.seed(42)
for i in range(50):
    v = random.randint(-2000000000, 2000000000)
    with open(f"in/4_rand_{i}.txt", "w") as f:
        f.write(f"{v}\n")
    with open(f"out/4_rand_{i}.out", "w") as f:
        f.write(f"{oracle_to_base_neg2(v)}\n")

# 5_io: stress with extreme values
io_vals = [-2000000000, 2000000000, -0, 1, -1, 357913941, -357913941]
for i, v in enumerate(io_vals):
    with open(f"in/5_io_{i}.txt", "w") as f:
        f.write(f"{v}\n")
    with open(f"out/5_io_{i}.out", "w") as f:
        f.write(f"{oracle_to_base_neg2(v)}\n")

assert to_base_neg2(0) == oracle_to_base_neg2(0)
assert to_base_neg2(1) == oracle_to_base_neg2(1)
assert to_base_neg2(-1) == oracle_to_base_neg2(-1)
assert to_base_neg2(2) == oracle_to_base_neg2(2)
for v in [-2000000000, 2000000000, -1, 0, 1, 12345, -12345, 357913941, -357913941]:
    assert to_base_neg2(v) == oracle_to_base_neg2(v), f"Mismatch at {v}: {to_base_neg2(v)} vs {oracle_to_base_neg2(v)}"