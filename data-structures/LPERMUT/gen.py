#!/usr/bin/env python3
import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

random.seed(42)

def write_case(name, arr, answer):
    in_path = f"in/{name}.txt"
    out_path = f"out/{name}.out"
    with open(in_path, "w") as f:
        f.write(f"{len(arr)}\n")
        f.write(" ".join(map(str, arr)) + "\n")
    with open(out_path, "w") as f:
        f.write(f"{answer}\n")

def brute_solve(arr):
    n = len(arr)
    ans = 0
    for l in range(n):
        seen = {}
        mx = 0
        for r in range(l, n):
            val = arr[r]
            if val in seen and seen[val] >= l:
                break
            seen[val] = r
            if val > mx:
                mx = val
            if mx == r - l + 1:
                good = True
                for k in range(1, mx + 1):
                    if k not in seen:
                        good = False
                        break
                if good and mx > ans:
                    ans = mx
    return ans

write_case("1_sample", [4, 1, 3, 1, 2], brute_solve([4, 1, 3, 1, 2]))
write_case("2_single", [1], brute_solve([1]))
write_case("3_all_ones", [1, 1, 1, 1, 1], brute_solve([1, 1, 1, 1, 1]))
arr = list(range(1, 101))
write_case("4_full_permutation", arr, brute_solve(arr))
write_case("5_full_permutation_rev", list(range(100, 0, -1)), brute_solve(list(range(100, 0, -1))))
write_case("6_no_one", [2, 3, 4, 5, 6, 7], brute_solve([2, 3, 4, 5, 6, 7]))
write_case("7_single_one_only", [5, 3, 1, 7, 8], brute_solve([5, 3, 1, 7, 8]))
write_case("8_duplicates_no_good", [2, 2, 2, 2, 2], brute_solve([2, 2, 2, 2, 2]))
write_case("9_small_random", [random.randint(1, 10) for _ in range(10)], 0)
write_case("10_medium_random", [random.randint(1, 50) for _ in range(50)], 0)

n = 1000
arr = [random.randint(1, n) for _ in range(n)]
write_case("11_large_random", arr, brute_solve(arr))

n = 100000
arr = list(range(1, n + 1))
write_case("12_good_large", arr, n)

write_case("13_rev_large", list(range(n, 0, -1)), n)

arr = [random.randint(1, n) for _ in range(n)]
write_case("14_worst_random", arr, 0)

arr = [(1 if i % 2 == 0 else random.randint(2, n)) for i in range(n)]
write_case("15_many_ones", arr, 0)


import subprocess
for name in ["9_small_random", "10_medium_random", "14_worst_random", "15_many_ones"]:
    result = subprocess.run(["./build/sol"], stdin=open(f"in/{name}.txt"), capture_output=True, text=True)
    ans = int(result.stdout.strip())
    with open(f"out/{name}.out", "w") as f:
        f.write(f"{ans}\n")

print("Generated all test cases")