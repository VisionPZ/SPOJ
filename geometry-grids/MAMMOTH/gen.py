#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_TARGET = 1775000
MAX_OUTPUT_TARGET = 2150000

SAMPLE_INPUT = """3
4 4 2
1 2
2 3
3 1
1 4
4 4 1
1 2
2 3
3 1
1 4
3 3 2
1 2
2 3
3 1
"""


def parse_input(text):
    tokens = text.split()
    if not tokens:
        return []
    pos = 0
    t = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(t):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        k = int(tokens[pos + 2])
        pos += 3
        edges = []
        for _ in range(m):
            u = int(tokens[pos])
            v = int(tokens[pos + 1])
            pos += 2
            edges.append((u, v))
        cases.append((n, m, k, edges))
    return cases


def format_cases(cases):
    lines = [str(len(cases))]
    for n, k, edges in cases:
        lines.append(f"{n} {len(edges)} {k}")
        for u, v in edges:
            lines.append(f"{u} {v}")
    return "\n".join(lines) + "\n"


def format_ropes_answer(case_idx, ropes):
    if ropes is None:
        return f"case {case_idx} NO"
    lines = [f"case {case_idx} YES"]
    for rope in ropes:
        if len(rope) == 2:
            lines.append(f"1 {rope[0]} {rope[1]}")
        else:
            lines.append(f"2 {rope[0]} {rope[1]} {rope[2]}")
    return "\n".join(lines)


def verify_certificate(inp_text, out_text):
    cases = parse_input(inp_text)
    tokens = out_text.split()
    pos = 0
    total_tokens = len(tokens)
    yes_count = 0
    per_case_yes = []
    for idx, (n, m, k, edges) in enumerate(cases, start=1):
        if pos + 3 > total_tokens:
            return False, f"case {idx}: truncated header", 0, []
        if tokens[pos] != "case" or tokens[pos + 1] != str(idx):
            return False, f"case {idx}: bad header {tokens[pos:pos + 3]}", 0, []
        verdict = tokens[pos + 2]
        pos += 3
        if verdict == "NO":
            per_case_yes.append(False)
            continue
        if verdict != "YES":
            return False, f"case {idx}: invalid verdict {verdict}", 0, []
        if k < 1 or k >= n or (k * n) % 2 != 0:
            return False, f"case {idx}: impossible parameters n={n} k={k} claimed YES", 0, []
        expected_ropes = (k * n) // 2
        if expected_ropes > m:
            return False, f"case {idx}: too few edges for YES", 0, []
        remaining_edges = {}
        for u, v in edges:
            if u == v:
                continue
            key = (u, v) if u < v else (v, u)
            remaining_edges[key] = remaining_edges.get(key, 0) + 1
        end_count = [0] * (n + 1)
        used_pairs = set()
        for r in range(expected_ropes):
            if pos >= total_tokens:
                return False, f"case {idx}: truncated rope {r}", 0, []
            try:
                length = int(tokens[pos])
            except ValueError:
                return False, f"case {idx}: non-integer rope length {tokens[pos]}", 0, []
            pos += 1
            if length == 1:
                if pos + 2 > total_tokens:
                    return False, f"case {idx}: truncated length-1 rope {r}", 0, []
                u = int(tokens[pos])
                v = int(tokens[pos + 1])
                pos += 2
                if not (1 <= u <= n and 1 <= v <= n) or u == v:
                    return False, f"case {idx}: invalid vertices in rope {r}", 0, []
                ek = (u, v) if u < v else (v, u)
                if remaining_edges.get(ek, 0) <= 0:
                    return False, f"case {idx}: missing or reused alley {ek}", 0, []
                remaining_edges[ek] -= 1
                if ek in used_pairs:
                    return False, f"case {idx}: duplicate endpoint pair {ek}", 0, []
                used_pairs.add(ek)
                end_count[u] += 1
                end_count[v] += 1
            elif length == 2:
                if pos + 3 > total_tokens:
                    return False, f"case {idx}: truncated length-2 rope {r}", 0, []
                u = int(tokens[pos])
                w = int(tokens[pos + 1])
                v = int(tokens[pos + 2])
                pos += 3
                if not (1 <= u <= n and 1 <= w <= n and 1 <= v <= n):
                    return False, f"case {idx}: out-of-range vertices in rope {r}", 0, []
                if u == v or u == w or w == v:
                    return False, f"case {idx}: repeated vertex in length-2 rope {r}", 0, []
                e1 = (u, w) if u < w else (w, u)
                e2 = (w, v) if w < v else (v, w)
                if remaining_edges.get(e1, 0) <= 0:
                    return False, f"case {idx}: missing or reused alley {e1}", 0, []
                remaining_edges[e1] -= 1
                if remaining_edges.get(e2, 0) <= 0:
                    return False, f"case {idx}: missing or reused alley {e2}", 0, []
                remaining_edges[e2] -= 1
                pk = (u, v) if u < v else (v, u)
                if pk in used_pairs:
                    return False, f"case {idx}: duplicate endpoint pair {pk}", 0, []
                used_pairs.add(pk)
                end_count[u] += 1
                end_count[v] += 1
            else:
                return False, f"case {idx}: invalid rope length {length}", 0, []
        for v in range(1, n + 1):
            if end_count[v] != k:
                return False, f"case {idx}: vertex {v} has degree {end_count[v]} != {k}", 0, []
        yes_count += 1
        per_case_yes.append(True)
    if pos != total_tokens:
        return False, f"trailing tokens starting at {tokens[pos]}", 0, []
    return True, "ok", yes_count, per_case_yes


