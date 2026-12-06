import os, random

MOD = 10007

def compute(n):
    if (n + 1) % MOD == 0:
        return 0
    exp = (n - 1) % (MOD - 1)
    return pow(n + 1, exp, MOD)

assert compute(1) == 1
assert compute(2) == 3
assert compute(3) == pow(4, 2, MOD)
assert compute(5) == pow(6, 4, MOD)
assert compute(10006) == 0
assert compute(20013) == 0
assert compute(30020) == 0

def write(name, ns):
    body = [f"{compute(n)}\n" for n in ns]
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(ns)}\n" + "".join(f"{n}\n" for n in ns))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(body))

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [1, 2])

write("2_edges", [
    1, 2, 3, 4, 5, 10, 100,
    10006, 20013, 30020,
    1000000,
])

rng = random.Random(20261202)
rnd = [rng.randint(1, 1000000) for _ in range(10)]
write("4_random", rnd)

write("5_io", [1000000 - k for k in range(20)])

print("generated", len(rnd), "random cases")