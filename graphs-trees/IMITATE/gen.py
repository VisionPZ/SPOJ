#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

TOKEN_RE = re.compile(r"\d+")


def parse_cases(text):
    tokens = [int(tok) for tok in TOKEN_RE.findall(text)]
    if not tokens:
        return []
    pos = 0
    case_count = tokens[pos]
    pos += 1
    cases = []
    for _ in range(case_count):
        node_count = tokens[pos]
        edge_count = tokens[pos + 1]
        pos += 2
        edges = []
        for _ in range(edge_count):
            edges.append((tokens[pos], tokens[pos + 1]))
            pos += 2
        cases.append((node_count, edges))
    return cases


def solve_kosaraju_case(node_count, edges):
    fwd = [[] for _ in range(node_count + 1)]
    rev = [[] for _ in range(node_count + 1)]
    for u, v in edges:
        if u != v:
            fwd[u].append(v)
            rev[v].append(u)

    visited = [False] * (node_count + 1)
    finish_order = []
    for start in range(1, node_count + 1):
        if visited[start]:
            continue
        stack = [(start, 0)]
        visited[start] = True
        while stack:
            node, idx = stack[-1]
            if idx < len(fwd[node]):
                stack[-1] = (node, idx + 1)
                nxt = fwd[node][idx]
                if not visited[nxt]:
                    visited[nxt] = True
                    stack.append((nxt, 0))
            else:
                stack.pop()
                finish_order.append(node)

    comp_id = [-1] * (node_count + 1)
    comp_sizes = []
    comp_count = 0
    for start in reversed(finish_order):
        if comp_id[start] != -1:
            continue
        stack = [start]
        comp_id[start] = comp_count
        size = 0
        while stack:
            node = stack.pop()
            size += 1
            for nxt in rev[node]:
                if comp_id[nxt] == -1:
                    comp_id[nxt] = comp_count
                    stack.append(nxt)
        comp_sizes.append(size)
        comp_count += 1

    dag_adj = [set() for _ in range(comp_count)]
    for u, v in edges:
        cu = comp_id[u]
        cv = comp_id[v]
        if cu != cv:
            dag_adj[cu].add(cv)

    reach = [0] * comp_count
    min_edges = 0
    for c in range(comp_count):
        if comp_sizes[c] > 1:
            min_edges += comp_sizes[c]

    for c in range(comp_count - 1, -1, -1):
        indirect = 0
        neighbors = dag_adj[c]
        for nxt in neighbors:
            indirect |= reach[nxt] & ~(1 << nxt)
        mask = 1 << c
        for nxt in neighbors:
            mask |= reach[nxt]
            if not ((indirect >> nxt) & 1):
                min_edges += 1
        reach[c] = mask

    max_pairs = 0
    for c in range(comp_count):
        bits = reach[c]
        reach_nodes = 0
        while bits:
            lsb = bits & -bits
            idx = lsb.bit_length() - 1
            reach_nodes += comp_sizes[idx]
            bits ^= lsb
        max_pairs += comp_sizes[c] * (reach_nodes - 1)

    return min_edges, max_pairs


def solve_floyd_brute(node_count, edges):
    closure = [[False] * (node_count + 1) for _ in range(node_count + 1)]
    for u, v in edges:
        if u != v:
            closure[u][v] = True
    for k in range(1, node_count + 1):
        ck = closure[k]
        for i in range(1, node_count + 1):
            if closure[i][k]:
                ci = closure[i]
                for j in range(1, node_count + 1):
                    if ck[j]:
                        ci[j] = True
    for i in range(1, node_count + 1):
        closure[i][i] = False

    max_pairs = 0
    for i in range(1, node_count + 1):
        for j in range(1, node_count + 1):
            if closure[i][j]:
                max_pairs += 1

    comp_of = [-1] * (node_count + 1)
    comp_sizes = []
    for i in range(1, node_count + 1):
        if comp_of[i] != -1:
            continue
        cid = len(comp_sizes)
        sz = 0
        for j in range(1, node_count + 1):
            if i == j or (closure[i][j] and closure[j][i]):
                comp_of[j] = cid
                sz += 1
        comp_sizes.append(sz)

    k = len(comp_sizes)
    creach = [[False] * k for _ in range(k)]
    for u in range(1, node_count + 1):
        cu = comp_of[u]
        for v in range(1, node_count + 1):
            cv = comp_of[v]
            if cu != cv and closure[u][v]:
                creach[cu][cv] = True

    min_edges = sum(sz for sz in comp_sizes if sz > 1)
    for a in range(k):
        for b in range(k):
            if not creach[a][b]:
                continue
            has_mid = False
            for mid in range(k):
                if mid != a and mid != b and creach[a][mid] and creach[mid][b]:
                    has_mid = True
                    break
            if not has_mid:
                min_edges += 1

    return min_edges, max_pairs