def solve_k1_component(nodes, edges):
    if len(nodes) % 2 != 0:
        return None
    adj = {v: [] for v in nodes}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    root = nodes[0]
    parent = {root: root}
    order = [root]
    children = {v: [] for v in nodes}
    q = deque([root])
    while q:
        cur = q.popleft()
        for nxt in adj[cur]:
            if nxt not in parent:
                parent[nxt] = cur
                children[cur].append(nxt)
                order.append(nxt)
                q.append(nxt)
    unpaired = {v: True for v in nodes}
    ropes = []
    for node in reversed(order):
        pending = [c for c in children[node] if unpaired[c]]
        idx = 0
        while idx + 1 < len(pending):
            ropes.append((pending[idx], node, pending[idx + 1]))
            unpaired[pending[idx]] = False
            unpaired[pending[idx + 1]] = False
            idx += 2
        if idx < len(pending):
            ropes.append((pending[idx], node))
            unpaired[pending[idx]] = False
            unpaired[node] = False
    if unpaired[root]:
        return None
    return ropes


def solve_exact_small(nodes, k, edges):
    if len(nodes) <= k or (len(nodes) * k) % 2 != 0:
        return None
    target = (len(nodes) * k) // 2
    if len(edges) < target:
        return None
    adj = {v: [] for v in nodes}
    edge_used = [False] * len(edges)
    for eid, (u, v) in enumerate(edges):
        adj[u].append((v, eid))
        adj[v].append((u, eid))
    for v in nodes:
        if len(adj[v]) < k:
            return None
    end_deg = {v: 0 for v in nodes}
    used_pairs = set()
    chosen = []
    limit = [40000]

    def dfs():
        if limit[0] <= 0:
            return False
        limit[0] -= 1
        if len(chosen) == target:
            return all(end_deg[v] == k for v in nodes)
        best_v = None
        best_need = 0
        best_avail = 10**9
        for v in nodes:
            need = k - end_deg[v]
            if need <= 0:
                continue
            avail = sum(1 for _, eid in adj[v] if not edge_used[eid])
            if avail < need:
                return False
            if avail < best_avail:
                best_avail = avail
                best_v = v
                best_need = need
        if best_v is None:
            return False
        _ = best_need
        inc = [(nbr, eid) for nbr, eid in adj[best_v] if not edge_used[eid]]
        for nbr, eid in inc:
            if end_deg[nbr] < k:
                pk = (best_v, nbr) if best_v < nbr else (nbr, best_v)
                if pk not in used_pairs:
                    edge_used[eid] = True
                    used_pairs.add(pk)
                    end_deg[best_v] += 1
                    end_deg[nbr] += 1
                    chosen.append((best_v, nbr))
                    if dfs():
                        return True
                    chosen.pop()
                    end_deg[best_v] -= 1
                    end_deg[nbr] -= 1
                    used_pairs.remove(pk)
                    edge_used[eid] = False
        for w, e1 in inc:
            edge_used[e1] = True
            for v2, e2 in adj[w]:
                if e2 == e1 or edge_used[e2] or v2 == best_v:
                    continue
                if end_deg[v2] >= k:
                    continue
                pk = (best_v, v2) if best_v < v2 else (v2, best_v)
                if pk in used_pairs:
                    continue
                edge_used[e2] = True
                used_pairs.add(pk)
                end_deg[best_v] += 1
                end_deg[v2] += 1
                chosen.append((best_v, w, v2))
                if dfs():
                    return True
                chosen.pop()
                end_deg[best_v] -= 1
                end_deg[v2] -= 1
                used_pairs.remove(pk)
                edge_used[e2] = False
            edge_used[e1] = False
        return False

    return chosen if dfs() else None


