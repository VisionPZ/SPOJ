#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

INFINITY = 4_000_000_000
MAX_INPUT_BYTES = 1_650_000
MAX_OUTPUT_BYTES = 100_000


def parse_input(text):
    tokens = text.split()
    if len(tokens) < 3:
        raise ValueError("input missing N M B header")
    n = int(tokens[0])
    m = int(tokens[1])
    b = int(tokens[2])
    expected_tokens = 3 + 3 * m
    if len(tokens) != expected_tokens:
        raise ValueError(f"expected {expected_tokens} integer tokens, got {len(tokens)}")
    if not (1 <= n <= 10_000):
        raise ValueError(f"N={n} out of range")
    if not (1 <= m <= 100_000):
        raise ValueError(f"M={m} out of range")
    if not (1 <= b <= n):
        raise ValueError(f"B={b} out of range")
    edges = {}
    idx = 3
    for _ in range(m):
        u = int(tokens[idx])
        v = int(tokens[idx + 1])
        c = int(tokens[idx + 2])
        idx += 3
        if not (1 <= u <= n and 1 <= v <= n and 1 <= c <= 20_000):
            raise ValueError(f"edge ({u}, {v}, {c}) out of range")
        if u == v:
            continue
        key = (u, v) if u < v else (v, u)
        prev = edges.get(key)
        if prev is None or c < prev:
            edges[key] = c
    return n, m, b, edges