def oracle(text):
    cases = parse_cases(text)
    out_lines = []
    for idx, (node_count, edges) in enumerate(cases, 1):
        min_e, max_e = solve_kosaraju_case(node_count, edges)
        out_lines.append(f"Case #{idx}: {min_e} {max_e}")
    return "\n".join(out_lines) + "\n"


def format_suite(cases):
    lines = [str(len(cases))]
    for node_count, edges in cases:
        lines.append(f"{node_count} {len(edges)}")
        for u, v in edges:
            lines.append(f"{u} {v}")
    return "\n".join(lines) + "\n"


def verify_oracle():
    sample = (
        "3\n"
        "3 3\n1 2\n2 3\n1 3\n"
        "3 3\n1 2\n2 3\n3 1\n"
        "9 9\n1 2\n2 3\n3 1\n4 5\n5 6\n6 4\n7 8\n8 9\n9 7\n"
    )
    assert oracle(sample) == "Case #1: 2 3\nCase #2: 3 6\nCase #3: 9 18\n"
    assert solve_kosaraju_case(1, []) == (0, 0)
    assert solve_kosaraju_case(1, [(1, 1)]) == (0, 0)
    assert solve_kosaraju_case(4, [(1, 2), (2, 3), (3, 4), (1, 3), (2, 4), (1, 4)]) == (3, 6)
    rng = random.Random(42)
    for n in range(1, 13):
        for _ in range(10):
            m = rng.randint(0, n * n)
            edges = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
            assert solve_kosaraju_case(n, edges) == solve_floyd_brute(n, edges)


def make_bipartite_edges(left_start, left_count, right_start, right_count, cap):
    edges = []
    for u in range(left_start, left_start + left_count):
        for v in range(right_start, right_start + right_count):
            edges.append((u, v))
            if len(edges) == cap:
                return edges
    return edges


def make_cycle_edges(start, length):
    return [(start + i, start + ((i + 1) % length)) for i in range(length)]


def make_high_byte_case(variant):
    edges = []
    for v in range(100, 1000):
        edges.append((1000, v))
    for u in range(100, 1000):
        edges.append((u, 1000))
    offset = variant % 7
    for a in range(100, 200):
        for b in range(200, 290):
            u = 100 + ((a - 100 + offset) % 900)
            v = 100 + ((b - 100 + offset * 3) % 900)
            if u != v and len(edges) < 10000:
                edges.append((u, v))
                if len(edges) == 10000:
                    return (1000, edges)
    return (1000, edges)


def make_max_byte_unique_case(variant):
    edges = []
    used = set()
    def push(u, v):
        if u != v and (u, v) not in used:
            used.add((u, v))
            edges.append((u, v))

    shift = variant % 50
    for v in range(999, 99, -1):
        push(1000, v)
    for u in range(999, 99, -1):
        push(u, 1000)
    for v in range(99, 9, -1):
        push(1000, v)
    for u in range(99, 9, -1):
        push(u, 1000)
    u = 100 + shift
    while len(edges) < 10000:
        for v in range(100, 1000):
            if u != v:
                push(u, v)
                if len(edges) == 10000:
                    break
        u = 100 + ((u - 99) % 900)
    return (1000, edges)


def make_long_run_case(variant):
    edges = []
    cycle_count = 500
    for idx in range(cycle_count):
        u = idx * 2 + 1
        v = u + 1
        edges.append((u, v))
        edges.append((v, u))
    used = set(edges)
    layer_a = variant % 10
    for i in range(cycle_count):
        src = (i + layer_a) % 250
        for step in range(1, 37):
            dst = 250 + ((i + step * 7) % 250)
            u = src * 2 + 1
            v = dst * 2 + 1
            if (u, v) not in used:
                used.add((u, v))
                edges.append((u, v))
                if len(edges) == 10000:
                    return (1000, edges)
    return (1000, edges)


def make_max_output_case(variant):
    edges = []
    if variant % 2 == 0:
        edges.extend(make_cycle_edges(1, 810))
        edges.extend(make_bipartite_edges(811, 95, 906, 95, 9025))
        edges.append((1, 811))
    else:
        edges.extend(make_cycle_edges(1, 800))
        edges.extend(make_bipartite_edges(801, 100, 901, 100, 9200))
    return (1000, edges)