def oracle_case(n, m, k, edges):
    if k < 1 or k >= n or (k * n) % 2 != 0:
        return None
    needed = (k * n) // 2
    if m < needed:
        return None
    clean = [(u, v) for u, v in edges if 1 <= u <= n and 1 <= v <= n and u != v]
    if len(clean) < needed:
        return None
    adj = [[] for _ in range(n + 1)]
    for eid, (u, v) in enumerate(clean):
        adj[u].append((v, eid))
        adj[v].append((u, eid))
    for v in range(1, n + 1):
        if len(adj[v]) < k:
            return None
    visited = [False] * (n + 1)
    comp_of = [0] * (n + 1)
    comps = []
    for start in range(1, n + 1):
        if visited[start]:
            continue
        cid = len(comps)
        nodes = [start]
        visited[start] = True
        comp_of[start] = cid
        q = deque([start])
        while q:
            cur = q.popleft()
            for nxt, _ in adj[cur]:
                if not visited[nxt]:
                    visited[nxt] = True
                    comp_of[nxt] = cid
                    nodes.append(nxt)
                    q.append(nxt)
        comps.append(nodes)
    comp_edges = [[] for _ in comps]
    for u, v in clean:
        comp_edges[comp_of[u]].append((u, v))
    all_ropes = []
    for cid, nodes in enumerate(comps):
        cedges = comp_edges[cid]
        if len(nodes) <= k or (len(nodes) * k) % 2 != 0 or len(cedges) < (len(nodes) * k) // 2:
            return None
        if k == 1:
            part = solve_k1_component(nodes, cedges)
            if part is None:
                return None
            all_ropes.extend(part)
        elif len(cedges) == (len(nodes) * k) // 2:
            seen_pairs = set()
            deg = {v: 0 for v in nodes}
            for u, v in cedges:
                pk = (u, v) if u < v else (v, u)
                if pk in seen_pairs:
                    return None
                seen_pairs.add(pk)
                deg[u] += 1
                deg[v] += 1
                all_ropes.append((u, v))
            if any(deg[v] != k for v in nodes):
                return None
        elif len(nodes) <= 7 and len(cedges) <= 15:
            part = solve_exact_small(nodes, k, cedges)
            if part is None:
                return None
            all_ropes.extend(part)
        else:
            return None
    return all_ropes


def oracle(text):
    cases = parse_input(text)
    out_lines = []
    for idx, (n, m, k, edges) in enumerate(cases, start=1):
        ropes = oracle_case(n, m, k, edges)
        out_lines.append(format_ropes_answer(idx, ropes))
    result = "\n".join(out_lines) + "\n"
    ok, msg, _, _ = verify_certificate(text, result)
    assert ok, f"oracle failed verification: {msg}"
    return result


def cycle_edges(n, offset=0):
    order = [((i + offset) % n) + 1 for i in range(n)]
    return [(order[i], order[(i + 1) % n]) for i in range(n)]


def two_cycle_edges(n, first_len):
    e1 = [(i + 1, ((i + 1) % first_len) + 1) for i in range(first_len)]
    second_len = n - first_len
    e2 = [(first_len + i + 1, first_len + ((i + 1) % second_len) + 1) for i in range(second_len)]
    return e1 + e2


