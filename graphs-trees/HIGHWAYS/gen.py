from collections import deque
import os, random


def oracle(n, start, end, edges):
    adj = [[] for _ in range(n + 1)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    dist = [None] * (n + 1)
    dist[start] = 0
    queue = deque([start])
    in_queue = [False] * (n + 1)
    in_queue[start] = True
    while queue:
        u = queue.popleft()
        in_queue[u] = False
        du = dist[u]
        for v, w in adj[u]:
            nd = du + w
            if dist[v] is None or nd < dist[v]:
                dist[v] = nd
                if not in_queue[v]:
                    queue.append(v)
                    in_queue[v] = True
    return "NONE" if dist[end] is None else str(dist[end])


assert oracle(4, 1, 4, [(1, 2, 5), (3, 4, 5)]) == "NONE"
assert oracle(4, 1, 4, [(1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 2, 6)]) == "11"
assert oracle(2, 1, 1, [(1, 2, 7)]) == "0"


def write(name, cases):
    in_parts = [f"{len(cases)}\n"]
    out_parts = []
    for n, s, t, edges in cases:
        in_parts.append(f"{n} {len(edges)} {s} {t}\n")
        for u, v, w in edges:
            in_parts.append(f"{u} {v} {w}\n")
        out_parts.append(f"{oracle(n, s, t, edges)}\n")
    with open(f"in/{name}.txt", "w") as f:
        f.write("".join(in_parts))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(out_parts))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [
    (4, 1, 4, [(1, 2, 5), (3, 4, 5)]),
    (4, 1, 4, [(1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 2, 6)]),
])

write("2_edges", [
    (2, 1, 2, [(1, 2, 1000)]),
    (2, 1, 1, [(1, 2, 1000)]),
    (3, 1, 3, [(1, 2, 5), (1, 2, 2), (2, 3, 3)]),
    (5, 1, 5, [(1, 2, 1), (3, 4, 1)]),
])

wide_edges = [(i, i + 1, 1000) for i in range(1, 100000)] + [(1, 50000, 1000), (50000, 100000, 1000)]
write("3_wide", [(100000, 1, 100000, wide_edges)])

rng = random.Random(20261128)
rnd_cases = []
for _ in range(10):
    n = 5000
    m = 20000
    edges = [(rng.randint(1, n), rng.randint(1, n), rng.randint(1, 1000)) for _ in range(m)]
    rnd_cases.append((n, 1, n, edges))
write("4_random", rnd_cases)

io_edges = [(i, i + 1, (i % 1000) + 1) for i in range(1, 100000)]
write("5_io", [(100000, 1, 100000, io_edges)])

print("generated", len(rnd_cases), "random graphs")
