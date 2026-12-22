#!/usr/bin/env python3
import collections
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

CANCELED = "The meeting will be canceled"

SAMPLE_INPUT = """\
4 4
0 2
0 3
1 2
1 3
6 7
0 2
0 3
0 4
0 5
1 2
1 3
1 4
3 3
0 1
1 2
2 0
0 0
"""


def parse_cases(text):
    tokens = text.split()
    cases = []
    pos = 0
    total = len(tokens)
    while pos + 1 < total:
        f = int(tokens[pos])
        r = int(tokens[pos + 1])
        pos += 2
        if f == 0 and r == 0:
            break
        assert 1 <= f <= 60, f"invalid F={f}"
        assert 1 <= r <= 1770, f"invalid R={r}"
        edges = []
        seen = set()
        for _ in range(r):
            a = int(tokens[pos])
            b = int(tokens[pos + 1])
            pos += 2
            assert 0 <= a < f and 0 <= b < f, f"invalid edge ({a}, {b}) for F={f}"
            assert a != b, f"self-loop ({a}, {b})"
            pair = (a, b) if a < b else (b, a)
            assert pair not in seen, f"duplicate edge {pair}"
            seen.add(pair)
            edges.append((a, b))
        cases.append((f, edges))
    return cases


def hopcroft_karp(left_nodes, adj):
    pair_u = {u: None for u in left_nodes}
    pair_v = {}
    dist = {}

    def bfs():
        queue = collections.deque()
        for u in left_nodes:
            if pair_u[u] is None:
                dist[u] = 0
                queue.append(u)
            else:
                dist[u] = -1
        found = False
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                nxt = pair_v.get(v)
                if nxt is None:
                    found = True
                elif dist[nxt] == -1:
                    dist[nxt] = dist[u] + 1
                    queue.append(nxt)
        return found

    def dfs(u):
        for v in adj[u]:
            nxt = pair_v.get(v)
            if nxt is None or (dist[nxt] == dist[u] + 1 and dfs(nxt)):
                pair_u[u] = v
                pair_v[v] = u
                return True
        dist[u] = -1
        return False

    matched = 0
    while bfs():
        for u in left_nodes:
            if pair_u[u] is None and dfs(u):
                matched += 1
    return matched, pair_u, pair_v


def verify_konig_cover(left_nodes, right_nodes, adj, pair_u, pair_v, matching_size):
    for u, v in pair_u.items():
        if v is not None:
            assert v in adj[u]
            assert pair_v[v] == u
    assert sum(1 for v in pair_u.values() if v is not None) == matching_size
    assert len(pair_v) == matching_size
    visited_left = set()
    visited_right = set()
    queue = collections.deque()
    for u in left_nodes:
        if pair_u[u] is None:
            visited_left.add(u)
            queue.append(u)
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if pair_u[u] != v and v not in visited_right:
                visited_right.add(v)
                nxt = pair_v.get(v)
                if nxt is not None and nxt not in visited_left:
                    visited_left.add(nxt)
                    queue.append(nxt)
    cover = (set(left_nodes) - visited_left) | visited_right
    assert len(cover) == matching_size
    for u in left_nodes:
        for v in adj[u]:
            assert u in cover or v in cover
    return cover


