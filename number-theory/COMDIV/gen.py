import math, os, random


def oracle(a, b):
    g = math.gcd(a, b)
    count = 0
    root = math.isqrt(g)
    for d in range(1, root + 1):
        if g % d == 0:
            count += 1 if d * d == g else 2
    return count


assert oracle(100000, 100000) == 36
assert oracle(12, 24) == 6
assert oracle(747794, 238336) == 2
assert oracle(1, 1) == 1


def write(name, pairs):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"{oracle(a, b)}\n" for a, b in pairs))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [(100000, 100000), (12, 24), (747794, 238336)])

write("2_edges", [
    (1, 1),
    (1, 1000000),
    (999983, 999979),
    (720720, 720720),
    (1000000, 1000000),
])

write("3_wide", [(720720, 997920)] * 1000 + [(1000000, 500000)] * 1000)

rng = random.Random(20261128)
rnd = [(rng.randint(1, 1000000), rng.randint(1, 1000000)) for _ in range(5000)]
write("4_random", rnd)

pool = [(720720, 720720), (1000000, 500000), (999983, 999983), (12, 24)]
pool_ans = [oracle(a, b) for a, b in pool]
with open("in/5_io.txt", "w") as f:
    f.write("1000000\n")
    block = "".join(f"{a} {b}\n" for a, b in pool) * 250
    f.write(block * 1000)
with open("out/5_io.out", "w") as f:
    block_out = "".join(f"{ans}\n" for ans in pool_ans) * 250
    f.write(block_out * 1000)

print("generated", len(rnd), "random pairs")
