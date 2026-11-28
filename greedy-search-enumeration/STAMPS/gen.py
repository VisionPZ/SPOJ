import heapq, os, random


def oracle(need, offers):
    if sum(offers) < need:
        return "impossible"
    max_heap = [-x for x in offers]
    heapq.heapify(max_heap)
    total = 0
    used = 0
    while total < need:
        total += -heapq.heappop(max_heap)
        used += 1
    return str(used)


assert oracle(100, [27, 68, 39, 4, 51]) == "2"
assert oracle(100, [10]) == "impossible"
assert oracle(30, [10, 10, 10]) == "3"
assert oracle(1, [5]) == "1"


def write(name, cases):
    in_parts = [f"{len(cases)}\n"]
    out_parts = []
    for idx, (need, offers) in enumerate(cases, 1):
        in_parts.append(f"{need} {len(offers)}\n")
        in_parts.append(" ".join(str(x) for x in offers) + "\n")
        out_parts.append(f"Scenario #{idx}:\n{oracle(need, offers)}\n\n")
    with open(f"in/{name}.txt", "w") as f:
        f.write("".join(in_parts))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(out_parts))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [
    (100, [27, 68, 39, 4, 51]),
    (100, [10]),
    (30, [10, 10, 10]),
])

write("2_edges", [
    (1, [1]),
    (1, [0]),
    (1000000, [10000] * 100),
    (1000001, [10000] * 100),
    (10000, [1] * 999 + [10000]),
])

write("3_wide", [
    (5000000, [5000 + (i % 100) for i in range(1000)]),
    (10000000, [10000] * 1000),
    (10000001, [10000] * 1000),
])

rng = random.Random(20261128)
rnd = []
for _ in range(100):
    n = rng.randint(1, 1000)
    offers = [rng.randint(1, 10000) for _ in range(n)]
    need = rng.randint(1, sum(offers) + 500)
    rnd.append((need, offers))
write("4_random", rnd)

io_cases = [(1000, [100 + (i % 50) for i in range(200)]) for _ in range(1000)]
write("5_io", io_cases)

print("generated", len(rnd), "random scenarios")
