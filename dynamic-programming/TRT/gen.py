import os, random


def oracle(values):
    n = len(values)
    dp = [[0] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = n * values[i]
    for length in range(2, n + 1):
        day = n - length + 1
        for l in range(n - length + 1):
            r = l + length - 1
            dp[l][r] = max(day * values[l] + dp[l + 1][r], day * values[r] + dp[l][r - 1])
    return dp[0][n - 1]


assert oracle([1, 3, 1, 5, 2]) == 43
assert oracle([10]) == 10
assert oracle([1, 2]) == 5


def write(name, values):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(values)}\n" + "".join(f"{v}\n" for v in values))
    with open(f"out/{name}.out", "w") as f:
        f.write(f"{oracle(values)}\n")


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [1, 3, 1, 5, 2])

write("2_edges", [
    1,
])
write("2_edges_two", [1, 1000])
write("2_edges_equal", [500] * 10)

write("3_wide", [1000 - (i % 997) for i in range(2000)])

rng = random.Random(20261128)
rnd = [rng.randint(1, 1000) for _ in range(2000)]
write("4_random", rnd)

write("5_io", [rng.randint(1, 1000) for _ in range(2000)])

print("generated", len(rnd), "random treats")
