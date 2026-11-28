import os, random

MOD = 1000000007


def mat_mul(a, b):
    return [
        [(a[0][0] * b[0][0] + a[0][1] * b[1][0]) % MOD, (a[0][0] * b[0][1] + a[0][1] * b[1][1]) % MOD],
        [(a[1][0] * b[0][0] + a[1][1] * b[1][0]) % MOD, (a[1][0] * b[0][1] + a[1][1] * b[1][1]) % MOD],
    ]


def fib_matrix(k):
    if k <= 0:
        return 0
    res = [[1, 0], [0, 1]]
    base = [[1, 1], [1, 0]]
    exp = k - 1
    while exp > 0:
        if exp & 1:
            res = mat_mul(res, base)
        base = mat_mul(base, base)
        exp >>= 1
    return res[0][0]


def oracle(n, m):
    return (fib_matrix(m + 2) - fib_matrix(n + 1)) % MOD


assert oracle(0, 3) == 4
assert oracle(3, 5) == 10
assert oracle(10, 19) == 10857
assert oracle(0, 0) == 0


def write(name, cases):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(cases)}\n" + "".join(f"{n} {m}\n" for n, m in cases))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"{oracle(n, m)}\n" for n, m in cases))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [(0, 3), (3, 5), (10, 19)])

write("2_edges", [
    (0, 0),
    (0, 1),
    (1, 1),
    (10**9, 10**9),
    (0, 10**9),
    (999999990, 10**9),
])

write("3_wide", [(i, 10**9 - i) for i in range(1000)])

rng = random.Random(20261128)
rnd = []
for _ in range(1000):
    a = rng.randint(0, 10**9)
    b = rng.randint(a, 10**9)
    rnd.append((a, b))
write("4_random", rnd)

io_cases = [(10**9 - (i % 1000), 10**9) for i in range(20000)]
write("5_io", io_cases)

print("generated", len(rnd), "random ranges")
