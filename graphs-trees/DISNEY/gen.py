#!/usr/bin/env python3
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 10 ** 18


def parse_input(text):
    tokens = [int(tok) for tok in text.split()]
    pos = 0
    case_count = tokens[pos]
    pos += 1
    cases = []
    for _ in range(case_count):
        n = tokens[pos]
        m = tokens[pos + 1]
        k = tokens[pos + 2]
        pos += 3
        edges = []
        for _ in range(m):
            a = tokens[pos] - 1
            b = tokens[pos + 1] - 1
            d = tokens[pos + 2]
            pos += 3
            edges.append((a, b, d))
        attrs = []
        for _ in range(k):
            p = tokens[pos] - 1
            t = tokens[pos + 1]
            ft = tokens[pos + 2]
            ni = tokens[pos + 3]
            pos += 4
            fs = [tokens[pos + j] - 1 for j in range(ni)]
            pos += ni
            attrs.append((p, t, ft, fs))
        cases.append((n, edges, attrs))
    return cases


def dijkstra_single(n, adj, src):
    dist = [INF] * n
    dist[src] = 0
    heap = [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if d != dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


def solve_case_held_karp_all_fp(n, adj, attrs):
    k = len(attrs)
    if k == 0:
        return 0
    sites = [attrs[i][0] for i in range(k)]
    waits = [attrs[i][2] for i in range(k)]
    unique_sites = sorted(set([0] + sites))
    pos_of = {u: idx for idx, u in enumerate(unique_sites)}
    u_count = len(unique_sites)
    dmat = []
    for u in unique_sites:
        row = dijkstra_single(n, adj, u)
        dmat.append([row[v] for v in unique_sites])
    site_ids = [pos_of[u] for u in sites]
    full = (1 << k) - 1
    dp = [[INF] * u_count for _ in range(1 << k)]
    dp[0][0] = 0
    for mask in range(full):
        row = dp[mask]
        for u in range(u_count):
            cur = row[u]
            if cur >= INF:
                continue
            rem = full ^ mask
            for i in range(k):
                bit = 1 << i
                if rem & bit:
                    nxt = site_ids[i]
                    nm = mask | bit
                    val = cur + dmat[u][nxt] + waits[i]
                    if val < dp[nm][nxt]:
                        dp[nm][nxt] = val
    ans = INF
    for u in range(u_count):
        val = dp[full][u] + dmat[u][0]
        if val < ans:
            ans = val
    return ans


def solve_case_oracle(n, edges, attrs):
    k = len(attrs)
    if k == 0:
        return 0
    adj = [[] for _ in range(n)]
    for a, b, d in edges:
        adj[a].append((b, d))
        adj[b].append((a, d))
    pass_mask = [0] * n
    attr_at = [[] for _ in range(n)]
    for i, (p, t, ft, fs) in enumerate(attrs):
        attr_at[p].append(i)
        bit = 1 << i
        for u in fs:
            pass_mask[u] |= bit
    full = (1 << k) - 1
    if (pass_mask[0] & full) == full:
        return solve_case_held_karp_all_fp(n, adj, attrs)

    has_attr = [bool(attr_at[u]) for u in range(n)]
    dist_map = [[INF] * n for _ in range(n)]
    for u in range(n):
        dist_map[u][u] = 0
    for a, b, d in edges:
        if d < dist_map[a][b]:
            dist_map[a][b] = d
            dist_map[b][a] = d
    for u in range(n):
        if u == 0 or has_attr[u] or pass_mask[u] != 0:
            dist_map[u] = dijkstra_single(n, adj, u)

    rep_of = {}
    kept = []
    for u in range(n):
        if not (u == 0 or has_attr[u] or pass_mask[u] != 0):
            continue
        if u != 0 and not has_attr[u]:
            sig = (pass_mask[u], tuple(dist_map[u][v] for v in range(n) if v != u))
            is_twin = False
            for prev in kept:
                if prev != 0 and not has_attr[prev] and pass_mask[prev] == pass_mask[u]:
                    same = True
                    for v in range(n):
                        if v == prev or v == u:
                            continue
                        if dist_map[prev][v] != dist_map[u][v]:
                            same = False
                            break
                    if same:
                        rep_of[u] = prev
                        is_twin = True
                        break
            if is_twin:
                continue
        rep_of[u] = u
        kept.append(u)

    if len(kept) < n:
        idx_of = {u: idx for idx, u in enumerate(kept)}
        kn = len(kept)
        kadj = [[] for _ in range(kn)]
        for i, u in enumerate(kept):
            for j, v in enumerate(kept):
                if i != j and dist_map[u][v] < INF:
                    kadj[i].append((j, dist_map[u][v]))
        kpass = [pass_mask[u] for u in kept]
        kattr_at = [attr_at[u] for u in kept]
    else:
        kn = n
        kadj = adj
        kpass = pass_mask
        kattr_at = attr_at

    start_held = kpass[0]
    best = {(0, 0, start_held): 0}
    heap = [(0, 0, 0, start_held)]
    while heap:
        cost, u, done, held = heapq.heappop(heap)
        if best.get((u, done, held), INF) != cost:
            continue
        if done == full and u == 0:
            return cost
        for i in kattr_at[u]:
            bit = 1 << i
            if not (done & bit):
                nd = done | bit
                nh = held & (~bit)
                nc = cost + (attrs[i][2] if (held & bit) else attrs[i][1])
                st = (u, nd, nh)
                if nc < best.get(st, INF):
                    best[st] = nc
                    heapq.heappush(heap, (nc, u, nd, nh))
        if done == full:
            for v, w in kadj[u]:
                if v == 0:
                    nc = cost + w
                    st = (0, full, 0)
                    if nc < best.get(st, INF):
                        best[st] = nc
                        heapq.heappush(heap, (nc, 0, full, 0))
            if kadj is adj:
                d0 = dist_map[u][0]
                nc = cost + d0
                st = (0, full, 0)
                if nc < best.get(st, INF):
                    best[st] = nc
                    heapq.heappush(heap, (nc, 0, full, 0))
            continue
        for v, w in kadj[u]:
            nh = (held | kpass[v]) & (~done)
            nc = cost + w
            st = (v, done, nh)
            if nc < best.get(st, INF):
                best[st] = nc
                heapq.heappush(heap, (nc, v, done, nh))
    return -1


def oracle(text):
    cases = parse_input(text)
    out = []
    for idx, (n, edges, attrs) in enumerate(cases, start=1):
        out.append(f"Case #{idx}: {solve_case_oracle(n, edges, attrs)}")
    return "\n".join(out) + "\n"


def format_case(n, edges, attrs):
    lines = [f"{n} {len(edges)} {len(attrs)}"]
    for a, b, d in edges:
        lines.append(f"{a} {b} {d}")
    for p, t, ft, fs in attrs:
        lines.append(f"{p} {t} {ft} {len(fs)} " + " ".join(str(x) for x in fs))
    return "\n".join(lines)


def pack_cases(case_list):
    return f"{len(case_list)}\n" + "\n".join(case_list) + "\n"


def make_connected_edges(rng, n, extra_prob=0.3, lo=0, hi=10000):
    edges = {}
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    for i in range(1, n):
        u = perm[i]
        v = perm[rng.randint(0, i - 1)]
        a, b = (u, v) if u < v else (v, u)
        edges[(a, b)] = rng.randint(lo, hi)
    if extra_prob > 0:
        for i in range(1, n + 1):
            for j in range(i + 1, n + 1):
                if (i, j) not in edges and rng.random() < extra_prob:
                    edges[(i, j)] = rng.randint(lo, hi)
    return [(a, b, d) for (a, b), d in edges.items()]


def make_random_case(rng, max_n=12, max_k=5, hi_w=1000, zero_prob=0.05):
    n = rng.randint(1, max_n)
    k = rng.randint(0, max_k)
    if n == 1:
        edges = []
    else:
        shape = rng.random()
        if shape < 0.25:
            edges = make_connected_edges(rng, n, extra_prob=0.0, lo=0 if rng.random() < zero_prob else 1, hi=hi_w)
        elif shape < 0.55:
            edges = make_connected_edges(rng, n, extra_prob=rng.uniform(0.1, 0.5), lo=0 if rng.random() < zero_prob else 1, hi=hi_w)
        else:
            edges = make_connected_edges(rng, n, extra_prob=1.0, lo=0 if rng.random() < zero_prob else 1, hi=hi_w)
    attrs = []
    for _ in range(k):
        p = rng.randint(1, n)
        t = 0 if rng.random() < zero_prob else rng.randint(0, hi_w)
        ft = 0 if rng.random() < zero_prob else rng.randint(0, t)
        ni = rng.randint(1, min(n, 6))
        fs = [rng.randint(1, n) for _ in range(ni)]
        attrs.append((p, t, ft, fs))
    return format_case(n, edges, attrs)


def verify_oracle_asserts():
    sample = (
        "2\n"
        "4 5 2\n1 2 8\n2 3 4\n3 4 19\n4 1 6\n2 4 7\n"
        "2 25 18 1 3\n4 12 6 1 3\n"
        "4 6 2\n1 2 5\n1 4 4\n3 1 1\n3 2 1\n3 4 1\n2 4 10\n"
        "2 8 3 1 4\n4 8 3 1 2\n"
    )
    assert oracle(sample) == "Case #1: 53\nCase #2: 14\n"
    assert oracle("1\n1 0 0\n") == "Case #1: 0\n"
    assert oracle("1\n1 0 1\n1 100 7 1 1\n") == "Case #1: 7\n"
    assert oracle("1\n2 1 1\n1 2 5\n2 10 4 1 1\n") == "Case #1: 14\n"


def max_input_bytes_target():
    edges = [(i, j, 10000) for i in range(1, 51) for j in range(i + 1, 51)]
    all_nodes = list(range(1, 51))
    attrs = [(50, 10000, 10000, all_nodes) for _ in range(8)]
    one = format_case(50, edges, attrs)
    return len(pack_cases([one] * 25).encode("utf-8"))


def max_output_bytes_target():
    return len("".join(f"Case #{i}: 1060000\n" for i in range(1, 26)).encode("utf-8"))


def main():
    verify_oracle_asserts()
    suite = Suite(
        "DISNEY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes_target(),
        max_output_bytes=max_output_bytes_target(),
    )

    sample = (
        "2\n"
        "4 5 2\n"
        "1 2 8\n"
        "2 3 4\n"
        "3 4 19\n"
        "4 1 6\n"
        "2 4 7\n"
        "2 25 18 1 3\n"
        "4 12 6 1 3\n"
        "4 6 2\n"
        "1 2 5\n"
        "1 4 4\n"
        "3 1 1\n"
        "3 2 1\n"
        "3 4 1\n"
        "2 4 10\n"
        "2 8 3 1 4\n"
        "4 8 3 1 2\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "n1_k0", "1\n1 0 0\n")
    suite.add("02_tiny", "n1_k1_self_fp", "1\n1 0 1\n1 100 13 1 1\n")
    suite.add("02_tiny", "n1_k8_all_zero", pack_cases([format_case(1, [], [(1, 0, 0, [1])] * 8)]))
    suite.add("02_tiny", "n2_k0", "1\n2 1 0\n1 2 42\n")
    suite.add("02_tiny", "n2_k1_zero_edge", "1\n2 1 1\n1 2 0\n2 50 10 1 1\n")
    suite.add("02_tiny", "n2_k1_fp_at_p", "1\n2 1 1\n1 2 5\n2 50 10 1 2\n")

    suite.add("03_boundary", "k0_max_n_m", pack_cases([
        format_case(50, [(i, j, 10000) for i in range(1, 51) for j in range(i + 1, 51)], [])
    ]))
    suite.add("03_boundary", "detour_ties", pack_cases([
        format_case(3, [(1, 2, 10), (2, 3, 5), (1, 3, 10)], [(2, 100, 90, [3])]),
        format_case(3, [(1, 2, 10), (2, 3, 5), (1, 3, 10)], [(2, 100, 89, [3])]),
        format_case(3, [(1, 2, 10), (2, 3, 5), (1, 3, 10)], [(2, 100, 91, [3])]),
        format_case(3, [(1, 2, 10), (2, 3, 5), (1, 3, 10)], [(2, 100, 100, [3])]),
    ]))
    suite.add("03_boundary", "dup_fp_entries", pack_cases([
        format_case(4, [(1, 2, 3), (2, 3, 4), (3, 4, 5), (4, 1, 6)], [
            (2, 100, 10, [3, 3, 3, 4, 4]),
            (4, 100, 20, [2, 2, 1, 1]),
        ])
    ]))
    suite.add("03_boundary", "max_single_chain", pack_cases([
        format_case(50, [(i, i + 1, 10000) for i in range(1, 50)], [
            (50, 10000, 10000, [50])
        ])
    ]))
    suite.add("03_boundary", "max_k8_same_node_zero_ft", pack_cases([
        format_case(50, [(i, i + 1, 10000) for i in range(1, 50)], [
            (50, 10000, 0, [50]) for _ in range(8)
        ])
    ]))

    suite.add("04_structured", "star_hub_1", pack_cases([
        format_case(9, [(1, i, i * 3) for i in range(2, 10)], [
            (i, 50, 5, [2 + ((i - 1) % 8)]) for i in range(2, 10)
        ])
    ]))
    suite.add("04_structured", "star_hub_2", pack_cases([
        format_case(8, [(2, i, 4) for i in range(1, 9) if i != 2], [
            (i, 40, 2, [2 if i % 2 == 0 else 8]) for i in range(3, 9)
        ])
    ]))
    suite.add("04_structured", "chain_interleaved", pack_cases([
        format_case(10, [(i, i + 1, i) for i in range(1, 10)], [
            (2 + i, 80, 10, [10 - i]) for i in range(7)
        ])
    ]))
    suite.add("04_structured", "cycle_opposing_fp", pack_cases([
        format_case(12, [(i, (i % 12) + 1, 2) for i in range(1, 13)], [
            (2 + i, 30, 3, [((2 + i + 5) % 12) + 1]) for i in range(6)
        ])
    ]))
    suite.add("04_structured", "same_location_k8", pack_cases([
        format_case(6, [(i, j, abs(i - j) * 2) for i in range(1, 7) for j in range(i + 1, 7)], [
            (4, 100, 5 * i, [2 + (i % 5), 6]) for i in range(8)
        ])
    ]))
    suite.add("04_structured", "complete_equal_k6", pack_cases([
        format_case(10, [(i, j, 7) for i in range(1, 11) for j in range(i + 1, 11)], [
            (2 + i, 50, 10, [8 + (i % 3)]) for i in range(6)
        ])
    ]))
    suite.add("04_structured", "zero_cost_hub", pack_cases([
        format_case(10, [(1, i, 0) for i in range(2, 6)] + [(i, i + 1, 10) for i in range(5, 10)], [
            (6 + i, 100, 1, [2 + i]) for i in range(4)
        ])
    ]))

    suite.add("05_adversarial", "mutual_fp_revisit_4", pack_cases([
        format_case(5, [(i, j, 1) for i in range(1, 6) for j in range(i + 1, 6)], [
            (2, 50, 1, [3]),
            (3, 50, 1, [4]),
            (4, 50, 1, [5]),
            (5, 50, 1, [2]),
        ])
    ]))
    suite.add("05_adversarial", "fp_on_shortest_path", pack_cases([
        format_case(5, [(1, 2, 5), (2, 3, 5), (1, 3, 10), (3, 4, 3), (4, 5, 3), (3, 5, 6)], [
            (3, 100, 0, [2]),
            (5, 100, 0, [4]),
        ])
    ]))
    suite.add("05_adversarial", "zero_weight_cycle_k8", pack_cases([
        format_case(10, [(i, (i % 10) + 1, 0) for i in range(1, 11)], [
            (2 + i, 10000, 0, [10 - i]) for i in range(8)
        ])
    ]))
    suite.add("05_adversarial", "heavy_direct_bypass", pack_cases([
        format_case(10, [(1, 10, 10000)] + [(i, i + 1, 1) for i in range(1, 10)], [
            (10, 10000, 0, [5]),
            (9, 10000, 0, [4]),
            (8, 10000, 0, [3]),
        ])
    ]))
    suite.add("05_adversarial", "multi_hop_fp_chain_k6", pack_cases([
        format_case(14, [(i, i + 1, 2) for i in range(1, 14)] + [(1, 14, 100)], [
            (2 + i * 2, 200, 5, [3 + i * 2]) for i in range(6)
        ])
    ]))
    eq_edges = [(i, j, 100) for i in range(1, 51) for j in range(i + 1, 51)]
    eq_fps = [[] for _ in range(8)]
    for u in range(2, 51):
        eq_fps[(u - 2) % 8].append(u)
    eq_attrs = [(10 + i, 10000, 0, eq_fps[i]) for i in range(8)]
    suite.add("05_adversarial", "distinct_1bit_n50_k8", pack_cases([format_case(50, eq_edges, eq_attrs)]))

    def make_random_batch(rng, per_seed):
        batch = []
        for idx in range(per_seed):
            if idx < 2:
                batch.append(make_random_case(rng, max_n=5, max_k=7, hi_w=20, zero_prob=0.15))
            elif idx < 5:
                batch.append(make_random_case(rng, max_n=10, max_k=5, hi_w=10000, zero_prob=0.05))
            else:
                batch.append(make_random_case(rng, max_n=8, max_k=4, hi_w=500, zero_prob=0.05))
        return pack_cases(batch)

    suite.random_cases(make_random_batch, seeds=32, per_seed=10)

    def make_exhaustive():
        items = []
        idx = 0
        for p1 in (1, 2, 3):
            for p2 in (1, 2, 3):
                for f1 in (1, 2, 3):
                    for f2 in (1, 2, 3):
                        if (p1 + p2 + f1 + f2) % 3 == 0:
                            batch = [
                                format_case(3, [(1, 2, 4), (2, 3, 3), (1, 3, 6)], [
                                    (p1, 20, 5, [f1]),
                                    (p2, 20, 5, [f2]),
                                ])
                            ]
                            items.append((f"n3k2_{idx:02d}", pack_cases(batch)))
                            idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_edges = [(i, j, 10000) for i in range(1, 51) for j in range(i + 1, 51)]
    all_nodes = list(range(1, 51))
    max_attrs = [(50, 10000, 10000, all_nodes) for _ in range(8)]
    suite.add("08_max_input", "t25_n50_m1225_k8", pack_cases([format_case(50, max_edges, max_attrs)] * 25))

    chain_edges = [(i, i + 1, 10000) for i in range(1, 50)]
    chain_attrs = [(50, 10000, 10000, [50]) for _ in range(8)]
    suite.add("09_max_output", "t25_chain_7digit", pack_cases([format_case(50, chain_edges, chain_attrs)] * 25))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  2  \n\n  4   5   2  \n\n1 2 8\n2 3 4  \n  3 4 19\n4 1 6\n2 4 7\n\n"
        "2 25 18 1 3\n4 12 6 1 3\n\n\n"
        "4 6 2\n1 2 5\n1 4 4\n3 1 1\n3 2 1\n3 4 1\n2 4 10\n"
        "2 8 3 1 4\n4 8 3 1 2  \n\n",
        expected="Case #1: 53\nCase #2: 14\n",
        raw=True,
    )

    mixed_state = [
        format_case(50, max_edges, max_attrs),
        format_case(1, [], []),
        format_case(4, [(1, 2, 8), (2, 3, 4), (3, 4, 19), (4, 1, 6), (2, 4, 7)], [
            (2, 25, 18, [3]),
            (4, 12, 6, [3]),
        ]),
        format_case(1, [], [(1, 10, 0, [1])]),
        format_case(4, [(1, 2, 8), (2, 3, 4), (3, 4, 19), (4, 1, 6), (2, 4, 7)], [
            (2, 25, 18, [3]),
            (4, 12, 6, [3]),
        ]),
        format_case(50, chain_edges, chain_attrs),
        format_case(1, [], []),
    ] * 3 + [
        format_case(4, [(1, 2, 5), (1, 4, 4), (3, 1, 1), (3, 2, 1), (3, 4, 1), (2, 4, 10)], [
            (2, 8, 3, [4]),
            (4, 8, 3, [2]),
        ]),
        format_case(1, [], [(1, 10000, 10000, [1])] * 8),
        format_case(2, [(1, 2, 10000)], [(2, 10000, 0, [1])]),
        format_case(1, [], []),
    ]
    suite.add("11_state", "mixed_25_cases", pack_cases(mixed_state))

    numeric_cases = [
        format_case(50, chain_edges, [(50, 10000, 10000, [50])] * 8),
        format_case(50, chain_edges, [(50, 10000, 0, [50])] * 8),
        format_case(50, [(i, i + 1, 0) for i in range(1, 50)], [(50, 0, 0, [50])] * 8),
        format_case(50, [(i, i + 1, 0) for i in range(1, 50)], [(50, 10000, 0, [1])] * 8),
        format_case(50, [(i, i + 1, 10000) for i in range(1, 50)], [
            (50, 10000, 0, [2 + i]) for i in range(8)
        ]),
    ]
    suite.add("12_numeric", "extreme_sums_and_zeros", pack_cases(numeric_cases))

    long_run_cases = []
    for t in range(25):
        w = 100 + t * 50
        edges = [(i, j, w) for i in range(1, 51) for j in range(i + 1, 51)]
        fps = [[] for _ in range(8)]
        for u in range(2, 51):
            fps[(u - 2 + t) % 8].append(u)
        attrs = [(10 + ((i + t) % 8), 10000, t * 10, fps[i]) for i in range(8)]
        long_run_cases.append(format_case(50, edges, attrs))
    suite.add("13_long_run", "t25_n50_m1225_k8_distinct_fp", pack_cases(long_run_cases))

    extreme_cases = []
    for t in range(25):
        edges = [(i, j, 10000 if (i + j + t) % 3 else 1) for i in range(1, 51) for j in range(i + 1, 51)]
        attrs = [(50 - i, 10000, 0 if i % 2 == 0 else 10000, list(range(1, 51))) for i in range(8)]
        extreme_cases.append(format_case(50, edges, attrs))
    suite.add("14_extreme", "t25_max_all_combined", pack_cases(extreme_cases))

    envelope_raw = (
        "0002\r\n"
        "\t0004\t0005\t0002  \r\n"
        "\r\n"
        "001 002 0000000008\r\n"
        "2\t3\t4\r\n"
        "3 4 0019   \r\n"
        "4 1 6\r\n"
        "2 4 7\r\n"
        "   \r\n"
        "02 0025 0018 01 00003\r\n"
        "4 12 6 1 3\r\n"
        "4\t6\t2\r\n"
        "1 2 5\r\n"
        "1 4 4\r\n"
        "3 1 1\r\n"
        "3 2 1\r\n"
        "3 4 1\r\n"
        "2 4 10\r\n"
        "2 8 3 1 4\r\n"
        "4 8 3 1 2"
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        envelope_raw,
        expected="Case #1: 53\nCase #2: 14\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Solution uses iterative Floyd-Warshall and bottom-up subset DP with N <= 50 and K <= 8; no unbounded recursion depth exists.",
    )

    suite.add("17_memory", "t25_full_dp_table_n50_k8", pack_cases([format_case(50, eq_edges, eq_attrs)] * 25))

    suite.skip(
        "18_precision",
        "All road distances, attraction waits, and FastPass waits are exact non-negative integers in [0, 10000]; no floating-point math exists.",
    )

    suite.skip(
        "19_collision",
        "Locations 1..50 and attractions 0..7 are indexed directly inside fixed flat arrays; no hash table or arbitrary key set exists.",
    )

    trap_cases = [
        format_case(4, [(1, 2, 1), (2, 3, 10), (3, 4, 1), (1, 4, 10), (2, 4, 10), (1, 3, 10)], [
            (2, 100, 0, [3]),
            (4, 100, 0, [2]),
        ]),
        format_case(5, [(1, 2, 10), (2, 3, 10), (3, 4, 10), (4, 5, 10), (1, 5, 10)], [
            (2, 50, 0, [4]),
            (5, 50, 49, [3]),
        ]),
        format_case(4, [(1, 2, 5), (1, 4, 4), (3, 1, 1), (3, 2, 1), (3, 4, 1), (2, 4, 10)], [
            (2, 8, 3, [4]),
            (4, 8, 3, [2]),
        ]),
    ]
    suite.add("20_heuristic_trap", "greedy_fp_and_nearest_fail", pack_cases(trap_cases))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}/{report['max_input_target']}, max_out={report['max_output_bytes']}/{report['max_output_target']}")


if __name__ == "__main__":
    main()