def brute_solve(f, edges):
    adj = [set() for _ in range(f)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    bipartite = False
    for mask in range(1 << (f - 1)):
        ok = True
        for a, b in edges:
            ca = (mask >> a) & 1
            cb = (mask >> b) & 1
            if ca == cb:
                ok = False
                break
        if ok:
            bipartite = True
            break
    if not bipartite:
        return None
    for size in range(0, f + 1):
        for chosen in itertools.combinations(range(f), size):
            cover = set(chosen)
            if all(a in cover or b in cover for a, b in edges):
                return size
    raise AssertionError("vertex cover not found")


def solve_single(f, edges, check_konig=True, check_brute=False):
    adj = [set() for _ in range(f)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    color = {}
    left_nodes = []
    right_nodes = []
    for start in range(f):
        if start in color:
            continue
        color[start] = 0
        left_nodes.append(start)
        queue = collections.deque([start])
        while queue:
            u = queue.popleft()
            next_color = 1 - color[u]
            for v in adj[u]:
                if v not in color:
                    color[v] = next_color
                    if next_color == 0:
                        left_nodes.append(v)
                    else:
                        right_nodes.append(v)
                    queue.append(v)
                elif color[v] == color[u]:
                    if check_brute:
                        assert brute_solve(f, edges) is None
                    return CANCELED
    matched, pair_u, pair_v = hopcroft_karp(left_nodes, adj)
    if check_konig:
        verify_konig_cover(left_nodes, right_nodes, adj, pair_u, pair_v, matched)
    if check_brute:
        assert brute_solve(f, edges) == matched
    return str(matched)


def oracle(text):
    cases = parse_cases(text)
    out_lines = []
    for f, edges in cases:
        out_lines.append(solve_single(f, edges, check_konig=True, check_brute=(f <= 8)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(f, edges):
    lines = [f"{f} {len(edges)}"]
    for a, b in edges:
        lines.append(f"{a} {b}")
    return "\n".join(lines)


def format_block(cases):
    parts = [format_case(f, edges) for f, edges in cases]
    parts.append("0 0")
    return "\n".join(parts) + "\n"


def complete_graph(n):
    return n, [(i, j) for i in range(n) for j in range(i + 1, n)]


def complete_bipartite(a, b, offset_b=None):
    if offset_b is None:
        offset_b = a
    edges = [(i, offset_b + j) for i in range(a) for j in range(b)]
    return a + b, edges


def path_graph(n):
    return n, [(i, i + 1) for i in range(n - 1)]


def cycle_graph(n):
    return n, [(i, (i + 1) % n) for i in range(n)]


def star_graph(n, center=0):
    return n, [(center, i) for i in range(n) if i != center]


def relabel_case(f, edges, perm, rng=None, swap_prob=0.0):
    new_edges = []
    for a, b in edges:
        na, nb = perm[a], perm[b]
        if rng is not None and rng.random() < swap_prob:
            na, nb = nb, na
        new_edges.append((na, nb))
    if rng is not None:
        rng.shuffle(new_edges)
    return f, new_edges


def random_bipartite_case(rng, f, density, shuffled=True):
    left_size = rng.randint(1, f - 1)
    left = list(range(left_size))
    right = list(range(left_size, f))
    edges = []
    for u in left:
        for v in right:
            if rng.random() < density:
                edges.append((u, v))
    if not edges:
        edges.append((left[0], right[0]))
    if shuffled:
        perm = list(range(f))
        rng.shuffle(perm)
        return relabel_case(f, edges, perm, rng=rng, swap_prob=0.5)
    return f, edges


def random_general_case(rng, f, density):
    all_pairs = [(i, j) for i in range(f) for j in range(i + 1, f)]
    rng.shuffle(all_pairs)
    count = max(1, int(len(all_pairs) * density))
    edges = [(a, b) if rng.random() < 0.5 else (b, a) for a, b in all_pairs[:count]]
    return f, edges


def random_tree_case(rng, f):
    edges = []
    for i in range(1, f):
        parent = rng.randint(0, i - 1)
        edges.append((parent, i))
    perm = list(range(f))
    rng.shuffle(perm)
    return relabel_case(f, edges, perm, rng=rng, swap_prob=0.5)


def make_greedy_halving_trap(half):
    n = 2 * half
    edges = []
    for i in range(n):
        edges.append((i, n + i))
    for i in range(half):
        for j in range(half, n):
            edges.append((i, n + j))
    return 2 * n, edges


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        mode = idx % 6
        if mode == 0:
            f = rng.randint(2, 60)
            density = rng.uniform(0.05, 0.95)
            cases.append(random_bipartite_case(rng, f, density))
        elif mode == 1:
            f = rng.randint(3, 60)
            density = rng.uniform(0.02, 0.25)
            cases.append(random_general_case(rng, f, density))
        elif mode == 2:
            f = rng.randint(2, 60)
            cases.append(random_tree_case(rng, f))
        elif mode == 3:
            f = rng.randint(4, 60)
            c = random_bipartite_case(rng, f, rng.uniform(0.2, 0.8), shuffled=False)
            n, edges = c
            left_size = max((a for a, _ in edges), default=0) + 1
            if left_size >= 2:
                u = rng.randint(0, left_size - 2)
                v = rng.randint(u + 1, left_size - 1)
                if (u, v) not in edges and (v, u) not in edges:
                    edges.append((u, v))
            perm = list(range(n))
            rng.shuffle(perm)
            cases.append(relabel_case(n, edges, perm, rng=rng, swap_prob=0.5))
        elif mode == 4:
            f = rng.randint(6, 60)
            k = rng.randint(1, f // 2)
            edges = []
            offset = 0
            while offset + 2 <= f and len(edges) < k * 3:
                sz = rng.randint(2, min(10, f - offset))
                sub_f, sub_edges = random_bipartite_case(rng, sz, rng.uniform(0.3, 0.9), shuffled=False)
                for a, b in sub_edges:
                    edges.append((offset + a, offset + b))
                offset += sub_f
            if not edges:
                edges.append((0, 1))
            perm = list(range(f))
            rng.shuffle(perm)
            cases.append(relabel_case(f, edges, perm, rng=rng, swap_prob=0.5))
        else:
            f = rng.randint(2, 60)
            a = rng.randint(1, f - 1)
            b = f - a
            n, edges = complete_bipartite(a, b)
            perm = list(range(n))
            rng.shuffle(perm)
            cases.append(relabel_case(n, edges, perm, rng=rng, swap_prob=0.5))
    return format_block(cases)


def make_exhaustive_f4():
    all_edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    cases = []
    for mask in range(1, 1 << len(all_edges)):
        edges = [all_edges[bit] for bit in range(len(all_edges)) if (mask >> bit) & 1]
        cases.append((4, edges))
    return [("all_f4_graphs", format_block(cases))]


def make_k60_batch(count):
    k60 = complete_graph(60)
    return format_block([k60 for _ in range(count)])


def make_triangle_batch(count):
    tri = (3, [(0, 1), (1, 2), (2, 0)])
    return format_block([tri for _ in range(count)])


def build_suite():
    max_input_text = make_k60_batch(100)
    max_output_text = make_triangle_batch(10000)
    max_input_target = len(max_input_text.encode("utf-8"))
    max_output_target = len(oracle(max_output_text).encode("utf-8"))

    suite = Suite(
        "ENEM",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_edge", format_block([(2, [(0, 1)])]))
    suite.add("02_tiny", "edge_plus_isolated", format_block([(3, [(0, 1)])]))
    suite.add("02_tiny", "path_3", format_block([path_graph(3)]))
    suite.add("02_tiny", "triangle", format_block([cycle_graph(3)]))
    suite.add("02_tiny", "two_disjoint_edges", format_block([(4, [(0, 1), (2, 3)])]))
    suite.add("02_tiny", "star_4_and_path_4", format_block([star_graph(4), path_graph(4)]))
    suite.add("02_tiny", "f60_single_edge", format_block([(60, [(0, 1)])]))

    k30_30_edges = complete_bipartite(30, 30)[1]
    k29_30_edges = complete_bipartite(29, 30)[1]
    suite.add("03_boundary", "max_k60", format_block([complete_graph(60)]))
    suite.add("03_boundary", "max_k30_30", format_block([(60, k30_30_edges)]))
    suite.add("03_boundary", "k30_30_minus_one", format_block([(60, k30_30_edges[:-1])]))
    suite.add("03_boundary", "k30_30_plus_one", format_block([(60, k30_30_edges + [(0, 1)])]))
    suite.add("03_boundary", "max_k29_30", format_block([(59, k29_30_edges)]))
    suite.add("03_boundary", "k29_30_plus_one", format_block([(59, k29_30_edges + [(0, 1)])]))
    suite.add("03_boundary", "cycles_and_paths", format_block([
        path_graph(60),
        cycle_graph(60),
        cycle_graph(59),
        path_graph(59),
        (60, [(i, i + 1) for i in range(58)]),
        (60, [(0, 59)]),
    ]))

    disjoint_30_edges = (60, [(2 * i, 2 * i + 1) for i in range(30)])
    disjoint_20_triangles = (60, [e for i in range(20) for e in ((3 * i, 3 * i + 1), (3 * i + 1, 3 * i + 2), (3 * i + 2, 3 * i))])
    disjoint_15_c4 = (60, [e for i in range(15) for e in ((4 * i, 4 * i + 1), (4 * i + 1, 4 * i + 2), (4 * i + 2, 4 * i + 3), (4 * i + 3, 4 * i))])
    two_stars_30 = (60, [(0, i) for i in range(1, 30)] + [(30, i) for i in range(31, 60)])
    grid_6x10 = (60, [(r * 10 + c, r * 10 + c + 1) for r in range(6) for c in range(9)] + [(r * 10 + c, (r + 1) * 10 + c) for r in range(5) for c in range(10)])
    alt_k30_30 = (60, [(2 * i, 2 * j + 1) for i in range(30) for j in range(30)])
    rev_k30_30 = (60, [(b, a) for a, b in reversed(k30_30_edges)])
    suite.add("04_structured", "stars_and_unbalanced", format_block([
        star_graph(60, 0),
        star_graph(60, 59),
        star_graph(60, 29),
        complete_bipartite(2, 58),
        complete_bipartite(10, 50),
        complete_bipartite(20, 40),
    ]))
    suite.add("04_structured", "disconnected_and_grid", format_block([
        disjoint_30_edges,
        disjoint_20_triangles,
        disjoint_15_c4,
        two_stars_30,
        grid_6x10,
        alt_k30_30,
        rev_k30_30,
    ]))

    crown_30 = (60, [(i, 30 + j) for i in range(30) for j in range(30) if i != j])
    late_odd_edge = (60, k30_30_edges + [(28, 29)])
    late_triangle_comp = (60, complete_bipartite(28, 29)[1] + [(57, 58), (58, 59), (59, 57)])
    bottleneck_matching = (60, [(i, 30 + j) for i in range(10) for j in range(30)] + [(i, 30 + j) for i in range(10, 30) for j in range(10)])
    double_star_asym = (60, [(0, i) for i in range(1, 25)] + [(25, i) for i in range(26, 60)] + [(25, 0)])
    false_branches = (60, [(i, 30 + i) for i in range(29)] + [(29, 30 + j) for j in range(29)] + [(i, 30 + j) for i in range(29) for j in range(29) if i < j])
    rng_adv = random.Random(20260999)
    perm_adv = list(range(60))
    rng_adv.shuffle(perm_adv)
    shuffled_late_odd = relabel_case(60, late_odd_edge[1], perm_adv)
    suite.add("05_adversarial", "crown_and_late_odd", format_block([
        crown_30,
        late_odd_edge,
        shuffled_late_odd,
        late_triangle_comp,
        bottleneck_matching,
        double_star_asym,
        false_branches,
    ]))

    suite.random_cases(make_random_block, seeds=36, per_seed=24)
    suite.exhaustive_cases(make_exhaustive_f4)

    suite.add("08_max_input", "k60_batch_100", max_input_text)
    suite.add("09_max_output", "triangles_10000", max_output_text)

    formatted_text = (
        "\n   \n  4   4  \n"
        "  0  2\n\n  0\t3 \n"
        "1 2\n   1 3\n\n"
        "6\t7\n\n0 2\n0 3\n0 4\n0 5\n1 2\n1 3\n1 4\n\n"
        "3 3\n0 1\n1 2\n2 0\n\n"
        "  0   0  \n\n"
    )
    suite.add("10_format", "blank_lines_tabs_spaces", formatted_text)

    state_cases = [
        complete_graph(60),
        (60, k30_30_edges),
        (2, [(0, 1)]),
        cycle_graph(3),
        (60, [(0, 59)]),
        crown_30,
        cycle_graph(5),
        complete_bipartite(15, 15),
        (60, [(i, i + 1) for i in range(59)]),
        (58, [(i, j) for i in range(29) for j in range(29, 58)] + [(0, 1)]),
        (4, [(0, 1), (2, 3)]),
    ]
    suite.add("11_state", "alternating_sizes_and_results", format_block(state_cases))

    numeric_edges = [
        (0, 59),
        (58, 59),
        (30, 31),
        (31, 32),
        (0, 31),
        (31, 59),
        (0, 32),
        (32, 59),
    ]
    suite.add("12_numeric", "bit_boundaries_and_max_id", format_block([
        (60, numeric_edges),
        (60, [(31, 32)]),
        (60, [(0, 31), (31, 32), (32, 59)]),
        (60, [(0, 31), (31, 59), (59, 0)]),
        (60, k30_30_edges),
        complete_graph(60),
    ]))

    long_run_cases = []
    for i in range(120):
        if i % 3 == 0:
            long_run_cases.append(complete_graph(60))
        elif i % 3 == 1:
            long_run_cases.append((60, k30_30_edges))
        else:
            long_run_cases.append(crown_30)
    suite.add("13_long_run", "max_graphs_120", format_block(long_run_cases))

    extreme_cases = [
        complete_graph(60),
        (60, k30_30_edges),
        (60, rev_k30_30[1]),
        (60, late_odd_edge[1]),
        crown_30,
        alt_k30_30,
        (60, shuffled_late_odd[1]),
    ]
    suite.add("14_extreme", "combined_maxima", format_block(extreme_cases))

    envelope_crlf = (
        "04\t04   \r\n"
        "00 02\r\n"
        "00 03\r\n"
        "01 02\r\n"
        "01 03\r\n"
        "06 07\r\n"
        "00 02\r\n00 03\r\n00 04\r\n00 05\r\n01 02\r\n01 03\r\n01 04\r\n"
        "\r\n03 03\r\n00 01\r\n01 02\r\n02 00\r\n"
        "00 00"
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", envelope_crlf, expected=oracle(envelope_crlf), raw=True)

    rng_rec = random.Random(20261616)
    rec_cases = [path_graph(60)]
    for _ in range(8):
        perm = list(range(60))
        rng_rec.shuffle(perm)
        rec_cases.append(relabel_case(60, path_graph(60)[1], perm, rng=rng_rec, swap_prob=0.5))
    suite.add("16_recursion", "deep_augmenting_paths_p60", format_block(rec_cases))

    mem_cases = [complete_graph(60) for _ in range(40)] + [(60, k30_30_edges) for _ in range(40)]
    suite.add("17_memory", "multi_chunk_buffer_growth", format_block(mem_cases))

    suite.skip(
        "18_precision",
        "ENEM uses only exact integer vertex IDs, graph connectivity, and matching counts with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "ENEM stores adjacency and BFS state in fixed 64-bit bitmasks and arrays indexed by 0..59 with no hash tables or hash maps.",
    )

    trap_double_star = (6, [(0, 3), (1, 3), (2, 3), (0, 4), (0, 5)])
    trap_halving_60 = make_greedy_halving_trap(15)
    trap_two_stars = (60, [(0, i) for i in range(1, 30)] + [(30, i) for i in range(31, 60)])
    suite.add("20_heuristic_trap", "greedy_and_min_side_traps", format_block([
        path_graph(4),
        path_graph(6),
        path_graph(60),
        trap_double_star,
        trap_halving_60,
        trap_two_stars,
    ]))

    return suite


def main():
    suite = build_suite()
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases ({report['unique_inputs']} unique, "
        f"{report['random_seed_count']} random seeds, "
        f"in={report['total_input_bytes']}B, out={report['total_output_bytes']}B)"
    )


if __name__ == "__main__":
    main()