def make_random_block(rng, per_seed):
    cases = []
    generated_items = 0
    while generated_items < per_seed or len(cases) < 6:
        mode = rng.randint(0, 4)
        if mode == 0:
            n = rng.randint(1, 12)
            m = rng.randint(0, min(40, n * n))
            edges = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
        elif mode == 1:
            n = rng.randint(10, 40)
            m = rng.randint(0, min(120, n * (n - 1)))
            order = list(range(1, n + 1))
            rng.shuffle(order)
            edges = []
            for _ in range(m):
                i = rng.randint(0, n - 1)
                j = rng.randint(0, n - 1)
                if i > j:
                    i, j = j, i
                edges.append((order[i], order[j]))
        elif mode == 2:
            n = rng.randint(10, 35)
            edges = []
            pos = 1
            while pos <= n:
                sz = rng.randint(1, min(6, n - pos + 1))
                if sz >= 2:
                    edges.extend(make_cycle_edges(pos, sz))
                pos += sz
            extra = rng.randint(0, 30)
            for _ in range(extra):
                edges.append((rng.randint(1, n), rng.randint(1, n)))
        elif mode == 3:
            n = rng.randint(15, 50)
            m = rng.randint(0, min(150, 10000))
            edges = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
        else:
            n = rng.randint(2, 20)
            m = rng.randint(0, 60)
            pool = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(max(1, m // 2))]
            edges = [rng.choice(pool) for _ in range(m)]
        cases.append((n, edges))
        generated_items += n + len(edges)
    return format_suite(cases)


def make_exhaustive_cases():
    cases_n2 = []
    pairs_n2 = [(1, 2), (2, 1)]
    for mask in range(1 << len(pairs_n2)):
        edges = [pairs_n2[i] for i in range(len(pairs_n2)) if (mask >> i) & 1]
        cases_n2.append((2, edges))

    cases_n3 = []
    pairs_n3 = [(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)]
    for mask in range(1 << len(pairs_n3)):
        edges = [pairs_n3[i] for i in range(len(pairs_n3)) if (mask >> i) & 1]
        cases_n3.append((3, edges))

    return [
        ("all_n2", format_suite(cases_n2)),
        ("all_n3", format_suite(cases_n3)),
    ]


def build_suite():
    verify_oracle()
    suite = Suite(
        "IMITATE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=8179304,
        max_output_bytes=2200,
    )

    sample = (
        "3\n"
        "3 3\n1 2\n2 3\n1 3\n"
        "3 3\n1 2\n2 3\n3 1\n"
        "9 9\n1 2\n2 3\n3 1\n4 5\n5 6\n6 4\n7 8\n8 9\n9 7\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "n1_m0", format_suite([(1, [])]))
    suite.add("02_tiny", "n1_selfloop", format_suite([(1, [(1, 1)])]))
    suite.add("02_tiny", "n2_m0", format_suite([(2, [])]))
    suite.add("02_tiny", "n2_edge", format_suite([(2, [(1, 2)])]))
    suite.add("02_tiny", "n2_cycle", format_suite([(2, [(1, 2), (2, 1)])]))
    suite.add("02_tiny", "n3_empty_and_self", format_suite([(3, [(1, 1), (2, 2), (3, 3)])]))

    suite.add("03_boundary", "n1000_m0", format_suite([(1000, [])]))
    suite.add("03_boundary", "n1000_m1", format_suite([(1000, [(1, 1000)])]))
    suite.add("03_boundary", "n1000_chain", format_suite([(1000, [(i, i + 1) for i in range(1, 1000)])]))
    suite.add("03_boundary", "n1000_cycle", format_suite([(1000, make_cycle_edges(1, 1000))]))
    big_cycle_plus = make_cycle_edges(1, 1000)
    for step in range(2, 11):
        for i in range(1, 1001):
            big_cycle_plus.append((i, ((i - 1 + step) % 1000) + 1))
    suite.add("03_boundary", "n1000_m10000_single_scc", format_suite([(1000, big_cycle_plus[:10000])]))
    suite.add("03_boundary", "boundary_dups_self", format_suite([
        (1000, [(1, 1)] * 2500 + [(1000, 1000)] * 2500 + [(1, 1000)] * 2500 + [(1000, 1)] * 2500)
    ]))

    suite.add("04_structured", "rev_chain_1000", format_suite([(1000, [(i + 1, i) for i in range(1, 1000)])]))
    suite.add("04_structured", "star_out_1000", format_suite([(1000, [(1, i) for i in range(2, 1001)])]))
    suite.add("04_structured", "star_in_1000", format_suite([(1000, [(i, 1) for i in range(2, 1001)])]))
    suite.add("04_structured", "bipartite_100_100", format_suite([(200, make_bipartite_edges(1, 100, 101, 100, 10000))]))
    tt_edges = [(i, j) for i in range(1, 141) for j in range(i + 1, 141)]
    suite.add("04_structured", "transitive_tournament_140", format_suite([(140, tt_edges)]))
    disjoint_cycles = []
    pos = 1
    for sz in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]:
        disjoint_cycles.extend(make_cycle_edges(pos, sz))
        pos += sz
    suite.add("04_structured", "disjoint_cycles", format_suite([(pos - 1, disjoint_cycles)]))
    diamond = []
    for k in range(1, 333):
        a = k * 3 - 2
        b = a + 1
        c = a + 2
        d = a + 3
        diamond.extend([(a, b), (a, c), (b, d), (c, d), (a, d)])
    suite.add("04_structured", "diamond_chain", format_suite([(997, diamond)]))
    alt_edges = [(i, i + 1) if i % 2 == 1 else (i + 1, i) for i in range(1, 1000)]
    suite.add("04_structured", "alternating_dir", format_suite([(1000, alt_edges)]))

    two_cycle_chain = []
    for i in range(500):
        u = i * 2 + 1
        two_cycle_chain.extend([(u, u + 1), (u + 1, u)])
        if i + 1 < 500:
            two_cycle_chain.append((u, u + 2))
            two_cycle_chain.append((u + 1, u + 3))
    suite.add("05_adversarial", "chain_500_pairs", format_suite([(1000, two_cycle_chain)]))
    dense_tt = [(i, j) for i in range(1, 142) for j in range(i + 1, 142)][:10000]
    dense_tt.reverse()
    suite.add("05_adversarial", "rev_transitive_10000", format_suite([(142, dense_tt)]))
    bipartite_cycles = []
    for i in range(200):
        u = i * 2 + 1
        bipartite_cycles.extend([(u, u + 1), (u + 1, u)])
    bipartite_cycles.extend([(2 * i + 1, 200 + 2 * j + 1) for i in range(97) for j in range(98)][:9600])
    suite.add("05_adversarial", "bipartite_on_pairs", format_suite([(400, bipartite_cycles)]))
    mixed_self_dup = []
    for i in range(1, 1001):
        mixed_self_dup.append((i, i))
    for i in range(1, 1000):
        mixed_self_dup.append((i, i + 1))
        mixed_self_dup.append((i, i + 1))
    for i in range(1, 501):
        mixed_self_dup.append((1, i * 2))
    suite.add("05_adversarial", "self_and_dups", format_suite([(1000, mixed_self_dup)]))
    scc_word_boundary = []
    for i in range(64):
        scc_word_boundary.append((i + 1, i + 2))
    for i in range(65, 130):
        scc_word_boundary.append((i, i + 1))
    scc_word_boundary.append((64, 63))
    scc_word_boundary.append((128, 127))
    scc_word_boundary.append((129, 128))
    suite.add("05_adversarial", "word64_boundary", format_suite([(130, scc_word_boundary)]))
    rng_adv = random.Random(999111)
    chord_dag = [(i, i + 1) for i in range(1, 1000)]
    seen = set(chord_dag)
    while len(chord_dag) < 10000:
        u = rng_adv.randint(1, 998)
        v = rng_adv.randint(u + 2, 1000)
        if (u, v) not in seen:
            seen.add((u, v))
            chord_dag.append((u, v))
    rng_adv.shuffle(chord_dag)
    suite.add("05_adversarial", "shuffled_chord_dag", format_suite([(1000, chord_dag)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=220)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_cases = [make_max_byte_unique_case(i) for i in range(100)]
    suite.add("08_max_input", "t100_max_bytes", format_suite(max_in_cases))

    max_out_cases = [make_max_output_case(i) for i in range(100)]
    suite.add("09_max_output", "t100_max_output", format_suite(max_out_cases))

    suite.add(
        "10_format",
        "blank_lines",
        "2\n\n3 3\n\n1 2\n2 3\n1 3\n\n\n3 3\n1 2\n2 3\n3 1\n\n",
    )
    suite.add(
        "10_format",
        "extra_spaces",
        "  2  \n   3    2   \n  1    2  \n   2    3   \n  2  1  \n  1  2  \n",
    )
    suite.add(
        "10_format",
        "repeated_sample",
        format_suite([
            (3, [(1, 2), (2, 3), (1, 3)]),
            (3, [(1, 2), (2, 3), (1, 3)]),
            (3, [(1, 2), (2, 3), (1, 3)]),
        ]),
    )
    suite.add(
        "10_format",
        "single_line_tokens",
        "2 3 2 1 2 2 3 4 3 1 2 2 3 3 4\n",
    )

    suite.add(
        "11_state",
        "huge_then_tiny",
        format_suite([
            (1000, make_cycle_edges(1, 1000)),
            (1, []),
            (2, [(1, 2)]),
            (1000, []),
            (3, [(1, 2), (2, 3)]),
            (1, [(1, 1)]),
        ]),
    )
    suite.add(
        "11_state",
        "identical_cycles_x20",
        format_suite([(5, make_cycle_edges(1, 5))] * 20),
    )
    suite.add(
        "11_state",
        "alternating_sizes",
        format_suite([
            (1000, make_bipartite_edges(1, 50, 51, 50, 2500)) if i % 2 == 0 else (2, [(1, 2)])
            for i in range(20)
        ]),
    )

    suite.add("12_numeric", "max_max_999000", format_suite([(1000, make_cycle_edges(1, 1000) + [(1, 3)])]))
    suite.add("12_numeric", "max_min_10000", format_suite([(250, make_bipartite_edges(1, 50, 51, 200, 10000))]))
    suite.add(
        "12_numeric",
        "zero_min_max_edges",
        format_suite([(1000, [(i, i) for i in range(1, 1001)] * 10)]),
    )

    suite.add("13_long_run", "t100_500_pairs_dense", format_suite([make_long_run_case(i) for i in range(100)]))
    suite.add("13_long_run", "t100_high_bytes_dag", format_suite([make_high_byte_case(i) for i in range(100)]))

    extreme_cases = []
    for i in range(100):
        if i % 3 == 0:
            extreme_cases.append(make_max_output_case(i))
        elif i % 3 == 1:
            extreme_cases.append(make_long_run_case(i))
        else:
            extreme_cases.append(make_max_byte_unique_case(i))
    suite.add("14_extreme", "t100_combined", format_suite(extreme_cases))

    suite.add("15_envelope", "crlf_lines", "2\r\n3 3\r\n1 2\r\n2 3\r\n1 3\r\n3 2\r\n1 2\r\n2 1\r\n", raw=True, expected="Case #1: 2 3\nCase #2: 2 2\n")
    suite.add("15_envelope", "no_trailing_newline", "2\n3 2\n1 2\n2 3\n2 1\n1 2", raw=True, expected="Case #1: 2 3\nCase #2: 1 1\n")
    suite.add("15_envelope", "tabs_leading_zeros", "02\n\t003\t002\n001\t002\n002\t003\n\n  0002  0002  \n01 02\n02 01\n")
    suite.add("15_envelope", "blank_only_separators", "1\n \t \n4 4\n \n1 2\n\t\n2 3\n3 4\n1 4\n   \n")

    suite.add("16_recursion", "deep_chain_x50", format_suite([(1000, [(i, i + 1) for i in range(1, 1000)])] * 50))
    suite.add("16_recursion", "deep_cycle_x50", format_suite([(1000, make_cycle_edges(1, 1000))] * 50))

    suite.add("17_memory", "t100_full_1000_sccs", format_suite([
        (1000, [(i, i + 1) for i in range(1, 1000)] + [(i, i + 2 + (k % 50)) for i in range(1, 940) for k in range(10)][:9001])
        for _ in range(100)
    ]))

    suite.skip(
        "18_precision",
        "The problem uses only exact integer counts of ordered pairs and has no floating-point arithmetic, division, or rounding.",
    )
    suite.skip(
        "19_collision",
        "Graph vertices are dense integers 1 to 1000, so direct flat-array indexing replaces hash tables and prevents key collisions.",
    )

    suite.add("20_heuristic_trap", "chord_before_path", format_suite([(4, [(1, 4), (1, 2), (2, 3), (3, 4), (1, 3), (2, 4)])]))
    suite.add("20_heuristic_trap", "reverse_order_targets", format_suite([
        (6, [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 6), (3, 6), (4, 6), (5, 6), (2, 3), (3, 4), (4, 5)])
    ]))
    suite.add("20_heuristic_trap", "diamond_with_cycle_core", format_suite([
        (6, [(1, 2), (1, 3), (2, 4), (4, 2), (3, 5), (5, 3), (4, 6), (5, 6), (2, 5), (1, 6), (1, 4), (1, 5)])
    ]))
    suite.add("20_heuristic_trap", "singleton_plus_pairs", format_suite([
        (5, [(1, 2), (2, 3), (3, 2), (3, 4), (4, 5), (5, 4), (1, 4), (1, 5), (2, 5)])
    ]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
