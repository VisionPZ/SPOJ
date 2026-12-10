from collections import Counter
import os, random


def oracle(values):
    counts = Counter(values)
    for val, cnt in counts.items():
        if cnt % 2 == 1:
            return val
    return 0


assert oracle([1, 8, 1]) == 8
assert oracle([42]) == 42
assert oracle([7, 3, 7, 3, 99]) == 99


def write(name, values):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(values)}\n" + "".join(f"{v}\n" for v in values))
    with open(f"out/{name}.out", "w") as f:
        f.write(f"{oracle(values)}\n")


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [1, 8, 1])

write("2_edges", [10**9])

rng = random.Random(20261128)
pairs = [rng.randint(1, 10**9) for _ in range(500)]
unique_val = 987654321
wide_vals = pairs + [unique_val] + pairs
rng.shuffle(wide_vals)
write("3_wide", wide_vals)

rnd_pairs = [rng.randint(1, 10**9) for _ in range(25000)]
rnd_unique = 123456789
rnd_vals = rnd_pairs + [rnd_unique] + rnd_pairs
rng.shuffle(rnd_vals)
write("4_random", rnd_vals)

io_pairs = [100000000 + i for i in range(249999)]
io_vals = io_pairs + [777777777] + io_pairs
write("5_io", io_vals)

print("generated", len(rnd_vals), "random pyanis")
