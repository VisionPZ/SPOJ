#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def oracle(n, adj):
    tree_edge_list = []
    seen = [False] * (n + 1)
    stack = [1]
    seen[1] = True
    while stack:
        cur = stack.pop()
        for nb in adj[cur]:
            if not seen[nb]:
                seen[nb] = True
                tree_edge_list.append((cur, nb))
                stack.append(nb)
    if not tree_edge_list:
        return "0\n"
    all_edges = []
    for u in range(1, n + 1):
        for v in adj[u]:
            if u < v:
                all_edges.append((u, v))
    m = len(all_edges)
    best = 10 ** 9

    def compute_diameter(tree_edges):
        tree_adj = [[] for _ in range(n + 1)]
        for u, v in tree_edges:
            tree_adj[u].append(v)
            tree_adj[v].append(u)
        diameter = 0
        for start in range(1, n + 1):
            dist = [-1] * (n + 1)
            stack = [(start, 0)]
            dist[start] = 0
            while stack:
                cur, d = stack.pop()
                for nb in tree_adj[cur]:
                    if dist[nb] == -1:
                        dist[nb] = d + 1
                        stack.append((nb, d + 1))
            for end_dist in dist[1:]:
                if end_dist > diameter:
                    diameter = end_dist
        return diameter

    from itertools import combinations
    for combo in combinations(range(m), n - 1):
        parent = list(range(n + 1))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        ok = True
        for idx in combo:
            u, v = all_edges[idx]
            ru, rv = find(u), find(v)
            if ru == rv:
                ok = False
                break
            parent[ru] = rv
        if not ok:
            continue
        root = find(1)
        for node in range(2, n + 1):
            if find(node) != root:
                ok = False
                break
        if not ok:
            continue
        tree_edges = [all_edges[idx] for idx in combo]
        d = compute_diameter(tree_edges)
        if d < best:
            best = d
    return str(best) + "\n"


def encode(n, adj):
    lines = ["1", str(n)]
    for u in range(1, n + 1):
        nb = adj[u]
        lines.append(f"{u} {len(nb)} " + " ".join(str(v) for v in nb))
    return "\n".join(lines) + "\n"


def write(name, n, adj):
    text = encode(n, adj)
    (ROOT / "in" / f"{name}.txt").write_text(text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(n, adj))


def sample():
    n = 4
    adj = [[] for _ in range(n + 1)]
    for u, v in [(1, 2), (1, 4), (2, 3), (2, 4), (3, 4)]:
        adj[u].append(v)
        adj[v].append(u)
    return n, adj


def random_connected_graph(rng, n):
    adj = [[] for _ in range(n + 1)]
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        adj[u].append(v)
        adj[v].append(u)
    extra = rng.randint(0, n)
    for _ in range(extra):
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if u >= v:
            continue
        if v not in adj[u]:
            adj[u].append(v)
            adj[v].append(u)
    return n, adj


def build():
    rng = random.Random(20261201)
    write("2_small", *random_connected_graph(rng, 4))
    write("3_medium", *random_connected_graph(rng, 6))
    write("4_random", *random_connected_graph(rng, 7))
    write("5_io", *random_connected_graph(rng, 8))
    big_n = 100
    big_adj = [[] for _ in range(big_n + 1)]
    for v in range(2, big_n + 1):
        u = rng.randint(1, v - 1)
        big_adj[u].append(v)
        big_adj[v].append(u)
    for _ in range(big_n * 3):
        u = rng.randint(1, big_n)
        v = rng.randint(1, big_n)
        if u >= v:
            continue
        if v not in big_adj[u]:
            big_adj[u].append(v)
            big_adj[v].append(u)
    big_text = encode(big_n, big_adj)
    Path("/tmp/MDST_big.txt").write_text(big_text)


n_sample, adj_sample = sample()
(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", n_sample, adj_sample)
build()