#!/usr/bin/env python3
from pathlib import Path
import random
import sys
from collections import deque

ROOT = Path(__file__).resolve().parent


def oracle(text):
    """Max flow with vertex splitting. Flow from source to 2, check if 2 units reach 1 and 3."""
    vals = [int(tok) for tok in text.split()]
    t = vals[0]
    pos = 1
    out = []
    for _ in range(t):
        V = vals[pos]
        E = vals[pos + 1]
        pos += 2
        N = 2 * V + 2
        source = 0
        sink = N - 1
        graph = [[] for _ in range(N)]

        def add_edge(fr, to, cap):
            graph[fr].append([to, cap, len(graph[to])])
            graph[to].append([fr, 0, len(graph[fr]) - 1])

        add_edge(source, 2, 2)
        add_edge(2, 2 + V, 2)
        for v in range(1, V + 1):
            if v in (1, 2, 3):
                continue
            add_edge(v, v + V, 1)
        for _ in range(E):
            u = vals[pos]
            v = vals[pos + 1]
            pos += 2
            if u <= 0 or v <= 0 or u > V or v > V:
                continue
            if u != 1 and u != 3:
                add_edge(u + V, v, 1)
            if v != 1 and v != 3:
                add_edge(v + V, u, 1)
        add_edge(1, sink, 1)
        add_edge(3, sink, 1)

        level = [0] * N
        it = [0] * N

        def bfs():
            for i in range(N):
                level[i] = -1
            level[source] = 0
            q = deque([source])
            while q:
                v = q.popleft()
                for to, cap, rev in graph[v]:
                    if cap > 0 and level[to] < 0:
                        level[to] = level[v] + 1
                        q.append(to)
            return level[sink] >= 0

        def dfs(v, f):
            if v == sink:
                return f
            for i in range(it[v], len(graph[v])):
                it[v] = i
                to, cap, rev = graph[v][i]
                if cap > 0 and level[v] < level[to]:
                    ret = dfs(to, min(f, cap))
                    if ret:
                        graph[v][i][1] -= ret
                        graph[to][rev][1] += ret
                        return ret
            return 0

        flow = 0
        while bfs():
            for i in range(N):
                it[i] = 0
            while True:
                pushed = dfs(source, 10**9)
                if not pushed:
                    break
                flow += pushed
        out.append("YES" if flow == 2 else "NO")
    return "\n".join(out) + "\n"


SAMPLE = "2\n3 3\n1 2\n2 3\n1 3\n3 1\n1 3\n"
SAMPLE_OUT = "YES\nNO\n"
result = oracle(SAMPLE)
assert result == SAMPLE_OUT, f"Sample mismatch: expected {repr(SAMPLE_OUT)}, got {repr(result)}"

assert oracle("1\n2 1\n1 2\n") == "NO\n"
assert oracle("1\n3 2\n1 2\n2 3\n") == "YES\n"
assert oracle("1\n3 2\n1 3\n2 3\n") == "NO\n"
assert oracle("1\n4 4\n1 2\n2 3\n3 4\n1 4\n") == "YES\n"
print("All assertions passed", file=sys.stderr)


def write_case(name, scenarios):
    parts = [f"{len(scenarios)}\n"]
    for V, edges in scenarios:
        parts.append(f"{V} {len(edges)}\n")
        parts.extend(f"{u} {v}\n" for u, v in edges)
    text = "".join(parts)
    (ROOT / "in" / f"{name}.txt").write_text(text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(text))


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

write_case("1_sample", [
    (3, [(1, 2), (2, 3), (1, 3)]),
    (3, [(1, 3)]),
])

write_case("2_edges", [
    (2, [(1, 2)]),
    (3, [(1, 2)]),
    (3, [(1, 2), (2, 3)]),
    (3, [(1, 2), (2, 3), (1, 3)]),
    (4, [(1, 2), (2, 3), (3, 4)]),
    (4, [(1, 2), (1, 4), (2, 3), (3, 4)]),
    (5, [(1, 2), (2, 5), (5, 3)]),
])

line = [(i, i + 1) for i in range(1, 3000)]
write_case("3_wide", [(3000, line)])

rng = random.Random(4242)
rand_scens = []
for s in range(10):
    V = rng.randint(5, 100)
    E = rng.randint(V, min(500, V * (V - 1) // 2))
    possible = [(i, j) for i in range(1, V + 1) for j in range(i + 1, V + 1)]
    chosen = rng.sample(possible, min(E, len(possible)))
    rand_scens.append((V, chosen))
write_case("4_random", rand_scens)

big_scens = []
for _ in range(10):
    V = 300
    chain = [(i, i + 1) for i in range(1, V)]
    extra = [(rng.randint(1, V), rng.randint(1, V)) for _ in range(100)]
    extra = [(u, v) for u, v in extra if u != v]
    big_scens.append((V, chain + extra))
write_case("5_io", big_scens)