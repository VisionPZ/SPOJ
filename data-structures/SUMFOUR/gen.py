#!/usr/bin/env python3
import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)


def count_zero(rows):
    first = rows[0]
    second = rows[1]
    third = rows[2]
    fourth = rows[3]
    if len(first) <= 20:
        total = 0
        for a in first:
            for b in second:
                for c in third:
                    for d in fourth:
                        if a + b + c + d == 0:
                            total += 1
        return total
    pair_counts = {}
    for a in first:
        for b in second:
            pair_counts[a + b] = pair_counts.get(a + b, 0) + 1
    total = 0
    for c in third:
        for d in fourth:
            total += pair_counts.get(-(c + d), 0)
    return total


def write(name, rows):
    with open(f"in/{name}.txt", "w") as handle:
        handle.write(f"{len(rows[0])}\n")
        for i in range(len(rows[0])):
            handle.write(f"{rows[0][i]} {rows[1][i]} {rows[2][i]} {rows[3][i]}\n")
    with open(f"out/{name}.out", "w") as handle:
        handle.write(str(count_zero(rows)) + "\n")


rng = random.Random(7)
write("1_sample", [[1, -1, 1], [1, 1, -1], [-1, -1, 1], [1, -1, -1]])
write("2_edges", [[0], [0], [0], [0]])
write("2_small", [[1, 2, -3], [-1, 3, -2], [4, -5, 1], [-4, 0, 4]])
wide = [[rng.randint(-1000, 1000) for _ in range(200)] for _ in range(4)]
write("3_wide", wide)
random_rows = [[rng.randint(-50, 50) for _ in range(120)] for _ in range(4)]
write("4_random", random_rows)
io_rows = [[rng.randint(-1000000, 1000000) for _ in range(500)] for _ in range(4)]
write("5_io", io_rows)
print("gen.py wrote 6 cases")
