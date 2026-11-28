import heapq, os, random


def oracle(k, heights):
    if k == 1:
        return 0
    ordered = heapq.nsmallest(len(heights), heights)
    return min(ordered[i + k - 1] - ordered[i] for i in range(len(ordered) - k + 1))


assert oracle(1, [2, 5, 4]) == 0
assert oracle(2, [5, 2, 4]) == 1
assert oracle(3, [3, 2, 5]) == 3


def write(name, cases):
    in_parts = [f"{len(cases)}\n"]
    out_parts = []
    for k, heights in cases:
        in_parts.append(f"{len(heights)} {k}\n")
        in_parts.append(" ".join(str(h) for h in heights) + "\n")
        out_parts.append(f"{oracle(k, heights)}\n")
    with open(f"in/{name}.txt", "w") as f:
        f.write("".join(in_parts))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(out_parts))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [
    (1, [2, 5, 4]),
    (2, [5, 2, 4]),
    (3, [3, 2, 5]),
])

write("2_edges", [
    (1, [10**9]),
    (2, [1, 10**9]),
    (4, [7, 7, 7, 7]),
    (3, [10**9, 1, 500, 10**9 - 1]),
])

write("3_wide", [(10000, [10**9 - i for i in range(20000)]) for _ in range(5)])

rng = random.Random(20261128)
rnd = []
for _ in range(30):
    n = rng.randint(1, 20000)
    k = rng.randint(1, n)
    rnd.append((k, [rng.randint(1, 10**9) for _ in range(n)]))
write("4_random", rnd)

io_cases = [(10000, [rng.randint(1, 10**9) for _ in range(20000)]) for _ in range(30)]
write("5_io", io_cases)

print("generated", len(rnd), "random cases")
