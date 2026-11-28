import os, random


def oracle(k, values):
    return sum(1 for v in values if v % k == 0)


assert oracle(3, [1, 51, 966369, 7, 9, 999996, 11]) == 4
assert oracle(5, [0, 5, 10, 11]) == 3


def write(name, k, values):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(values)} {k}\n" + "".join(f"{v}\n" for v in values))
    with open(f"out/{name}.out", "w") as f:
        f.write(f"{oracle(k, values)}\n")


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", 3, [1, 51, 966369, 7, 9, 999996, 11])

write("2_edges", [0, 1, 2, 10**9][0] if False else 1, [0, 1, 10**9])
write("2_edges_div", 10**9, [0, 1, 999999999, 10**9])

write("3_wide", 999999937, [0, 999999937, 999999936, 999999938] * 5000)

rng = random.Random(20261128)
rnd = [rng.randint(0, 10**9) for _ in range(50000)]
write("4_random", 97, rnd)

pattern = [100000007 * (i % 9) + 123456789 for i in range(1000)]
io_vals = [pattern[i % len(pattern)] for i in range(1000000)]
write("5_io", 100000007, io_vals)

print("generated", len(rnd), "random values")