def verify_certificate(inp_text, out_text):
    n, _m, b, edge_map = parse_input(inp_text)
    lines = [line.strip() for line in out_text.splitlines() if line.strip() != ""]
    if not lines:
        return False, "empty output", {}
    header = lines[0].split()
    if len(header) != 2:
        return False, f"first line must have 2 integers, got {len(header)}", {}
    try:
        claimed_cost = int(header[0])
        claimed_max_deg = int(header[1])
    except ValueError:
        return False, "first line contains non-integer token", {}
    if len(lines) != n:
        return False, f"expected {n} non-empty lines (1 header + {n - 1} edges), got {len(lines)}", {}

    parent = list(range(n + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    deg = [0] * (n + 1)
    seen_edges = set()
    actual_cost = 0
    for line_idx in range(1, n):
        parts = lines[line_idx].split()
        if len(parts) != 2:
            return False, f"edge line {line_idx} must have 2 integers, got {len(parts)}", {}
        try:
            u = int(parts[0])
            v = int(parts[1])
        except ValueError:
            return False, f"edge line {line_idx} contains non-integer token", {}
        if not (1 <= u <= n and 1 <= v <= n) or u == v:
            return False, f"invalid edge endpoints ({u}, {v})", {}
        key = (u, v) if u < v else (v, u)
        if key not in edge_map:
            return False, f"edge ({u}, {v}) not present in input graph", {}
        if key in seen_edges:
            return False, f"duplicate edge ({u}, {v}) in output tree", {}
        seen_edges.add(key)
        ru = find(u)
        rv = find(v)
        if ru == rv:
            return False, f"cycle detected adding edge ({u}, {v})", {}
        parent[ru] = rv
        deg[u] += 1
        deg[v] += 1
        actual_cost += edge_map[key]

    actual_max_deg = max(deg[1:]) if n >= 1 else 0
    if n >= 2:
        root = find(1)
        for v in range(2, n + 1):
            if find(v) != root:
                return False, f"graph disconnected at vertex {v}", {}
    if claimed_cost != actual_cost:
        return False, f"claimed cost {claimed_cost} != actual cost {actual_cost}", {}
    if claimed_max_deg != actual_max_deg:
        return False, f"claimed max_deg {claimed_max_deg} != actual max_deg {actual_max_deg}", {}

    info = {
        "n": n,
        "b": b,
        "cost": actual_cost,
        "max_deg": actual_max_deg,
        "feasible": actual_max_deg <= b,
    }
    return True, "ok", info


def format_graph(n, edges, b):
    lines = [f"{n} {len(edges)} {b}"]
    for u, v, c in edges:
        lines.append(f"{u} {v} {c}")
    return "\n".join(lines) + "\n"


def format_solution(cost, max_deg, tree_edges):
    lines = [f"{cost} {max_deg}"]
    for u, v in tree_edges:
        lines.append(f"{u} {v}")
    return "\n".join(lines) + "\n"


def reference_solver(inp_text):
    n, _m, b, edge_map = parse_input(inp_text)
    if n <= 1:
        return format_solution(0, 0, [])

    sorted_edges = sorted((c, u, v) for (u, v), c in edge_map.items())

    def kruskal(cap):
        parent = list(range(n + 1))
        size = [1] * (n + 1)
        deg = [0] * (n + 1)
        chosen = []
        cost = 0

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for c, u, v in sorted_edges:
            if deg[u] >= cap or deg[v] >= cap:
                continue
            ru = find(u)
            rv = find(v)
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                deg[u] += 1
                deg[v] += 1
                chosen.append((u, v))
                cost += c
                if len(chosen) == n - 1:
                    break
        if len(chosen) < n - 1:
            for c, u, v in sorted_edges:
                ru = find(u)
                rv = find(v)
                if ru != rv:
                    if size[ru] < size[rv]:
                        ru, rv = rv, ru
                    parent[rv] = ru
                    size[ru] += size[rv]
                    deg[u] += 1
                    deg[v] += 1
                    chosen.append((u, v))
                    cost += c
                    if len(chosen) == n - 1:
                        break
        return cost, max(deg[1:]), chosen

    candidates = [kruskal(n), kruskal(b)]
    best = min(
        candidates,
        key=lambda t: (0 if t[1] <= b else 1, t[0] if t[1] <= b else t[1], t[0]),
    )
    return format_solution(best[0], best[1], best[2])


def brute_force_optimal(inp_text):
    n, _m, b, edge_map = parse_input(inp_text)
    if n <= 1:
        return format_solution(0, 0, [])
    all_edges = [(u, v, c) for (u, v), c in sorted(edge_map.items())]
    best_key = None
    best_sol = None
    for comb in itertools.combinations(all_edges, n - 1):
        parent = list(range(n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        deg = [0] * (n + 1)
        ok = True
        cost = 0
        for u, v, c in comb:
            ru = find(u)
            rv = find(v)
            if ru == rv:
                ok = False
                break
            parent[ru] = rv
            deg[u] += 1
            deg[v] += 1
            cost += c
        if not ok:
            continue
        md = max(deg[1:])
        key = (0 if md <= b else 1, cost if md <= b else md, cost)
        if best_key is None or key < best_key:
            best_key = key
            best_sol = (cost, md, [(u, v) for u, v, _ in comb])
    return format_solution(best_sol[0], best_sol[1], best_sol[2])


def make_random_graph(rng, n, extra_edges, b, cost_mode="uniform"):
    order = list(range(1, n + 1))
    rng.shuffle(order)
    edges = []
    seen = set()

    def add_edge(u, v, c):
        key = (u, v) if u < v else (v, u)
        if u != v and key not in seen:
            seen.add(key)
            edges.append((u, v, c))

    def rand_cost(u, v):
        if cost_mode == "uniform":
            return rng.randint(1, 20_000)
        if cost_mode == "tight":
            return rng.randint(100, 150)
        if cost_mode == "hub":
            if u <= 3 or v <= 3:
                return rng.randint(1, 20)
            return rng.randint(500, 20_000)
        return rng.randint(1, 5000)

    for i in range(1, n):
        if rng.random() < 0.35:
            p = order[rng.randint(0, max(0, min(i - 1, 2)))]
        else:
            p = order[rng.randint(0, i - 1)]
        u = order[i]
        add_edge(p, u, rand_cost(p, u))

    attempts = 0
    target = len(edges) + extra_edges
    max_attempts = extra_edges * 6 + 50
    while len(edges) < target and attempts < max_attempts:
        attempts += 1
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        add_edge(u, v, rand_cost(u, v))
    return format_graph(n, edges, b)


def make_star_plus_path(n, b, star_cost=1, path_cost=10_000, shuffle_seed=0):
    rng = random.Random(shuffle_seed)
    edges = []
    for v in range(2, n + 1):
        edges.append((1, v, star_cost))
    for v in range(1, n):
        edges.append((v, v + 1, path_cost))
    rng.shuffle(edges)
    return format_graph(n, edges, b)


def make_large_graph(n, m, b, seed, cost_lo=1, cost_hi=20_000, hub_count=0,
                     equal_ratio=0.0, path_backbone=True):
    rng = random.Random(seed)
    edges = []
    seen = set()

    def add_edge(u, v, c):
        if u == v:
            return False
        key = (u, v) if u < v else (v, u)
        if key in seen:
            return False
        seen.add(key)
        edges.append((u, v, c))
        return True

    if path_backbone:
        for v in range(1, n):
            c = cost_hi if hub_count > 0 else rng.randint(cost_lo, cost_hi)
            add_edge(v, v + 1, c)
    else:
        for v in range(2, n + 1):
            p = rng.randint(max(1, v - 8), v - 1)
            add_edge(p, v, rng.randint(cost_lo, cost_hi))

    if hub_count > 0:
        for h in range(1, min(hub_count, n) + 1):
            step = max(1, n // max(1, hub_count * 4))
            for v in range(h + 1, n + 1, step):
                if len(edges) >= m:
                    break
                add_edge(h, v, cost_lo)

    while len(edges) < m:
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if equal_ratio > 0.0 and rng.random() < equal_ratio:
            c = (cost_lo + cost_hi) // 2
        else:
            c = rng.randint(cost_lo, cost_hi)
        add_edge(u, v, c)

    rng.shuffle(edges)
    return format_graph(n, edges, b)


def make_greedy_trap_b2():
    edges = [
        (1, 2, 1),
        (2, 3, 1),
        (3, 4, 1),
        (4, 1, 1),
        (2, 5, 2),
        (3, 6, 2),
        (1, 5, 500),
        (4, 6, 500),
        (5, 6, 1000),
    ]
    return format_graph(6, edges, 2)


def make_greedy_trap_cost_b2():
    edges = [
        (1, 2, 10),
        (2, 3, 10),
        (3, 4, 10),
        (4, 5, 10),
        (5, 6, 10),
        (1, 7, 100),
        (6, 8, 100),
        (2, 7, 1),
        (3, 8, 1),
        (1, 3, 12),
        (2, 4, 12),
        (3, 5, 12),
        (4, 6, 12),
        (7, 8, 15),
    ]
    return format_graph(8, edges, 2)


def make_collision_graph(n, m, b):
    edges = []
    seen = set()
    for v in range(1, n):
        key = (v, v + 1)
        seen.add(key)
        edges.append((v, v + 1, 10_000 if v % 2 == 0 else 10_001))
    stride = 64
    u = 1
    step = 1
    while len(edges) < m:
        v = ((u + stride * step - 1) % n) + 1
        if u != v:
            key = (u, v) if u < v else (v, u)
            if key not in seen:
                seen.add(key)
                c = 10_000 if len(edges) % 2 == 0 else 1 + (len(edges) * 17) % 20_000
                edges.append((u, v, c))
        u += 1
        if u > n:
            u = 1
            step += 1
            if step % 64 == 0:
                stride = 65
    return format_graph(n, edges, b)


def make_max_input_graph():
    n = 10_000
    m = 100_000
    b = 3
    rng = random.Random(20260407)
    edges = []
    seen = set()
    for v in range(1001, n):
        seen.add((v, v + 1))
        edges.append((v, v + 1, 19_000 + (v % 1001)))
    for v in range(1, 1001):
        seen.add((v, v + 1))
        edges.append((v, v + 1, 19_000 + (v % 1001)))
    for v in range(1001, min(n, 2500)):
        key = (1001, v)
        if v != 1001 and key not in seen:
            seen.add(key)
            edges.append((1001, v, 10_000 + (v % 50)))
    while len(edges) < m:
        u = rng.randint(1000, n)
        v = rng.randint(1000, n)
        if u == v:
            continue
        key = (u, v) if u < v else (v, u)
        if key in seen:
            continue
        seen.add(key)
        edges.append((u, v, rng.randint(10_000, 20_000)))
    return format_graph(n, edges, b)


def make_max_output_graph():
    n = 10_000
    b = 2
    edges = []
    for v in range(1, n):
        edges.append((v, v + 1, 10_000 + (v % 500)))
    for v in range(1, n - 5, 10):
        edges.append((v, v + 5, 15_000))
    return format_graph(n, edges, b)


def build_suite():
    suite = Suite(
        "PT07E",
        reference_solver,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_in = "3 3 2\n1 2 1\n2 3 1\n1 3 5\n"
    sample_out = "2 2\n1 2\n2 3\n"
    suite.add("01_sample", "sample", sample_in, expected=sample_out)

    suite.add("02_tiny", "n1_selfloop", "1 1 1\n1 1 5\n", expected="0 0\n")
    suite.add("02_tiny", "n2_b1", "2 1 1\n1 2 7\n", expected="7 1\n1 2\n")
    suite.add("02_tiny", "n2_b2", "2 1 2\n1 2 20000\n", expected="20000 1\n1 2\n")
    suite.add("02_tiny", "n3_b1_impossible", "3 2 1\n1 2 3\n2 3 4\n")
    suite.add("02_tiny", "n3_b2_parallel", "3 4 2\n1 2 9\n1 2 2\n2 3 5\n1 3 10\n", expected="7 2\n1 2\n2 3\n")

    suite.add("03_boundary", "n4_b1", format_graph(4, [(1, 2, 1), (2, 3, 2), (3, 4, 3), (1, 3, 4), (2, 4, 5)], 1))
    suite.add("03_boundary", "n4_star_b2", format_graph(4, [(1, 2, 1), (1, 3, 1), (1, 4, 1)], 2))
    suite.add("03_boundary", "n5_b_eq_n", format_graph(5, [(1, 2, 1), (1, 3, 2), (1, 4, 3), (1, 5, 4), (2, 3, 5)], 5))
    suite.add("03_boundary", "n5_b_eq_nm1", format_graph(5, [(1, 2, 1), (1, 3, 2), (1, 4, 3), (1, 5, 4)], 4))
    suite.add("03_boundary", "min_cost_1", format_graph(10, [(i, i + 1, 1) for i in range(1, 10)] + [(1, 10, 1)], 2))
    suite.add("03_boundary", "max_cost_20000", format_graph(10, [(i, i + 1, 20000) for i in range(1, 10)] + [(1, 5, 20000)], 2))
    suite.add("03_boundary", "exact_deg_b3", format_graph(5, [(1, 2, 1), (1, 3, 1), (1, 4, 1), (1, 5, 10), (4, 5, 2)], 3))

    k12 = [(u, v, 1) for u in range(1, 13) for v in range(u + 1, 13)]
    suite.add("04_structured", "k12_equal", format_graph(12, k12, 3))
    suite.add("04_structured", "star_50_b2", format_graph(50, [(1, v, v) for v in range(2, 51)], 2))
    suite.add("04_structured", "path_50_b2", format_graph(50, [(v, v + 1, v * 3) for v in range(1, 50)], 2))
    wheel = [(1, v, 10) for v in range(2, 22)] + [(v, 2 if v == 21 else v + 1, 20 + v) for v in range(2, 22)]
    suite.add("04_structured", "wheel_21_b3", format_graph(21, wheel, 3))
    bip = [(u, 10 + v, (u + v) * 7) for u in range(1, 11) for v in range(1, 11)]
    suite.add("04_structured", "bipartite_b3", format_graph(20, bip, 3))
    par = [(1, 2, 20000 - i) for i in range(200)] + [(2, 3, 100 + i) for i in range(200)] + [(3, 4, 10 + i) for i in range(200)]
    suite.add("04_structured", "parallel_sorted", format_graph(4, par, 2))
    alt = [(i, i + 1, 1 if i % 2 == 0 else 20000) for i in range(1, 60)] + [(i, i + 2, 500) for i in range(1, 58)]
    suite.add("04_structured", "alternating_path", format_graph(60, alt, 2))

    suite.add("05_adversarial", "star_mst_trap_b2", make_star_plus_path(500, 2, 1, 10000, 11))
    suite.add("05_adversarial", "star_mst_trap_b3", make_star_plus_path(800, 3, 1, 10000, 12))
    suite.add("05_adversarial", "dc_kruskal_deadend", make_greedy_trap_b2())
    hub5 = []
    for h in range(1, 6):
        for v in range(6, 150, 2):
            hub5.append((h, v, 2))
    for v in range(1, 150):
        hub5.append((v, v + 1, 500))
    suite.add("05_adversarial", "multi_hub_150_b4", format_graph(150, hub5, 4))
    dense_par = []
    rng_dp = random.Random(555)
    for _ in range(15000):
        u = rng_dp.randint(1, 40)
        v = rng_dp.randint(1, 40)
        if u != v:
            dense_par.append((u, v, rng_dp.randint(1, 20000)))
    for v in range(1, 40):
        dense_par.append((v, v + 1, 19999))
    suite.add("05_adversarial", "dense_parallel_40", format_graph(40, dense_par, 3))

    def make_rand_block(rng, _per_seed):
        n = rng.randint(12, 180)
        extra = rng.randint(n // 2, min(n * 5, n * (n - 1) // 2 - (n - 1)))
        b = rng.randint(2, min(n, 8))
        mode = rng.choice(["uniform", "tight", "hub", "small"])
        return make_random_graph(rng, n, extra, b, cost_mode=mode)

    suite.random_cases(make_rand_block, seeds=32, per_seed=1)

    exh_cases = [
        ("n4_k4_b2", format_graph(4, [(1, 2, 1), (1, 3, 2), (1, 4, 3), (2, 3, 10), (2, 4, 12), (3, 4, 11)], 2)),
        ("n4_k4_b3", format_graph(4, [(1, 2, 1), (1, 3, 2), (1, 4, 3), (2, 3, 10), (2, 4, 12), (3, 4, 11)], 3)),
        ("n4_k4_b1", format_graph(4, [(1, 2, 1), (1, 3, 2), (1, 4, 3), (2, 3, 10), (2, 4, 12), (3, 4, 11)], 1)),
        ("n4_cycle_b2", format_graph(4, [(1, 2, 5), (2, 3, 6), (3, 4, 7), (4, 1, 8), (1, 3, 1)], 2)),
    ]
    for label, text in exh_cases:
        suite.add("07_exhaustive", label, text, expected=brute_force_optimal(text))

    suite.add("08_max_input", "n10k_m100k_b3", make_max_input_graph())
    suite.add("09_max_output", "n10k_path_b2", make_max_output_graph())

    suite.add("10_format", "blank_and_spaces", "\n  4   5   2  \n\n  1  2  3 \n 2 3 4\n\n 3 4 5 \n 1 3 1 \n 2 4 2 \n\n", raw=True)
    suite.add("10_format", "wide_padding", "   5\t5\t2   \n1   2   10\n2   3   10\n3   4   10\n4   5   10\n1   5   1\n", raw=True)

    par_state = [(1, 1, 5), (2, 2, 7), (1, 2, 999), (1, 2, 1), (2, 3, 500), (2, 3, 2), (3, 4, 3), (1, 4, 4), (4, 4, 8)]
    suite.add("11_state", "selfloops_dups", format_graph(4, par_state, 2))
    suite.add("11_state", "reversed_dup_order", format_graph(4, list(reversed(par_state)), 2))

    suite.add("12_numeric", "max_total_cost_10k", format_graph(10_000, [(v, v + 1, 20_000) for v in range(1, 10_000)], 2))
    suite.add("12_numeric", "min_total_cost_10k", format_graph(10_000, [(v, v + 1, 1) for v in range(1, 10_000)], 2))
    suite.add("12_numeric", "penalty_b1_500", make_random_graph(random.Random(12001), 500, 1500, 1, cost_mode="uniform"))

    suite.add("13_long_run", "n10k_m100k_b2", make_large_graph(10_000, 100_000, 2, 13001, 1, 20_000, hub_count=4, path_backbone=True))
    suite.add("14_extreme", "n10k_m100k_b4_hi", make_large_graph(10_000, 100_000, 4, 14001, 19_900, 20_000, hub_count=8, path_backbone=True))

    crlf_raw = "0004\t0005\t0002   \r\n\r\n0001  0002  0003\r\n0002\t0003\t0004\r\n0003 0004 0005 \r\n0001 0003 0006\r\n0002 0004 0007"
    suite.add("15_envelope", "crlf_leading_zeros_eof", crlf_raw, raw=True)
    tabs_raw = "5\t6\t2\r\n1\t2\t1\t\r\n2\t3\t2\r\n3\t4\t3\r\n4\t5\t4\r\n1\t5\t5\r\n2\t4\t6\r\n"
    suite.add("15_envelope", "tabs_trailing_crlf", tabs_raw, raw=True)

    deep_path = [(v, v + 1, 100 + (v % 13)) for v in range(1, 10_000)]
    suite.add("16_recursion", "deep_path_10k_b2", format_graph(10_000, deep_path, 2))
    deep_chords = deep_path + [(1, 10_000, 50), (2, 9999, 51), (500, 9500, 52)]
    suite.add("16_recursion", "deep_path_chords_b3", format_graph(10_000, deep_chords, 3))

    suite.add("17_memory", "n10k_m100k_unique", make_large_graph(10_000, 100_000, 5, 17001, 1, 20_000, hub_count=0, path_backbone=False))

    suite.skip(
        "18_precision",
        "All edge costs, vertex degrees, and total tree costs in PT07E are exact integers with no floating-point rounding in the specification.",
    )

    suite.add("19_collision", "strided_hash_ties", make_collision_graph(10_000, 100_000, 3))

    suite.add("20_heuristic_trap", "greedy_b2_deadend", make_greedy_trap_b2().replace("6 9 2", "6 9 2\n", 1) if False else make_greedy_trap_cost_b2())
    trap_large = [(1, v, 1) for v in range(2, 201)] + [(v, v + 1, 100) for v in range(1, 200)] + [(2, 200, 15)]
    suite.add("20_heuristic_trap", "hub_vs_path_200_b2", format_graph(200, trap_large, 2))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--verify":
        if len(sys.argv) != 4:
            print("usage: gen.py --verify IN_FILE OUT_FILE", file=sys.stderr)
            return 2
        inp_text = Path(sys.argv[2]).read_text(encoding="utf-8")
        out_text = Path(sys.argv[3]).read_text(encoding="utf-8")
        ok, msg, info = verify_certificate(inp_text, out_text)
        if not ok:
            print(f"INVALID: {msg}")
            return 1
        print(f"OK cost={info['cost']} max_deg={info['max_deg']} b={info['b']} feasible={info['feasible']}")
        return 0
    if len(sys.argv) >= 2 and sys.argv[1] == "--compare":
        if len(sys.argv) != 5:
            print("usage: gen.py --compare IN_FILE REF_OUT GOT_OUT", file=sys.stderr)
            return 2
        inp_text = Path(sys.argv[2]).read_text(encoding="utf-8")
        ref_text = Path(sys.argv[3]).read_text(encoding="utf-8")
        got_text = Path(sys.argv[4]).read_text(encoding="utf-8")
        ok_ref, msg_ref, info_ref = verify_certificate(inp_text, ref_text)
        if not ok_ref:
            print(f"INVALID_REF: {msg_ref}")
            return 1
        ok_got, msg_got, info_got = verify_certificate(inp_text, got_text)
        if not ok_got:
            print(f"INVALID_GOT: {msg_got}")
            return 1
        print(
            f"OK cost={info_got['cost']} (ref={info_ref['cost']}) "
            f"max_deg={info_got['max_deg']} (ref={info_ref['max_deg']}) "
            f"b={info_got['b']} feasible={info_got['feasible']}"
        )
        return 0
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
