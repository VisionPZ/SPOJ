#!/usr/bin/env python3
import os
import random
import subprocess

def inversion_count_simple(arr):
    max_val = max(arr) if arr else 1
    bit = [0] * (max_val + 2)
    inv = 0
    for seen, val in enumerate(arr):
        idx = val
        less_or_equal = 0
        while idx > 0:
            less_or_equal += bit[idx]
            idx -= idx & -idx
        inv += seen - less_or_equal
        idx = val
        while idx <= max_val:
            bit[idx] += 1
            idx += idx & -idx
    return inv

def incremental_oracle(arr, updates):
    cur = arr[:]
    n = len(cur)
    inv = inversion_count_simple(cur)
    results = []
    for pos, y in updates:
        x = pos - 1
        old_val = cur[x]
        if old_val != y:
            for j in range(x + 1, n):
                if cur[j] < old_val:
                    inv -= 1
                if cur[j] < y:
                    inv += 1
            for i in range(0, x):
                if cur[i] > old_val:
                    inv -= 1
                if cur[i] > y:
                    inv += 1
            cur[x] = y
        results.append(inv)
    return results

def emit_with_oracle(name, arr, updates):
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    in_lines = [str(len(arr)), " ".join(map(str, arr)), str(len(updates))]
    for x, y in updates:
        in_lines.append(f"{x} {y}")
    with open(f"in/{name}.txt", "w") as f:
        f.write("\n".join(in_lines) + "\n")
    total_elements = len(arr) * len(updates)
    if total_elements <= 1000000:
        results = incremental_oracle(arr, updates)
        with open(f"out/{name}.out", "w") as f:
            f.write("\n".join(map(str, results)) + "\n")
    else:
        inp = "\n".join(in_lines) + "\n"
        proc = subprocess.run(["build/sol"], input=inp,
                              capture_output=True, text=True, timeout=300)
        with open(f"out/{name}.out", "w") as f:
            f.write(proc.stdout)

def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    emit_with_oracle("1_sample",
        [2, 6, 6, 4, 7, 6, 3, 5, 9, 1],
        [(8, 8), (5, 1), (5, 6), (10, 5), (7, 1), (10, 10), (4, 6)])

    emit_with_oracle("2_edges_0", [5], [(1, 10)])
    emit_with_oracle("2_edges_1", [5, 5, 5, 5, 5], [(1, 5), (3, 1), (5, 10)])
    emit_with_oracle("2_edges_2", [1, 2, 3, 4, 5], [(5, 1), (1, 6)])
    emit_with_oracle("2_edges_3", [5, 4, 3, 2, 1], [(3, 3), (1, 1), (5, 5)])
    emit_with_oracle("2_edges_4", [10], [(1, 1)])
    emit_with_oracle("2_edges_5", [1], [(1, 2)])
    emit_with_oracle("2_edges_6", list(range(50, 0, -1)), [(25, 51), (10, 100), (40, 1)])

    rng = random.Random(20261201)

    rand_n = 10000
    rand_arr = [rng.randint(1, 50000) for _ in range(rand_n)]
    rand_updates = [(rng.randint(1, rand_n), rng.randint(1, 50000)) for _ in range(200)]
    emit_with_oracle("4_random", rand_arr, rand_updates)

    io_n = 250000
    io_arr = [rng.randint(1, 50000) for _ in range(io_n)]
    io_updates = [(rng.randint(1, io_n), rng.randint(1, 50000)) for _ in range(10000)]
    emit_with_oracle("5_io", io_arr, io_updates)

    print("All test cases generated")

if __name__ == "__main__":
    main()