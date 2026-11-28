from functools import lru_cache
import os, random


def oracle(cap, items):
    n = len(items)
    if n * cap <= 20000:
        @lru_cache(maxsize=None)
        def solve(idx, rem):
            if idx == n:
                return 0
            best = solve(idx + 1, rem)
            w, v = items[idx]
            if w <= rem:
                cand = v + solve(idx + 1, rem - w)
                if cand > best:
                    best = cand
            return best

        return solve(0, cap)
    table = [[0] * (cap + 1) for _ in range(n + 1)]
    for i, (w, v) in enumerate(items, 1):
        row = table[i]
        prev = table[i - 1]
        for c in range(cap + 1):
            best = prev[c]
            if w <= c:
                cand = prev[c - w] + v
                if cand > best:
                    best = cand
            row[c] = best
    return table[n][cap]


assert oracle(4, [(1, 8), (2, 4), (3, 0), (2, 5), (2, 3)]) == 13
assert oracle(5, [(6, 100)]) == 0
assert oracle(10, [(5, 7), (5, 8)]) == 15


def write(name, cap, items):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{cap} {len(items)}\n" + "".join(f"{w} {v}\n" for w, v in items))
    with open(f"out/{name}.out", "w") as f:
        f.write(f"{oracle(cap, items)}\n")


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", 4, [(1, 8), (2, 4), (3, 0), (2, 5), (2, 3)])

write("2_edges", [(10, [(11, 100), (12, 200)])][0][0], [(11, 100), (12, 200)])
write("2_edges_zero", 1, [(1, 0), (1, 1)])

write("3_wide", 2000, [(1 + (i % 50), 1000 - (i % 97)) for i in range(2000)])

rng = random.Random(20261128)
rnd = [(rng.randint(1, 500), rng.randint(0, 1000)) for _ in range(2000)]
write("4_random", 2000, rnd)

write("5_io", 2000, [(rng.randint(1, 200), rng.randint(1, 1000)) for _ in range(2000)])

print("generated", len(rnd), "random items")
