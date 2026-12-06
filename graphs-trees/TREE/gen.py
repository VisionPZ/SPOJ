#!/usr/bin/env python3
import os, random, sys

sys.set_int_max_str_digits(0)

def compute_answer(child_count, tree_depth):
    cumulative = [1]
    for depth in range(1, tree_depth + 1):
        cumulative.append(1 + cumulative[-1] ** child_count)
    if tree_depth == 0:
        return 1
    return cumulative[tree_depth] - cumulative[tree_depth - 1]

def max_valid_depth(child_count):
    limit = 10 ** 200
    f_prev = 1
    for depth in range(1, 17):
        f_curr = 1 + f_prev ** child_count
        if depth == 1:
            ans = f_curr - 1
        else:
            ans = f_curr - f_prev
        if ans > limit:
            return depth - 1
        f_prev = f_curr
    return 16

assert compute_answer(2, 0) == 1
assert compute_answer(2, 1) == 1
assert compute_answer(2, 2) == 3
assert compute_answer(2, 3) == 21
assert compute_answer(3, 5) == 58871587162270592645034001
assert compute_answer(1, 16) == 1
print("Oracle self-check: OK", file=sys.stderr)

max_depths = {}
for n in range(1, 33):
    max_depths[n] = max_valid_depth(n)

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

rng = random.Random(20261201)

def write_case(name, pairs):
    with open(f"in/{name}.txt", "w") as f:
        for n, d in pairs:
            f.write(f"{n} {d}\n")
        f.write("0 0\n")
    with open(f"out/{name}.out", "w") as f:
        for n, d in pairs:
            ans = compute_answer(n, d)
            f.write(f"{n} {d} {ans}\n")

write_case("1_sample", [(2, 0), (2, 1), (2, 2), (2, 3), (3, 5)])

edges = []
edges.append((1, 0))
edges.append((1, 16))
for n in range(1, 33):
    edges.append((n, 0))
    edges.append((n, max_depths[n]))
write_case("2_edges", edges)

wide_pairs = []
for n in range(1, 33):
    md = max_depths[n]
    if md >= 1:
        wide_pairs.append((n, md))
for n in range(1, 33):
    md = max_depths[n]
    if md >= 1:
        wide_pairs.append((n, rng.randint(0, max(1, md - 1))))
write_case("3_wide", wide_pairs)

random_pairs = []
for _ in range(200):
    n = rng.randint(1, 32)
    md = max_depths[n]
    d = rng.randint(0, md) if md >= 0 else 0
    random_pairs.append((n, d))
write_case("4_random", random_pairs)

io_pairs = []
for _ in range(500):
    n = rng.randint(1, 32)
    md = max_depths[n]
    d = rng.randint(0, md) if md >= 0 else 0
    io_pairs.append((n, d))
io_pairs[0] = (32, max_depths[32])
io_pairs[-1] = (1, 0)
write_case("5_io", io_pairs)

print(f"generated 5 test files", file=sys.stderr)