import os, random

RESIDUES = [x for x in range(1, 1000) if (x ** 3) % 1000 == 888]


def oracle(k):
    block, offset = divmod(k - 1, len(RESIDUES))
    return block * 1000 + RESIDUES[offset]


assert RESIDUES == [192, 442, 692, 942]
assert oracle(1) == 192
assert oracle(2) == 442
assert oracle(5) == 1192
assert (oracle(1000) ** 3) % 1000 == 888


def write(name, cases):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(cases)}\n" + "".join(f"{k}\n" for k in cases))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"{oracle(k)}\n" for k in cases))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [1])

write("2_edges", [1, 2, 3, 4, 5, 10, 100, 10**12, 2 * 10**12 - 1, 2 * 10**12])

write("3_wide", [1, 2 * 10**12, 1234567890123, 1999999999999])

rng = random.Random(20261128)
rnd = [rng.randint(1, 2 * 10**12) for _ in range(1000)]
write("4_random", rnd)

io_cases = [2 * 10**12 - (i % 10000) for i in range(50000)]
write("5_io", io_cases)

print("generated", len(rnd), "random ranks")