def complete_graph(n):
    return [(i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1)]


def regular_ring(n, d):
    edges = set()
    half = d // 2
    for i in range(n):
        for step in range(1, half + 1):
            u = i + 1
            v = ((i + step) % n) + 1
            edges.add((min(u, v), max(u, v)))
    if d % 2 == 1:
        for i in range(n // 2):
            u = i + 1
            v = i + 1 + n // 2
            edges.add((min(u, v), max(u, v)))
    return sorted(edges)


def random_graph_case(rng):
    kind = rng.randint(0, 5)
    if kind == 0:
        n = rng.randint(3, 18)
        k = rng.randint(1, min(n - 1, 5))
        pool = [(i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1)]
        rng.shuffle(pool)
        m = rng.randint(n, min(len(pool), max(n, n * 3)))
        return n, k, pool[:m]
    if kind == 1:
        n = rng.randint(4, 24)
        k = rng.choice([1, 2])
        edges = cycle_edges(n)
        used = {tuple(sorted(e)) for e in edges}
        extra = rng.randint(0, n)
        for _ in range(extra):
            u = rng.randint(1, n)
            v = rng.randint(1, n)
            if u != v:
                pk = (min(u, v), max(u, v))
                if pk not in used:
                    used.add(pk)
                    edges.append(pk)
        return n, k, edges
    if kind == 2:
        n = rng.randint(6, 20)
        if n % 2 == 1:
            n += 1
        d = rng.choice([3, 4])
        if d >= n:
            d = n - 1
        k = rng.randint(1, d)
        edges = regular_ring(n, d)
        if rng.random() < 0.5 and len(edges) + 2 <= 2000:
            used = set(edges)
            for _ in range(rng.randint(1, 3)):
                u = rng.randint(1, n)
                v = rng.randint(1, n)
                if u != v and (min(u, v), max(u, v)) not in used:
                    used.add((min(u, v), max(u, v)))
                    edges.append((min(u, v), max(u, v)))
        return n, k, edges
    if kind == 3:
        a = rng.randint(2, 8)
        b = rng.randint(2, 8)
        n = a + b
        edges = [(i, a + j) for i in range(1, a + 1) for j in range(1, b + 1)]
        if len(edges) < n:
            edges.append((1, 2))
        k = rng.randint(1, min(a, b, 4))
        return n, k, edges
    if kind == 4:
        n = rng.randint(4, 16)
        edges = [(i, rng.randint(1, i - 1)) for i in range(2, n + 1)]
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        edges.append((u, v))
        return n, 1, edges
    n = rng.randint(3, 12)
    edges = [(i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1)]
    rng.shuffle(edges)
    keep = rng.randint(n, len(edges))
    edges = edges[:keep]
    if rng.random() < 0.35 and len(edges) < 2000:
        edges.append(edges[0])
    if rng.random() < 0.2 and len(edges) < 2000:
        edges.append((1, 1))
    k = rng.randint(1, min(n - 1, 5))
    return n, k, edges


def run_self_checks():
    s_out = oracle(SAMPLE_INPUT)
    ok, msg, score, flags = verify_certificate(SAMPLE_INPUT, s_out)
    assert ok and score == 2 and flags == [False, True, True], (ok, msg, score, flags)
    ok2, _, _, _ = verify_certificate(
        SAMPLE_INPUT,
        "case 1 NO\ncase 2 YES\n1 2 3\n1 1 4\ncase 3 NO\n",
    )
    assert ok2
    bad_dup, _, _, _ = verify_certificate(
        "1\n3 4 2\n1 2\n1 2\n2 3\n3 1\n",
        "case 1 YES\n1 1 2\n1 1 2\n1 2 3\n",
    )
    assert not bad_dup
    assert oracle_case(7, 8, 2, [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 6), (6, 7), (7, 5)]) is None


