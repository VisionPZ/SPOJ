#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """1
4 4
2 1 7 8
3 2 4 6
4 2 2 4
1 4 3 5
"""


def find_root(parent, node):
    root = node
    while parent[root] != root:
        root = parent[root]
    cur = node
    while parent[cur] != root:
        nxt = parent[cur]
        parent[cur] = root
        cur = nxt
    return root


def oracle(text):
    tokens = list(map(int, text.split()))
    test_count = tokens[0]
    pos = 1
    results = []
    for _ in range(test_count):
        city_count = tokens[pos]
        track_count = tokens[pos + 1]
        pos += 2
        if city_count <= 1:
            total = 0
            for _ in range(track_count):
                destroy_cost = tokens[pos + 2]
                rebuild_cost = tokens[pos + 3]
                pos += 4
                total += rebuild_cost if rebuild_cost < destroy_cost else destroy_cost
            results.append(str(total))
            continue
        parent = list(range(city_count))
        rank = [0] * city_count
        components = city_count
        base_cost = 0
        positive_edges = []
        append_edge = positive_edges.append
        for _ in range(track_count):
            a = tokens[pos] - 1
            b = tokens[pos + 1] - 1
            d = tokens[pos + 2]
            r = tokens[pos + 3]
            pos += 4
            if r <= d:
                base_cost += r
                if a != b:
                    ra = find_root(parent, a)
                    rb = find_root(parent, b)
                    if ra != rb:
                        if rank[ra] < rank[rb]:
                            parent[ra] = rb
                        elif rank[ra] > rank[rb]:
                            parent[rb] = ra
                        else:
                            parent[rb] = ra
                            rank[ra] += 1
                        components -= 1
            else:
                base_cost += d
                if a != b:
                    append_edge(((r - d) << 20) | (a << 10) | b)
        if components > 1 and positive_edges:
            positive_edges.sort()
            for packed in positive_edges:
                if components == 1:
                    break
                b = packed & 1023
                a = (packed >> 10) & 1023
                ra = find_root(parent, a)
                rb = find_root(parent, b)
                if ra != rb:
                    if rank[ra] < rank[rb]:
                        parent[ra] = rb
                    elif rank[ra] > rank[rb]:
                        parent[rb] = ra
                    else:
                        parent[rb] = ra
                        rank[ra] += 1
                    base_cost += packed >> 20
                    components -= 1
        results.append(str(base_cost))
    return "\n".join(results) + "\n"


def brute_force_case(n, edges):
    best = None
    m = len(edges)
    for mask in range(1 << m):
        parent = list(range(n))
        cost = 0
        for i in range(m):
            a, b, d, r = edges[i]
            if (mask >> i) & 1:
                cost += r
                ra = find_root(parent, a - 1)
                rb = find_root(parent, b - 1)
                if ra != rb:
                    parent[ra] = rb
            else:
                cost += d
        root0 = find_root(parent, 0)
        connected = True
        for v in range(1, n):
            if find_root(parent, v) != root0:
                connected = False
                break
        if connected and (best is None or cost < best):
            best = cost
    return best


def prim_reference(n, edges):
    base = 0
    adj = {}
    for a, b, d, r in edges:
        if r <= d:
            base += r
            w = 0
        else:
            base += d
            w = r - d
        if a != b:
            u, v = (a - 1, b - 1) if a < b else (b - 1, a - 1)
            prev = adj.get((u, v))
            if prev is None or w < prev:
                adj[(u, v)] = w
    visited = [False] * n
    dist = [None] * n
    dist[0] = 0
    extra = 0
    for _ in range(n):
        nxt = -1
        best = None
        for v in range(n):
            if not visited[v] and dist[v] is not None:
                if best is None or dist[v] < best:
                    best = dist[v]
                    nxt = v
        if nxt == -1:
            for v in range(n):
                if not visited[v]:
                    nxt = v
                    best = 0
                    break
        visited[nxt] = True
        extra += best
        for v in range(n):
            if not visited[v]:
                u1, v1 = (nxt, v) if nxt < v else (v, nxt)
                w = adj.get((u1, v1))
                if w is not None and (dist[v] is None or w < dist[v]):
                    dist[v] = w
    return base + extra


def format_case(n, edges):
    lines = [f"{n} {len(edges)}"]
    lines.extend(f"{a} {b} {d} {r}" for a, b, d, r in edges)
    return "\n".join(lines)


def format_multi(cases):
    parts = [str(len(cases))]
    for n, edges in cases:
        parts.append(format_case(n, edges))
    return "\n".join(parts) + "\n"


def make_connected_random(rng, n, m, d_lo=1, d_hi=1000000, r_lo=1, r_hi=1000000, allow_self=True):
    edges = []
    if n > 1 and m >= n - 1:
        perm = list(range(1, n + 1))
        rng.shuffle(perm)
        for i in range(1, n):
            a = perm[i]
            b = perm[rng.randrange(i)]
            edges.append((a, b, rng.randint(d_lo, d_hi), rng.randint(r_lo, r_hi)))
    while len(edges) < m:
        if n == 1:
            a = b = 1
        elif allow_self:
            a = rng.randint(1, n)
            b = rng.randint(1, n)
        else:
            a = rng.randint(1, n)
            b = rng.randint(1, n - 1)
            if b >= a:
                b += 1
        edges.append((a, b, rng.randint(d_lo, d_hi), rng.randint(r_lo, r_hi)))
    return edges


def make_trace():
    lines = ["1", "4 4", "2 1 7 8", "3 2 4 6", "4 2 2 4", "1 4 3 5"]
    text = "\n".join(lines) + "\n"
    tokens = list(map(int, text.split()))
    n, m = tokens[1], tokens[2]
    print(f"n={n} m={m}")
    base = 0
    pos_edges = []
    idx = 3
    for e in range(1, m + 1):
        a, b, d, r = tokens[idx], tokens[idx + 1], tokens[idx + 2], tokens[idx + 3]
        idx += 4
        if r <= d:
            base += r
            print(f"edge {e}: ({a},{b}) d={d} r={r} rebuild now, base={base}")
        else:
            base += d
            extra = r - d
            pos_edges.append((extra, a, b))
            print(f"edge {e}: ({a},{b}) d={d} r={r} defer extra={extra}, base={base}")
    pos_edges.sort()
    parent = list(range(n))
    total = base
    for extra, a, b in pos_edges:
        ra = find_root(parent, a - 1)
        rb = find_root(parent, b - 1)
        if ra != rb:
            parent[ra] = rb
            total += extra
            print(f"pick ({a},{b}) extra={extra}, total={total}")
        else:
            print(f"skip ({a},{b}) extra={extra} (already connected)")
    print(f"answer={total}")
    assert total == int(oracle(text).strip())


def run_cross_checks():
    assert oracle(SAMPLE_INPUT) == "21\n"
    sample_edges = [(2, 1, 7, 8), (3, 2, 4, 6), (4, 2, 2, 4), (1, 4, 3, 5)]
    assert brute_force_case(4, sample_edges) == 21
    assert prim_reference(4, sample_edges) == 21
    rng = random.Random(20260707)
    for _ in range(150):
        n = rng.randint(1, 5)
        m = rng.randint(n - 1, 9)
        edges = make_connected_random(rng, n, m, 1, 20, 1, 20, allow_self=True)
        txt = format_multi([(n, edges)])
        got_kruskal = int(oracle(txt).strip())
        got_brute = brute_force_case(n, edges)
        got_prim = prim_reference(n, edges)
        assert got_kruskal == got_brute == got_prim
    for _ in range(60):
        n = rng.randint(2, 40)
        m = rng.randint(n - 1, 200)
        edges = make_connected_random(rng, n, m, 1, 1000000, 1, 1000000, allow_self=True)
        txt = format_multi([(n, edges)])
        assert int(oracle(txt).strip()) == prim_reference(n, edges)


def make_large_max_input(seed, mode):
    rng = random.Random(seed)
    n = 1000
    m = 1000000
    parts = [f"1\n{n} {m}\n"]
    lines = []
    append = lines.append
    ri = rng.randint
    if mode == "max_input":
        for i in range(1, n):
            append(f"{i} {i + 1} {ri(1, 1000000)} {ri(1, 1000000)}")
        for _ in range(m - (n - 1)):
            append(f"{ri(1, n)} {ri(1, n)} {ri(1, 1000000)} {ri(1, 1000000)}")
    else:
        for i in range(1, n):
            append(f"{i} {i + 1} 1 1000000")
        for idx in range(m - (n - 1)):
            a = 1 + (idx % n)
            b = 1 + ((idx * 37 + 13) % n)
            if idx % 3 == 0:
                append(f"{a} {b} 1000000 1000000")
            elif idx % 3 == 1:
                append(f"{a} {b} 1000000 1")
            else:
                append(f"{a} {b} 1 1000000")
    parts.append("\n".join(lines))
    parts.append("\n")
    return "".join(parts)


def make_max_output_case():
    cases = []
    for k in range(100):
        edges = [(i, i + 1, 1000000, 1000000) for i in range(1, 1000)]
        edges.append((1, 1000, 1000000 - (k % 10), 1000000))
        edges.append((2, 999, 1000000, 1000000))
        cases.append((1000, edges))
    return format_multi(cases)


def build_suite():
    run_cross_checks()
    max_in_text = make_large_max_input(20260808, "max_input")
    max_out_text = make_max_output_case()
    max_out_expected = oracle(max_out_text)
    suite = Suite(
        "MYQ7",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=len(max_in_text.encode("utf-8")),
        max_output_bytes=len(max_out_expected.encode("utf-8")),
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_m0", format_multi([(1, [])]))
    suite.add("02_tiny", "n1_self_rebuild", format_multi([(1, [(1, 1, 10, 3)])]))
    suite.add("02_tiny", "n1_self_destroy", format_multi([(1, [(1, 1, 3, 10)])]))
    suite.add("02_tiny", "n1_self_equal", format_multi([(1, [(1, 1, 5, 5)])]))
    suite.add("02_tiny", "n2_m1_rebuild", format_multi([(2, [(1, 2, 10, 4)])]))
    suite.add("02_tiny", "n2_m1_forced_pos", format_multi([(2, [(1, 2, 4, 10)])]))
    suite.add("02_tiny", "n2_m1_equal", format_multi([(2, [(1, 2, 7, 7)])]))
    suite.add("02_tiny", "n2_parallel", format_multi([(2, [(1, 2, 2, 9), (2, 1, 5, 8), (1, 2, 1, 3)])]))

    suite.add("03_boundary", "min_costs", format_multi([(5, [(1, 2, 1, 1), (2, 3, 1, 1), (3, 4, 1, 1), (4, 5, 1, 1)])]))
    suite.add("03_boundary", "max_costs", format_multi([(4, [(1, 2, 1000000, 1000000), (2, 3, 1000000, 1000000), (3, 4, 1000000, 1000000), (4, 1, 1000000, 1000000)])]))
    suite.add("03_boundary", "d1_r1e6_path", format_multi([(1000, [(i, i + 1, 1, 1000000) for i in range(1, 1000)])]))
    suite.add("03_boundary", "d1e6_r1_path", format_multi([(1000, [(i, i + 1, 1000000, 1) for i in range(1, 1000)])]))
    rng_b = random.Random(20260303)
    suite.add("03_boundary", "cutoff_n100_eq", format_multi([(100, make_connected_random(rng_b, 100, 1600))]))
    suite.add("03_boundary", "cutoff_n100_plus1", format_multi([(100, make_connected_random(rng_b, 100, 1601))]))
    suite.add("03_boundary", "cutoff_n1000_eq", format_multi([(1000, make_connected_random(rng_b, 1000, 16000))]))
    suite.add("03_boundary", "cutoff_n1000_plus1", format_multi([(1000, make_connected_random(rng_b, 1000, 16001))]))

    k40 = []
    for i in range(1, 41):
        for j in range(i + 1, 41):
            k40.append((i, j, (i * 17 + j * 31) % 100 + 1, (i * 23 + j * 13) % 100 + 1))
    suite.add("04_structured", "complete_k40", format_multi([(40, k40)]))
    suite.add("04_structured", "alt_path_1000", format_multi([(1000, [(i, i + 1, 100 if i % 2 else 500, 500 if i % 2 else 100) for i in range(1, 1000)])]))
    star_edges = [(1, i, 200, 200 + i) for i in range(2, 1001)]
    star_edges.extend([(i, i + 1, 50, 50 + (i % 5)) for i in range(2, 1000)])
    suite.add("04_structured", "star_plus_ring", format_multi([(1000, star_edges)]))
    k50_eq = [(i, j, 500, 500) for i in range(1, 51) for j in range(i + 1, 51)]
    suite.add("04_structured", "all_equal_k50", format_multi([(50, k50_eq)]))
    par_2 = [(1, 2, 1 + (i % 1000), 1 + ((i * 7) % 1000)) for i in range(5000)]
    suite.add("04_structured", "parallel_n2_m5000", format_multi([(2, par_2)]))
    bip = [(i, 20 + j, 50 + (i + j) % 40, 20 + (i * j) % 90) for i in range(1, 21) for j in range(1, 21)]
    suite.add("04_structured", "bipartite_k20_20", format_multi([(40, bip)]))
    suite.add("04_structured", "sorted_weights", format_multi([(300, [(i, i + 1, 10, 10 + i) for i in range(1, 300)] + [(i, i + 2, 5, 5 + i) for i in range(1, 299)])]))
    suite.add("04_structured", "reverse_weights", format_multi([(300, [(i, i + 1, 10, 1000 - i) for i in range(1, 300)] + [(i, i + 2, 5, 1000 - i) for i in range(1, 299)])]))

    neg_cyc = []
    for i in range(1, 100):
        neg_cyc.append((i, i + 1, 1000, 100))
    neg_cyc.append((1, 100, 500, 50))
    for i in range(101, 200):
        neg_cyc.append((i, i + 1, 900, 80))
    neg_cyc.append((101, 200, 800, 60))
    neg_cyc.append((50, 150, 10, 500000))
    neg_cyc.append((1, 200, 10, 499999))
    neg_cyc.append((10, 190, 10, 500001))
    suite.add("05_adversarial", "negative_cycles_bridges", format_multi([(200, neg_cyc)]))

    rng_a = random.Random(20260505)
    dense_last = []
    for i in range(1, 200):
        dense_last.append((i, i + 1, 10, 900000))
    for _ in range(19800):
        a = rng_a.randint(1, 200)
        b = rng_a.randint(1, 200)
        if a != b:
            dense_last.append((a, b, 10, rng_a.randint(500000, 1000000)))
    for i in range(1, 200):
        dense_last.append((i, i + 1, 10, 11 + (i % 5)))
    suite.add("05_adversarial", "dense_min_last", format_multi([(200, dense_last)]))

    radix_edges = [(i, i + 1, 1, 1 + ((i * 1024 + 1023) % 999999)) for i in range(1, 1000)]
    for bval in [1, 2, 1023, 1024, 1025, 2047, 2048, 524287, 524288, 999998, 999999]:
        radix_edges.append((1 + (bval % 999), 1 + ((bval * 3 + 7) % 1000), 1, 1 + bval))
    suite.add("05_adversarial", "radix_boundaries", format_multi([(1000, radix_edges)]))

    deep_edges = [(i, i + 1, 10, 10 + (1000 - i)) for i in range(1, 1000)]
    for i in range(1, 999):
        deep_edges.append((i, i + 2, 10, 10000 + i))
    suite.add("05_adversarial", "deep_dsu_chain", format_multi([(1000, deep_edges)]))

    self_heavy = [(i, i + 1, 50, 100) for i in range(1, 500)]
    for i in range(5000):
        u = 1 + (i % 500)
        if i % 2 == 0:
            self_heavy.append((u, u, 999999, 1))
        else:
            self_heavy.append((u, u, 1, 999999))
    suite.add("05_adversarial", "heavy_self_loops", format_multi([(500, self_heavy)]))

    bridge_trap = []
    for i in range(1, 30):
        bridge_trap.append((i, i + 1, 100, 10))
    for i in range(31, 60):
        bridge_trap.append((i, i + 1, 100, 10))
    for i in range(61, 90):
        bridge_trap.append((i, i + 1, 100, 10))
    bridge_trap.extend([(15, 45, 200, 500), (45, 75, 200, 500), (15, 75, 200, 550), (1, 31, 100, 250), (31, 61, 100, 250)])
    suite.add("05_adversarial", "three_cliques_bridges", format_multi([(90, bridge_trap)]))

    def make_random_block(rng, _per_seed):
        tc = rng.randint(4, 8)
        cases = []
        for idx in range(tc):
            if idx == 0:
                n = rng.randint(1, 25)
                m = 0 if n == 1 else rng.randint(n - 1, n * 3)
            elif idx == 1:
                n = rng.randint(10, 60)
                m = rng.randint(n * 16 + 1, n * 24)
            else:
                n = rng.randint(2, 120)
                m = rng.randint(n - 1, min(1800, n * 10))
            d_hi = rng.choice([10, 1000, 1000000])
            r_hi = rng.choice([10, 1000, 1000000])
            cases.append((n, make_connected_random(rng, n, m, 1, d_hi, 1, r_hi, allow_self=True)))
        return format_multi(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    for mask in range(1, 16):
        edges = []
        bit_list = [(1, 2), (2, 3), (1, 3), (1, 1)]
        for i, (u, v) in enumerate(bit_list):
            if (mask >> i) & 1:
                d_val = 2 if i % 2 == 0 else 6
                r_val = 5 if i % 2 == 0 else 3
                edges.append((u, v, d_val, r_val))
        parent = list(range(3))
        for u, v, _, _ in edges:
            ra = find_root(parent, u - 1)
            rb = find_root(parent, v - 1)
            if ra != rb:
                parent[ra] = rb
        if find_root(parent, 0) == find_root(parent, 1) == find_root(parent, 2):
            suite.add("07_exhaustive", f"n3_mask_{mask:02d}", format_multi([(3, edges)]))

    suite.add("08_max_input", "n1000_m1000000", max_in_text)
    suite.add("09_max_output", "t100_max_sum", max_out_text, expected=max_out_expected)

    fmt_text = "\n  2  \n\n  4   4  \n2\t1\t7\t8   \n\n3 2 4 6\n4 2 2 4\n1 4 3 5\n\n  1   2  \n1 1  10   3\n1 1 2 9\n\n"
    suite.add("10_format", "blank_lines_spaces", fmt_text, raw=True)

    state_cases = [
        (1000, [(i, i + 1, 10000, 10) for i in range(1, 1000)]),
        (1, []),
        (100, make_connected_random(random.Random(20261111), 100, 1700)),
        (1, [(1, 1, 5, 9), (1, 1, 9, 5)]),
        (2, [(1, 2, 1, 1000000)]),
        (100, [(i, i + 1, 1000000, 1) for i in range(1, 100)]),
        (100, [(i, i + 1, 1, 1000000) for i in range(1, 100)]),
        (50, make_connected_random(random.Random(20261112), 50, 900)),
        (1000, [(i, i + 1, 5, 5) for i in range(1, 1000)]),
        (10, [(1, i, 100, 100) for i in range(2, 11)]),
    ]
    suite.add("11_state", "mixed_sparse_dense_20", format_multi(state_cases + list(reversed(state_cases))))

    num_edges = [(i, i + 1, 1000000, 1000000) for i in range(1, 1000)]
    for i in range(49001):
        u = 1 + (i % 1000)
        v = 1 + ((i * 19 + 1) % 1000)
        num_edges.append((u, v, 1000000, 1000000))
    suite.add("12_numeric", "gt_int32_total", format_multi([(1000, num_edges)]))
    suite.add("12_numeric", "max_diff_999999", format_multi([(1000, [(i, i + 1, 1, 1000000) for i in range(1, 1000)] + [(i, i + 2, 1000000, 1) for i in range(1, 999)])]))

    long_cases = []
    rng_l = random.Random(20261313)
    for k in range(100):
        n = 1000
        m = 1200 if k % 2 == 0 else 1500
        long_cases.append((n, make_connected_random(rng_l, n, m)))
    suite.add("13_long_run", "t100_n1000", format_multi(long_cases))

    suite.add("14_extreme", "n1000_m1000000_ext", make_large_max_input(20261414, "extreme"))

    env_text = "001\r\n0004\t0005\r\n0002 0001 000007 000008\r\n0003\t0002\t000004\t000006\r\n0004 0002 000002 000004\r\n0001 0004 000003 000005\r\n0001 0003 000009 000001"
    suite.add("15_envelope", "crlf_tabs_zeros_eof", env_text, raw=True)

    suite.add("16_recursion", "chain_1000", format_multi([(1000, [(i, i + 1, 10, 10 + i) for i in range(1, 1000)])]))

    rng_m = random.Random(20261717)
    suite.add("17_memory", "max_n_dense_17000", format_multi([(1000, make_connected_random(rng_m, 1000, 17000))]))

    suite.skip("18_precision", "All track destruction and rebuilding costs are exact integers with no floating-point or division math.")

    col_edges = [(i, i + 1, 1, 1 + 1024 * ((i * 7) % 900) + 42) for i in range(1, 1000)]
    for k in range(15001):
        u = 1 + (k % 1000)
        v = 1 + ((k * 31 + 5) % 1000)
        col_edges.append((u, v, 1, 1 + 1024 * (k % 900) + 42))
    suite.add("19_collision", "radix_same_low_bucket", format_multi([(1000, col_edges)]))

    trap_raw_r = [
        (4, [
            (1, 2, 100, 10),
            (2, 3, 1, 5),
            (3, 4, 1, 5),
            (1, 3, 2, 10),
            (2, 4, 2, 10),
            (1, 4, 50, 40),
        ]),
        (3, [
            (1, 2, 100, 10),
            (2, 3, 100, 10),
            (1, 3, 100, 10),
        ]),
    ]
    suite.add("20_heuristic_trap", "raw_rebuild_and_neg_cycle", format_multi(trap_raw_r))

    suite.write()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        make_trace()
    else:
        build_suite()
