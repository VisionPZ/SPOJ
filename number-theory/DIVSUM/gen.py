import math, os, random


def oracle(n):
    if n <= 1:
        return 0
    total = 1
    limit = math.isqrt(n)
    for d in range(2, limit + 1):
        if n % d == 0:
            total += d
            other = n // d
            if other != d:
                total += other
    return total


assert oracle(1) == 0
assert oracle(2) == 1
assert oracle(10) == 8
assert oracle(20) == 22
assert oracle(36) == 55


def write(name, cases):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(cases)}\n" + "".join(f"{n}\n" for n in cases))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"{oracle(n)}\n" for n in cases))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [2, 10, 20])

write("2_edges", [1, 2, 3, 4, 6, 9, 12, 25, 28, 36, 496, 499999, 500000])

write("3_wide", list(range(1, 2001)) + list(range(498001, 500001)))

rng = random.Random(20261128)
rnd = [rng.randint(1, 500000) for _ in range(5000)]
write("4_random", rnd)

pool = [rng.randint(1, 500000) for _ in range(500)]
io_cases = [pool[i % len(pool)] for i in range(200000)]
write("5_io", io_cases)

print("generated", len(rnd), "random queries")