def build_suite():
    run_self_checks()
    suite = Suite(
        "MAMMOTH",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "self_loop", format_cases([(1, 1, [(1, 1)])]))
    suite.add("02_tiny", "n2_parallel_k1", format_cases([(2, 1, [(1, 2), (1, 2)])]))
    suite.add("02_tiny", "n2_k2_impossible", format_cases([(2, 2, [(1, 2), (1, 2)])]))
    suite.add("02_tiny", "n3_odd_k1", format_cases([(3, 1, [(1, 2), (2, 3), (3, 1)])]))
    suite.add("02_tiny", "n3_triangle_k2", format_cases([(3, 2, [(1, 2), (2, 3), (3, 1)])]))
    suite.add("02_tiny", "n4_k4_k3", format_cases([(4, 3, complete_graph(4))]))
    suite.add("02_tiny", "n4_k4_k2", format_cases([(4, 2, complete_graph(4))]))

    suite.add("03_boundary", "k_eq_n", format_cases([
        (3, 3, [(1, 2), (2, 3), (3, 1)]),
        (4, 4, complete_graph(4)),
        (5, 5, complete_graph(5)),
    ]))
    suite.add("03_boundary", "k_eq_n_minus_1", format_cases([
        (4, 3, complete_graph(4)),
        (5, 4, complete_graph(5)),
        (6, 5, complete_graph(6)),
    ]))
    suite.add("03_boundary", "odd_kn", format_cases([
        (5, 1, cycle_edges(5)),
        (5, 3, complete_graph(5)),
        (7, 3, complete_graph(7)),
    ]))
    suite.add("03_boundary", "max_n_cycle_k2", format_cases([(2000, 2, cycle_edges(2000))]))
    suite.add("03_boundary", "max_n_cycle_k1", format_cases([(2000, 1, cycle_edges(2000))]))
    suite.add("03_boundary", "dense_k63", format_cases([(63, 62, complete_graph(63)[:2000])]))
    suite.add("03_boundary", "dense_k64", format_cases([(64, 62, complete_graph(64)[:2000])]))

    suite.add("04_structured", "cycles_various", format_cases([
        (6, 2, cycle_edges(6)),
        (7, 2, cycle_edges(7)),
        (10, 1, cycle_edges(10)),
        (11, 1, cycle_edges(11)),
        (50, 2, cycle_edges(50)),
    ]))
    suite.add("04_structured", "star_and_path", format_cases([
        (6, 1, [(1, i) for i in range(2, 7)] + [(2, 3)]),
        (7, 1, [(1, i) for i in range(2, 8)] + [(2, 3)]),
        (10, 1, [(i, i + 1) for i in range(1, 10)] + [(1, 10)]),
        (12, 1, [(i, i + 1) for i in range(1, 12)] + [(1, 3)]),
    ]))
    suite.add("04_structured", "regular_rings", format_cases([
        (8, 2, regular_ring(8, 4)),
        (8, 3, regular_ring(8, 4)),
        (8, 4, regular_ring(8, 4)),
        (10, 3, regular_ring(10, 3)),
        (12, 2, regular_ring(12, 3)),
        (20, 4, regular_ring(20, 4)),
    ]))
    suite.add("04_structured", "bipartite", format_cases([
        (6, 2, [(i, 3 + j) for i in range(1, 4) for j in range(1, 4)]),
        (8, 2, [(i, 4 + j) for i in range(1, 5) for j in range(1, 5)]),
        (8, 3, [(i, 4 + j) for i in range(1, 5) for j in range(1, 5)]),
        (6, 3, [(i, 3 + j) for i in range(1, 4) for j in range(1, 4)]),
    ]))
    suite.add("04_structured", "disconnected", format_cases([
        (6, 2, cycle_edges(3) + [(i + 3, ((i + 1) % 3) + 4) for i in range(3)]),
        (6, 1, [(1, 2), (2, 3), (3, 1), (4, 5), (5, 6), (6, 4)]),
        (8, 1, [(1, 2), (2, 3), (3, 4), (4, 1), (5, 6), (6, 7), (7, 8), (8, 5)]),
    ]))

    petersen = [
        (1, 2), (2, 3), (3, 4), (4, 5), (5, 1),
        (6, 8), (8, 10), (10, 7), (7, 9), (9, 6),
        (1, 6), (2, 7), (3, 8), (4, 9), (5, 10),
    ]
    dumbbell_len2 = [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 6), (6, 7), (7, 5)]
    dumbbell_len1 = [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 6), (6, 4)]
    butterfly = [(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1)]
    blossom_deg = [
        (1, 2), (2, 3), (3, 4), (4, 5), (5, 1),
        (1, 6), (6, 7), (7, 8), (8, 6),
        (2, 9), (9, 10), (10, 11), (11, 9),
        (3, 12), (12, 13), (13, 14), (14, 12),
        (4, 15), (15, 16), (16, 17), (17, 15),
        (5, 18), (18, 19), (19, 20), (20, 18),
    ]
    suite.add("05_adversarial", "dumbbell_no", format_cases([(7, 2, dumbbell_len2)]))
    suite.add("05_adversarial", "dumbbell_yes", format_cases([(6, 2, dumbbell_len1)]))
    suite.add("05_adversarial", "butterfly_k2", format_cases([(5, 2, butterfly)]))
    suite.add("05_adversarial", "petersen_k2_k3", format_cases([(10, 2, petersen), (10, 3, petersen)]))
    suite.add("05_adversarial", "blossom_deg_k1_plus", format_cases([(20, 2, blossom_deg)]))
    suite.add("05_adversarial", "hub_and_triangles", format_cases([
        (7, 2, [(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1), (1, 6), (6, 7), (7, 1)]),
        (5, 2, [(1, 2), (1, 3), (1, 4), (1, 5), (2, 3), (4, 5)]),
    ]))

    def make_random_block(rng, per_seed):
        count = 20 if per_seed >= 20 else per_seed
        return format_cases([random_graph_case(rng) for _ in range(count)])

    suite.random_cases(make_random_block, seeds=32, per_seed=20)

    def make_exhaustive():
        items = []
        k4_edges = complete_graph(4)
        for mask in range(1, 1 << len(k4_edges)):
            edges = [k4_edges[i] for i in range(len(k4_edges)) if (mask >> i) & 1]
            if len(edges) < 4:
                continue
            for k in (1, 2, 3):
                items.append((f"n4_m{mask:02d}_k{k}", format_cases([(4, k, edges)])))
                if len(items) >= 24:
                    return items
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    for i in range(100):
        split_len = 500 + (i * 11) % 900
        max_in_cases.append((2000, 2, two_cycle_edges(2000, split_len)))
    suite.add("08_max_input", "t100_n2000_m2000", format_cases(max_in_cases))

    max_out_cases = []
    for i in range(100):
        max_out_cases.append((2000, 2, cycle_edges(2000, i * 17)))
    suite.add("09_max_output", "t100_n2000_l1", format_cases(max_out_cases))

    suite.add("10_format", "blank_lines_spaces", (
        "\n  3  \n\n"
        "  4   4   1\n"
        "1  2  \n  2 3\n3 1\n1 4\n\n"
        "3 3 2\n1 2\n2 3\n3 1\n\n"
        "4 4 2\n1 2\n2 3\n3 1\n1 4\n"
    ))

    state_cases = []
    for rep in range(6):
        state_cases.append((4, 1, [(1, 2), (2, 3), (3, 1), (1, 4)]))
        state_cases.append((4, 2, [(1, 2), (2, 3), (3, 1), (1, 4)]))
        state_cases.append((3, 2, [(1, 2), (2, 3), (3, 1)]))
        state_cases.append((6, 2, regular_ring(6, 4)))
        state_cases.append((20, 2, cycle_edges(20, rep)))
    suite.add("11_state", "mixed_repeated", format_cases(state_cases))

    suite.add("12_numeric", "max_ropes_shapes", format_cases([
        (2000, 2, cycle_edges(2000)),
        (1000, 4, regular_ring(1000, 4)),
        (500, 8, regular_ring(500, 8)),
        (400, 10, regular_ring(400, 10)),
        (200, 20, regular_ring(200, 20)),
    ]))

    long_run_cases = []
    rng_lr = random.Random(20261313)
    for i in range(40):
        mode = i % 4
        if mode == 0:
            n = 200
            edges = regular_ring(n, 6)
            for _ in range(120):
                u = rng_lr.randint(1, n)
                v = rng_lr.randint(1, n)
                if u != v:
                    edges.append((min(u, v), max(u, v)))
            edges = sorted(set(edges))[:2000]
            long_run_cases.append((n, 4, edges))
        elif mode == 1:
            n = 60
            edges = complete_graph(n)
            rng_lr.shuffle(edges)
            long_run_cases.append((n, 20, edges))
        elif mode == 2:
            n = 120
            edges = regular_ring(n, 5)
            for _ in range(30):
                u = rng_lr.randint(1, n)
                v = rng_lr.randint(1, n)
                if u != v:
                    edges.append((min(u, v), max(u, v)))
            edges = sorted(set(edges))[:2000]
            long_run_cases.append((n, 3, edges))
        else:
            n = 400
            edges = regular_ring(n, 4)
            for _ in range(40):
                u = rng_lr.randint(1, n)
                v = rng_lr.randint(1, n)
                if u != v:
                    edges.append((min(u, v), max(u, v)))
            edges = sorted(set(edges))[:2000]
            long_run_cases.append((n, 2, edges))
    suite.add("13_long_run", "t40_hard_mix", format_cases(long_run_cases))

    extreme_cases = []
    for i in range(50):
        if i % 5 == 0:
            extreme_cases.append((2000, 2, cycle_edges(2000, i * 13)))
        elif i % 5 == 1:
            extreme_cases.append((1000, 4, regular_ring(1000, 4)))
        elif i % 5 == 2:
            extreme_cases.append((63, 62, complete_graph(63)[:2000]))
        elif i % 5 == 3:
            extreme_cases.append((2000, 1, two_cycle_edges(2000, 1000)))
        else:
            extreme_cases.append((500, 8, regular_ring(500, 8)))
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    env_text = (
        "002\r\n"
        "004\t004\t001  \r\n"
        "001 002\r\n"
        "002\t003\r\n"
        "003 001\r\n"
        "001 004\r\n"
        "003 003 002\r\n"
        "1 2\r\n2 3\r\n3 1"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_noeol", env_text, expected=oracle(env_text), raw=True)

    chain_edges = [(i, i + 1) for i in range(1, 2000)] + [(1, 2000)]
    caterpillar = [(i, i + 1) for i in range(1, 1000)] + [(i, 1000 + i) for i in range(1, 1001)] + [(1, 1000)]
    suite.add("16_recursion", "depth_2000_chain_k1", format_cases([
        (2000, 1, chain_edges),
        (2000, 1, caterpillar),
    ]))

    suite.add("17_memory", "max_edges_and_nodes", format_cases([
        (2000, 2, cycle_edges(2000, 123)),
        (64, 30, complete_graph(64)[:2000]),
        (1000, 4, regular_ring(1000, 4)),
    ]))

    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers for graph vertices, edges, and rope lengths; no floating-point arithmetic exists.",
    )

    star_hub = [(1, i) for i in range(2, 2001)] + [(2, 3)]
    parallel_tri = [(1, 2), (2, 3), (3, 1), (1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1)]
    suite.add("19_collision", "hub_and_parallels", format_cases([
        (2000, 1, star_hub),
        (5, 2, parallel_tri),
        (4, 2, [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3), (2, 4), (1, 2), (3, 4)]),
    ]))

    trap_forced_l2 = [(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1), (2, 4), (3, 5)]
    trap_blossom = [
        (1, 2), (2, 3), (3, 4), (4, 5), (5, 1),
        (1, 6), (6, 7), (7, 8), (8, 6),
        (2, 9), (9, 10), (10, 11), (11, 9),
        (3, 12), (12, 13), (13, 14), (14, 12),
        (4, 15), (15, 16), (16, 17), (17, 15),
        (5, 18), (18, 19), (19, 20), (20, 18),
    ]
    trap_l1_conflict = [(1, 2), (2, 3), (3, 1), (1, 4), (2, 4), (3, 4), (1, 5), (2, 5), (3, 5), (4, 5)]
    suite.add("20_heuristic_trap", "forced_l2_and_blossom", format_cases([
        (5, 2, trap_forced_l2),
        (20, 2, trap_blossom),
        (5, 2, trap_l1_conflict),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
