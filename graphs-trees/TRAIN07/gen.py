#!/usr/bin/env python3
import random
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_case(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    edges = []
    pos = 2
    for _ in range(m):
        u = int(tokens[pos])
        v = int(tokens[pos + 1])
        c = int(tokens[pos + 2])
        pos += 3
        edges.append((u, v, c))
    return n, m, edges


def has_even_simple_cycle_bcc(n, adj):
    disc = [0] * (n + 1)
    low = [0] * (n + 1)
    parent = [0] * (n + 1)
    timer = 0
    edge_stack = []

    def check_component(comp_edges):
        if len(comp_edges) <= 1:
            return False
        verts = set()
        for a, b in comp_edges:
            verts.add(a)
            verts.add(b)
        if len(comp_edges) != len(verts):
            return True
        return len(comp_edges) % 2 == 0

    for start in range(1, n + 1):
        if disc[start] != 0:
            continue
        timer += 1
        disc[start] = low[start] = timer
        stack = [(start, 0)]
        while stack:
            u, idx = stack[-1]
            if idx < len(adj[u]):
                v = adj[u][idx]
                stack[-1] = (u, idx + 1)
                if disc[v] == 0:
                    parent[v] = u
                    edge_stack.append((u, v))
                    timer += 1
                    disc[v] = low[v] = timer
                    stack.append((v, 0))
                elif v != parent[u] and disc[v] < disc[u]:
                    edge_stack.append((u, v))
                    if disc[v] < low[u]:
                        low[u] = disc[v]
            else:
                stack.pop()
                p = parent[u]
                if p != 0:
                    if low[u] < low[p]:
                        low[p] = low[u]
                    if low[u] >= disc[p]:
                        comp = []
                        while True:
                            e = edge_stack.pop()
                            comp.append(e)
                            if e == (p, u):
                                break
                        if check_component(comp):
                            return True
    return False


def brute_force_oracle(text):
    n, m, edges = parse_case(text)
    tree_adj = [[] for _ in range(n + 1)]
    unpaved = []
    total_cost = 0
    for u, v, c in edges:
        if c == 0:
            tree_adj[u].append(v)
            tree_adj[v].append(u)
        else:
            unpaved.append((u, v, c))
            total_cost += c
    best_keep = 0
    k = len(unpaved)
    for mask in range(1 << k):
        keep_cost = 0
        for i in range(k):
            if (mask >> i) & 1:
                keep_cost += unpaved[i][2]
        if keep_cost <= best_keep:
            continue
        adj = [lst[:] for lst in tree_adj]
        for i in range(k):
            if (mask >> i) & 1:
                u, v, _ = unpaved[i]
                adj[u].append(v)
                adj[v].append(u)
        if not has_even_simple_cycle_bcc(n, adj):
            best_keep = keep_cost
    return str(total_cost - best_keep)


def oracle(text):
    n, m, edges = parse_case(text)
    tree_adj = [[] for _ in range(n + 1)]
    unpaved = []
    total_cost = 0
    deg = [0] * (n + 1)
    seen = set()
    for u, v, c in edges:
        assert 1 <= u <= n and 1 <= v <= n and u != v
        assert 0 <= c <= 10000
        key = (u, v) if u < v else (v, u)
        assert key not in seen, f"duplicate edge {key}"
        seen.add(key)
        deg[u] += 1
        deg[v] += 1
        assert deg[u] <= 10 and deg[v] <= 10, f"degree exceeded: {deg[u]} {deg[v]}"
        if c == 0:
            tree_adj[u].append(v)
            tree_adj[v].append(u)
        else:
            unpaved.append((u, v, c))
            total_cost += c

    parent = [0] * (n + 1)
    depth = [0] * (n + 1)
    parent_edge = [-1] * (n + 1)
    order = [1]
    parent[1] = -1
    edge_id = 0
    for u in order:
        for v in tree_adj[u]:
            if v != parent[u]:
                assert parent[v] == 0, "cycle in paved edges"
                parent[v] = u
                depth[v] = depth[u] + 1
                parent_edge[v] = edge_id
                edge_id += 1
                order.append(v)
    assert len(order) == n, "paved edges must form a spanning tree"
    assert edge_id == n - 1

    rows = []
    cols = []
    weights = []
    var_idx = 0
    for u, v, c in unpaved:
        if (depth[u] & 1) != (depth[v] & 1):
            continue
        a, b = u, v
        while depth[a] > depth[b]:
            rows.append(parent_edge[a])
            cols.append(var_idx)
            a = parent[a]
        while depth[b] > depth[a]:
            rows.append(parent_edge[b])
            cols.append(var_idx)
            b = parent[b]
        while a != b:
            rows.append(parent_edge[a])
            cols.append(var_idx)
            a = parent[a]
            rows.append(parent_edge[b])
            cols.append(var_idx)
            b = parent[b]
        weights.append(float(c))
        var_idx += 1

    if var_idx == 0:
        return str(total_cost)

    if var_idx == 1:
        return str(total_cost - int(weights[0]))

    obj = -np.array(weights, dtype=np.float64)
    data = np.ones(len(rows), dtype=np.float64)
    mat = csc_matrix((data, (rows, cols)), shape=(n - 1, var_idx))
    constraints = LinearConstraint(mat, -np.inf, 1.0)
    integrality = np.ones(var_idx, dtype=np.int8)
    bounds = Bounds(0.0, 1.0)
    res = milp(
        c=obj,
        integrality=integrality,
        bounds=bounds,
        constraints=constraints,
        options={"mip_rel_gap": 0.0, "presolve": True},
    )
    assert res.success, f"milp failed: {res.message}"
    sol = np.rint(res.x).astype(np.int64)
    assert np.all((sol == 0) | (sol == 1))
    assert np.all(mat.dot(sol) <= 1)
    best_keep = int(np.dot(sol, np.array(weights, dtype=np.int64)))
    return str(total_cost - best_keep)


def format_case(n, edges):
    lines = [f"{n} {len(edges)}"]
    for u, v, c in edges:
        lines.append(f"{u} {v} {c}")
    return "\n".join(lines) + "\n"


def tree_depths(n, tree_edges):
    adj = [[] for _ in range(n + 1)]
    for u, v in tree_edges:
        adj[u].append(v)
        adj[v].append(u)
    depth = [-1] * (n + 1)
    depth[1] = 0
    order = [1]
    for u in order:
        for v in adj[u]:
            if depth[v] == -1:
                depth[v] = depth[u] + 1
                order.append(v)
    return depth


def build_bipartite_max(n=1000, cost=10000):
    edges = []
    for i in range(1, n):
        edges.append((i, i + 1, 0))
    half = n // 2
    odds = [2 * i + 1 for i in range(half)]
    evens = [2 * i + 2 for i in range(half)]
    for shift in range(1, 9):
        for i in range(half):
            edges.append((odds[i], evens[(i + shift) % half], cost))
    edges.append((odds[0], evens[half - 1], cost))
    return format_case(n, edges)


def build_path_odd_heavy(n=1000, cost_fn=None, max_extra=4001, seed=0):
    if cost_fn is None:
        cost_fn = lambda i, u, v: 10000
    rng = random.Random(seed)
    tree = [(i, i + 1) for i in range(1, n)]
    seen = {(i, i + 1) for i in range(1, n)}
    deg = [0] * (n + 1)
    for u, v in tree:
        deg[u] += 1
        deg[v] += 1
    odds = [i for i in range(1, n + 1) if i % 2 == 1]
    evens = [i for i in range(1, n + 1) if i % 2 == 0]
    edges = [(u, v, 0) for u, v in tree]
    added = 0

    def add_group(nodes, limit_edges):
        nonlocal added
        for step in range(1, len(nodes)):
            if added >= limit_edges:
                return
            for i in range(len(nodes)):
                if added >= limit_edges:
                    return
                u = nodes[i]
                v = nodes[(i + step) % len(nodes)]
                if u == v:
                    continue
                if deg[u] >= 10 or deg[v] >= 10:
                    continue
                key = (u, v) if u < v else (v, u)
                if key in seen:
                    continue
                seen.add(key)
                deg[u] += 1
                deg[v] += 1
                edges.append((u, v, cost_fn(added, u, v)))
                added += 1

    half_extra = (max_extra - 1) // 2
    add_group(odds, half_extra)
    add_group(evens, half_extra * 2)
    if added < max_extra:
        for u in odds:
            if deg[u] >= 10:
                continue
            for v in evens:
                if deg[v] >= 10:
                    continue
                key = (u, v) if u < v else (v, u)
                if key not in seen:
                    seen.add(key)
                    deg[u] += 1
                    deg[v] += 1
                    edges.append((u, v, cost_fn(added, u, v)))
                    added += 1
                    break
            if added >= max_extra:
                break
    return format_case(n, edges)


def build_path_long_span(n=1000, cost_fn=None, target_extra=3200):
    if cost_fn is None:
        cost_fn = lambda i, u, v: 5000 + (i * 97) % 5000
    tree = [(i, i + 1) for i in range(1, n)]
    seen = {(i, i + 1) for i in range(1, n)}
    deg = [0] * (n + 1)
    for u, v in tree:
        deg[u] += 1
        deg[v] += 1
    edges = [(u, v, 0) for u, v in tree]
    added = 0
    for shift in range(2, n, 2):
        if added >= target_extra:
            break
        for i in range(1, n // 2 + 1):
            if added >= target_extra:
                break
            u = i
            v = n - ((i - 1 + shift) % (n // 2))
            if (u % 2) != (v % 2):
                v -= 1
                if v < n // 2 + 1:
                    continue
            if u == v or deg[u] >= 10 or deg[v] >= 10:
                continue
            key = (u, v) if u < v else (v, u)
            if key in seen:
                continue
            seen.add(key)
            deg[u] += 1
            deg[v] += 1
            edges.append((u, v, cost_fn(added, u, v)))
            added += 1
    return format_case(n, edges)


def build_max_degree_tree(n=1000, extra=1200, cost_mode="varied", seed=42):
    rng = random.Random(seed)
    tree = []
    seen = set()
    deg = [0] * (n + 1)
    next_id = 2
    queue = [1]
    qpos = 0
    while next_id <= n:
        u = queue[qpos]
        qpos += 1
        cap = 10 - deg[u]
        for _ in range(cap):
            if next_id > n:
                break
            v = next_id
            next_id += 1
            tree.append((u, v))
            seen.add((u, v))
            deg[u] += 1
            deg[v] += 1
            queue.append(v)
    depth = tree_depths(n, tree)
    avail_even = [u for u in range(1, n + 1) if deg[u] < 10 and depth[u] % 2 == 0]
    avail_odd = [u for u in range(1, n + 1) if deg[u] < 10 and depth[u] % 2 == 1]
    edges = [(u, v, 0) for u, v in tree]
    added = 0
    rng.shuffle(avail_even)
    rng.shuffle(avail_odd)
    attempts = 0
    while added < extra and attempts < extra * 30:
        attempts += 1
        if rng.random() < 0.85:
            pool = avail_odd if rng.random() < 0.7 and len(avail_odd) >= 2 else avail_even
            if len(pool) < 2:
                continue
            u = pool[rng.randrange(len(pool))]
            v = pool[rng.randrange(len(pool))]
        else:
            if not avail_odd or not avail_even:
                continue
            u = avail_odd[rng.randrange(len(avail_odd))]
            v = avail_even[rng.randrange(len(avail_even))]
        if u == v or deg[u] >= 10 or deg[v] >= 10:
            continue
        key = (u, v) if u < v else (v, u)
        if key in seen:
            continue
        seen.add(key)
        deg[u] += 1
        deg[v] += 1
        if cost_mode == "max":
            c = 10000
        elif cost_mode == "one":
            c = 1
        else:
            c = rng.randint(1, 10000)
        edges.append((u, v, c))
        added += 1
    return format_case(n, edges)


def build_max_degree_tree_deterministic(n=1000, extra=3800, cost_val=10000):
    tree = []
    seen = set()
    deg = [0] * (n + 1)
    next_id = 2
    queue = [1]
    qpos = 0
    while next_id <= n:
        u = queue[qpos]
        qpos += 1
        cap = 10 - deg[u]
        for _ in range(cap):
            if next_id > n:
                break
            v = next_id
            next_id += 1
            tree.append((u, v))
            seen.add((u, v))
            deg[u] += 1
            deg[v] += 1
            queue.append(v)
    depth = tree_depths(n, tree)
    leaves_even = [u for u in range(1, n + 1) if deg[u] == 1 and depth[u] % 2 == 0]
    leaves_odd = [u for u in range(1, n + 1) if deg[u] == 1 and depth[u] % 2 == 1]
    edges = [(u, v, 0) for u, v in tree]
    added = 0
    for pool in (leaves_odd, leaves_even):
        k = len(pool)
        for shift in range(1, 10):
            if added >= extra:
                break
            for i in range(k):
                if added >= extra:
                    break
                u = pool[i]
                v = pool[(i + shift) % k]
                if u == v or deg[u] >= 10 or deg[v] >= 10:
                    continue
                key = (u, v) if u < v else (v, u)
                if key in seen:
                    continue
                seen.add(key)
                deg[u] += 1
                deg[v] += 1
                edges.append((u, v, cost_val))
                added += 1
    return format_case(n, edges)


def build_random_case(rng, per_seed=200):
    mode = rng.randrange(5)
    if mode == 0:
        n = rng.randint(5, 25)
        max_extra = rng.randint(0, min(60, n * 3))
    elif mode == 1:
        n = rng.randint(25, 80)
        max_extra = rng.randint(10, min(180, n * 3))
    elif mode == 2:
        n = rng.randint(80, 180)
        max_extra = rng.randint(50, min(320, n * 3))
    elif mode == 3:
        n = rng.randint(10, 40)
        max_extra = rng.randint(10, min(90, n * 3))
    else:
        n = rng.randint(15, 60)
        max_extra = rng.randint(15, min(150, n * 3))

    tree = []
    seen = set()
    deg = [0] * (n + 1)
    available = [1]
    tree_deg_cap = rng.choice([2, 3, 4, 6, 9, 10])
    for v in range(2, n + 1):
        u = available[rng.randrange(len(available))]
        tree.append((u, v))
        key = (u, v) if u < v else (v, u)
        seen.add(key)
        deg[u] += 1
        deg[v] += 1
        if deg[u] >= tree_deg_cap:
            available.remove(u)
        available.append(v)

    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    mapped_tree = [(perm[u - 1], perm[v - 1]) for u, v in tree]
    seen = {(u, v) if u < v else (v, u) for u, v in mapped_tree}
    deg = [0] * (n + 1)
    for u, v in mapped_tree:
        deg[u] += 1
        deg[v] += 1

    depth = tree_depths(n, mapped_tree)
    edges = [(u, v, 0) for u, v in mapped_tree]

    open_nodes = [u for u in range(1, n + 1) if deg[u] < 10]
    same_prob = rng.choice([0.0, 0.5, 0.85, 1.0])
    small_cost = rng.choice([True, False])
    added = 0
    for _ in range(max_extra * 6):
        if added >= max_extra or len(open_nodes) < 2:
            break
        u = open_nodes[rng.randrange(len(open_nodes))]
        v = open_nodes[rng.randrange(len(open_nodes))]
        if u == v or deg[u] >= 10 or deg[v] >= 10:
            continue
        if rng.random() < same_prob and (depth[u] & 1) != (depth[v] & 1):
            continue
        key = (u, v) if u < v else (v, u)
        if key in seen:
            continue
        seen.add(key)
        deg[u] += 1
        deg[v] += 1
        if deg[u] >= 10:
            open_nodes.remove(u)
        if deg[v] >= 10 and v in open_nodes:
            open_nodes.remove(v)
        c = rng.randint(1, 10) if small_cost else rng.randint(1, 10000)
        edges.append((u, v, c))
        added += 1

    if rng.random() < 0.5:
        rng.shuffle(edges)
    return format_case(n, edges)


def build_exhaustive_cases():
    cases = []
    tree_defs = [
        ("p3", 3, [(1, 2), (2, 3)], [(1, 3)]),
        ("p4", 4, [(1, 2), (2, 3), (3, 4)], [(1, 3), (2, 4), (1, 4)]),
        ("s4", 4, [(1, 2), (1, 3), (1, 4)], [(2, 3), (2, 4), (3, 4)]),
    ]
    for label, n, tree, candidates in tree_defs:
        k = len(candidates)
        for mask in range(1 << k):
            edges = [(u, v, 0) for u, v in tree]
            for i in range(k):
                if (mask >> i) & 1:
                    u, v = candidates[i]
                    edges.append((u, v, i + 1))
            cases.append((f"{label}_m{mask}", format_case(n, edges)))
    return cases


def main():
    sample1 = """5 8
2 1 0
3 2 0
4 3 0
5 4 0
1 3 2
3 5 2
2 4 5
2 5 1
"""
    sample2 = """9 14
1 2 0
1 3 0
2 3 14
2 6 15
3 4 0
3 5 0
3 6 12
3 7 13
4 6 10
5 6 0
5 7 0
5 8 0
6 9 11
8 9 0
"""
    assert oracle(sample1) == "5"
    assert brute_force_oracle(sample1) == "5"
    assert oracle(sample2) == "48"
    assert brute_force_oracle(sample2) == "48"
    assert oracle(format_case(2, [(1, 2, 0)])) == "0"
    assert brute_force_oracle(format_case(2, [(1, 2, 0)])) == "0"

    for label, text in build_exhaustive_cases():
        assert oracle(text) == brute_force_oracle(text), f"mismatch on {label}"

    root = Path(__file__).resolve().parent
    suite = Suite(
        "TRAIN07",
        oracle,
        root,
        level=2,
        max_input_bytes=64944,
        max_output_bytes=9,
    )

    suite.sample(sample1)
    suite.add("01_sample", "sample2", sample2)

    suite.add("02_tiny", "n2_tree", format_case(2, [(1, 2, 0)]))
    suite.add("02_tiny", "n3_tree", format_case(3, [(1, 3, 0), (2, 3, 0)]))
    suite.add("02_tiny", "n3_tri", format_case(3, [(1, 2, 0), (2, 3, 0), (1, 3, 2)]))
    suite.add("02_tiny", "n4_even", format_case(4, [(1, 2, 0), (2, 3, 0), (3, 4, 0), (1, 4, 7)]))
    suite.add("02_tiny", "n4_disjoint_none", format_case(4, [(1, 2, 0), (2, 3, 0), (3, 4, 0), (1, 3, 5), (2, 4, 6)]))

    suite.add("03_boundary", "c_min_1_star", format_case(11, [(1, i, 0) for i in range(2, 12)] + [(2, 3, 1), (3, 4, 1), (4, 5, 1), (5, 6, 1), (6, 7, 1), (7, 8, 1), (8, 9, 1), (9, 10, 1), (10, 11, 1), (11, 2, 1)]))
    suite.add("03_boundary", "c_max_10000_tri", format_case(3, [(1, 2, 0), (2, 3, 0), (1, 3, 10000)]))
    suite.add("03_boundary", "root_deg10_pairs", format_case(11, [(1, i, 0) for i in range(2, 12)] + [(2, 4, 100), (3, 5, 200), (4, 6, 300), (5, 7, 400), (6, 8, 500), (7, 9, 600), (8, 10, 700), (9, 11, 800), (10, 2, 900)]))
    suite.add("03_boundary", "n1000_tree_only", format_case(1000, [(i, i + 1, 0) for i in range(1, 1000)]))
    suite.add("03_boundary", "root_full_10_children", build_max_degree_tree_deterministic(11, 30, 10000))

    suite.add("04_structured", "vertex_disjoint_tris", format_case(19, [(i, i + 1, 0) for i in range(1, 19)] + [(2 * k + 1, 2 * k + 3, 100 + k) for k in range(9)]))
    suite.add("04_structured", "chain_overlapping_odd", format_case(21, [(i, i + 1, 0) for i in range(1, 21)] + [(i, i + 2, 50 + (i % 7)) for i in range(1, 20)]))
    suite.add("04_structured", "all_even_cycles", format_case(20, [(i, i + 1, 0) for i in range(1, 20)] + [(i, i + 3, 1234) for i in range(1, 18)]))
    suite.add("04_structured", "binary_tree_chords", build_max_degree_tree(63, 120, "varied", seed=77))
    suite.add("04_structured", "multi_star_leaves", format_case(18, [(1, i, 0) for i in range(2, 10)] + [(2, i, 0) for i in range(10, 19)] + [(10, 11, 5), (11, 12, 6), (12, 13, 7), (13, 14, 8), (14, 15, 9), (15, 16, 10), (16, 17, 11), (17, 18, 12), (18, 10, 13), (3, 10, 14), (4, 11, 15), (5, 12, 16), (6, 13, 17)]))
    suite.add("04_structured", "caterpillar_same_cost", format_case(30, [(i, i + 1, 0) for i in range(1, 20)] + [(i * 2, 20 + i, 0) for i in range(1, 11)] + [(20 + i, 20 + i + 1, 999) for i in range(1, 10)]))

    suite.add("05_adversarial", "path_odd_4001", build_path_odd_heavy(1000, lambda i, u, v: 5000 + (i * 131) % 5000, 4001))
    suite.add("05_adversarial", "max_deg_tree_chords", build_max_degree_tree_deterministic(1000, 3800, 10000))
    suite.add("05_adversarial", "nested_single_root", format_case(11, [(1, i, 0) for i in range(2, 12)] + [(i, j, (i * 37 + j * 13) % 10000 + 1) for i in range(2, 12) for j in range(i + 1, 12) if j - i <= 4]))

    suite.random_cases(build_random_case, seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive_cases)

    suite.add("08_max_input", "bipartite_64944b", build_bipartite_max(1000, 10000))
    suite.add("09_max_output", "bipartite_40010000", build_bipartite_max(1000, 9999))

    suite.add("10_format", "blank_lines_spaces", "\n\n  5   8  \n\n2 1 0\n\n  3\t2\t0\n4 3 0\n5 4 0\n1 3 2\n3 5 2\n2 4 5\n2 5 1\n\n")
    suite.add("10_format", "crlf_sample2", sample2.replace("\n", "\r\n"), expected=oracle(sample2) + "\n", raw=True)

    suite.add("11_state", "repeat_sample1_copy", " 5 8 \n2 1 0\n3 2 0\n4 3 0\n5 4 0\n1 3 2\n3 5 2\n2 4 5\n2 5 1\n")
    suite.add("11_state", "reordered_edges", format_case(9, [
        (6, 9, 11), (8, 9, 0), (4, 6, 10), (1, 2, 0), (2, 3, 14),
        (5, 8, 0), (3, 7, 13), (3, 4, 0), (1, 3, 0), (2, 6, 15),
        (5, 6, 0), (3, 6, 12), (5, 7, 0), (3, 5, 0),
    ]))

    suite.add("12_numeric", "all_unpaved_max_cost", format_case(10, [(i, i + 1, 0) for i in range(1, 10)] + [(i, i + 3, 10000) for i in range(1, 8)]))
    suite.add("12_numeric", "min_cost_1_large", build_bipartite_max(1000, 1))
    suite.add("12_numeric", "mixed_extremes", build_path_odd_heavy(200, lambda i, u, v: 1 if i % 2 == 0 else 10000, 500))

    suite.add("13_long_run", "long_span_1000", build_path_long_span(1000, lambda i, u, v: 10000 - (i % 500), 3000))
    suite.add("13_long_run", "dense_deg9_dp", build_max_degree_tree(1000, 2000, "varied", seed=999))

    suite.add("14_extreme", "max_n_m_c_tree", build_max_degree_tree_deterministic(1000, 4001, 10000))

    suite.add("15_envelope", "no_trailing_nl", sample1.rstrip("\n"), expected=oracle(sample1) + "\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "005 008\n02 01 000\n03 02 0\n04 03 0\n05 04 0\n01 03 00002\n03 05 002\n02 04 005\n02 05 001\n")
    suite.add("15_envelope", "tabs_and_crlf", "5\t8\r\n2\t1\t0\r\n3\t2\t0\r\n4\t3\t0\r\n5\t4\t0\r\n1\t3\t2\r\n3\t5\t2\r\n2\t4\t5\r\n2\t5\t1", expected=oracle(sample1) + "\n", raw=True)

    suite.add("16_recursion", "deep_path_1000", format_case(1000, [(i, i + 1, 0) for i in range(1, 1000)] + [(1, 999, 5000), (2, 1000, 6000), (3, 997, 7000)]))

    suite.add("17_memory", "max_dp_table_deg9", build_max_degree_tree_deterministic(1000, 1500, 9876))

    suite.skip("18_precision", "The statement specifies only integer city indices, counts, and integer blocking costs with no floating-point arithmetic or rounding.")
    suite.skip("19_collision", "The statement indexes cities densely from 1 to 1000 with no arbitrary string keys or hash-table lookups required.")

    suite.add("20_heuristic_trap", "greedy_heavy_fails", format_case(5, [
        (1, 2, 0), (2, 3, 0), (3, 4, 0), (4, 5, 0),
        (1, 3, 9), (3, 5, 9), (2, 4, 10),
    ]))
    suite.add("20_heuristic_trap", "greedy_light_fails", format_case(7, [
        (1, 2, 0), (2, 3, 0), (3, 4, 0), (4, 5, 0), (5, 6, 0), (6, 7, 0),
        (1, 3, 10), (3, 5, 10), (5, 7, 10),
        (2, 4, 100), (4, 6, 100),
    ]))
    suite.add("20_heuristic_trap", "star_triangle_trap", format_case(7, [
        (1, 2, 0), (1, 3, 0), (1, 4, 0), (1, 5, 0), (1, 6, 0), (1, 7, 0),
        (2, 3, 100), (3, 4, 80), (4, 5, 80), (5, 6, 80), (6, 7, 80), (7, 2, 80),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
