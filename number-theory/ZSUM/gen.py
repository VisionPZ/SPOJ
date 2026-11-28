import os, random

MOD = 10000007


def oracle_direct_small(n, k):
    def z_val(m):
        return (sum(pow(i, k, MOD) for i in range(1, m + 1)) + sum(pow(i, i, MOD) for i in range(1, m + 1))) % MOD

    return (z_val(n) + z_val(n - 1) - 2 * z_val(n - 2)) % MOD


def oracle(n, k):
    return (pow(n, k, MOD) + 2 * pow(n - 1, k, MOD) + pow(n, n, MOD) + 2 * pow(n - 1, n - 1, MOD)) % MOD


assert oracle_direct_small(10, 3) == 4835897
assert oracle_direct_small(9, 31) == 2118762
assert oracle_direct_small(83, 17) == 2285275
assert oracle_direct_small(5, 2) == 3694
assert oracle(10, 3) == 4835897
assert oracle(5, 2) == 3694


def write(name, cases):
    with open(f"in/{name}.txt", "w") as f:
        f.write("".join(f"{n} {k}\n" for n, k in cases) + "0 0\n")
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"{oracle(n, k)}\n" for n, k in cases))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [(10, 3), (9, 31), (83, 17), (5, 2)])

write("2_edges", [
    (2, 1),
    (2, 999999),
    (10000007, 1),
    (10000008, 5),
    (199999999, 999999),
])

write("3_wide", [(199999999 - i, 999999 - i) for i in range(1000)])

rng = random.Random(20261128)
rnd = [(rng.randint(2, 199999999), rng.randint(1, 999999)) for _ in range(2000)]
write("4_random", rnd)

io_cases = [(199999999 - (i % 500), 999999 - (i % 500)) for i in range(10000)]
write("5_io", io_cases)

print("generated", len(rnd), "random pairs")
