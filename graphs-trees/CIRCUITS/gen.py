#!/usr/bin/env python3
from __future__ import annotations

import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE = """3 1
1 3
9 10
1 2
2 3
1 3
7 9
5 9
5 7
6 8
4 6
4 8
8 9
4 4
1 2
1 4
1 3
2 3
12 9
1 7
2 6
4 9
9 10
8 12
1 5
1 8
8 11
4 10
-1 -1
"""


def find_root(parent, node):
    while parent[node] != node:
        parent[node] = parent[parent[node]]
        node = parent[node]
    return node


def union_nodes(parent, size, first, second):
    root_a = find_root(parent, first)
    root_b = find_root(parent, second)
    if root_a == root_b:
        return
    if size[root_a] < size[root_b]:
        root_a, root_b = root_b, root_a
    parent[root_b] = root_a
    size[root_a] += size[root_b]


def oracle_case(island_count, edges):
    adj = [[] for _ in range(island_count)]
    for edge_idx, (first, second) in enumerate(edges):
        adj[first].append((second, edge_idx))
        adj[second].append((first, edge_idx))

    depth = [-1] * island_count
    parent_node = [-1] * island_count
    parent_edge = [-1] * island_count
    is_tree_edge = [False] * len(edges)
    covered = [False] * len(edges)

    for start in range(island_count):
        if depth[start] != -1:
            continue
        depth[start] = 0
        queue = [start]
        head = 0
        while head < len(queue):
            curr = queue[head]
            head += 1
            for nxt, eidx in adj[curr]:
                if depth[nxt] == -1:
                    depth[nxt] = depth[curr] + 1
                    parent_node[nxt] = curr
                    parent_edge[nxt] = eidx
                    is_tree_edge[eidx] = True
                    queue.append(nxt)

    cover_dsu = list(range(island_count))

    def next_uncovered(node):
        while cover_dsu[node] != node:
            cover_dsu[node] = cover_dsu[cover_dsu[node]]
            node = cover_dsu[node]
        return node

    for edge_idx, (first, second) in enumerate(edges):
        if is_tree_edge[edge_idx]:
            continue
        left = next_uncovered(first)
        right = next_uncovered(second)
        while left != right:
            if depth[left] < depth[right]:
                left, right = right, left
            covered[parent_edge[left]] = True
            up = next_uncovered(parent_node[left])
            cover_dsu[left] = up
            left = up

    bridges = []
    dsu_parent = list(range(island_count))
    dsu_size = [1] * island_count
    for edge_idx, (first, second) in enumerate(edges):
        if is_tree_edge[edge_idx] and not covered[edge_idx]:
            bridges.append((first, second))
        else:
            union_nodes(dsu_parent, dsu_size, first, second)

    comp_map = {}
    comp_good = []
    for node in range(island_count):
        root = find_root(dsu_parent, node)
        if root not in comp_map:
            comp_map[root] = len(comp_good)
            comp_good.append(dsu_size[root] >= 3)

    comp_count = len(comp_good)
    fadj = [[] for _ in range(comp_count)]
    for first, second in bridges:
        cu = comp_map[find_root(dsu_parent, first)]
        cv = comp_map[find_root(dsu_parent, second)]
        if cu != cv:
            fadj[cu].append(cv)
            fadj[cv].append(cu)

    visited = [False] * comp_count
    bad_trees = 0
    isolated_vertices = 0
    isolated_edges = 0
    total_slots = 0

    for start in range(comp_count):
        if visited[start]:
            continue
        order = [start]
        parent_in_tree = {start: -1}
        visited[start] = True
        idx = 0
        while idx < len(order):
            curr = order[idx]
            idx += 1
            for nxt in fadj[curr]:
                if not visited[nxt]:
                    visited[nxt] = True
                    parent_in_tree[nxt] = curr
                    order.append(nxt)

        total_bad = sum(0 if comp_good[node] else 1 for node in order)
        if total_bad == 0:
            continue

        bad_trees += 1
        if len(order) == 1:
            isolated_vertices += 1
        elif len(order) == 2 and total_bad == 2:
            isolated_edges += 1

        sub_bad = {node: (0 if comp_good[node] else 1) for node in order}
        for node in reversed(order):
            par = parent_in_tree[node]
            if par != -1:
                sub_bad[par] += sub_bad[node]

        pruned_deg = {}
        for node in order:
            par = parent_in_tree[node]
            if par != -1 and 0 < sub_bad[node] < total_bad:
                pruned_deg[node] = pruned_deg.get(node, 0) + 1
                pruned_deg[par] = pruned_deg.get(par, 0) + 1

        if not pruned_deg:
            total_slots += 2
        else:
            leaves = sum(1 for deg in pruned_deg.values() if deg == 1)
            total_slots += leaves

    if bad_trees == 0:
        return 0
    if bad_trees == 1 and (isolated_vertices == 1 or isolated_edges == 1):
        return 2
    if bad_trees == 2 and isolated_vertices == 2:
        return 3
    return (total_slots + 1) // 2


def oracle(text):
    tokens = text.split()
    pos = 0
    answers = []
    while pos + 1 < len(tokens):
        island_count = int(tokens[pos])
        route_count = int(tokens[pos + 1])
        pos += 2
        if island_count == -1 and route_count == -1:
            break
        edges = []
        for _ in range(route_count):
            first = int(tokens[pos]) - 1
            second = int(tokens[pos + 1]) - 1
            pos += 2
            edges.append((first, second))
        answers.append(str(oracle_case(island_count, edges)))
    return "\n".join(answers) + ("\n" if answers else "")


def format_case(island_count, edges):
    lines = [f"{island_count} {len(edges)}"]
    for first, second in edges:
        if first > second:
            first, second = second, first
        lines.append(f"{first + 1} {second + 1}")
    return "\n".join(lines) + "\n"


def format_bundle(cases, sep="", line_end="\n", lead="", trail=""):
    parts = [format_case(n, e).replace("\n", line_end) for n, e in cases]
    body = (sep.replace("\n", line_end)).join(parts)
    return lead + body + trail + f"-1 -1{line_end}"


def make_cycle(offset, size):
    return [(offset + i, offset + (i + 1) % size) for i in range(size)]


def make_clique_subset(offset, size, limit):
    edges = []
    for first in range(size):
        for second in range(first + 1, size):
            edges.append((offset + first, offset + second))
            if len(edges) >= limit:
                return edges
    return edges


def make_random_graph(rng, island_count, mode):
    edges = []
    seen = set()

    def add_edge(first, second):
        if first == second:
            return False
        if first > second:
            first, second = second, first
        if (first, second) in seen:
            return False
        seen.add((first, second))
        edges.append((first, second))
        return True

    if mode == 0:
        max_edges = min(1000, island_count * (island_count - 1) // 2)
        target = rng.randint(1, max(1, min(max_edges, island_count * 2)))
        while len(edges) < target:
            add_edge(rng.randrange(island_count), rng.randrange(island_count))
    elif mode == 1:
        curr = 0
        while curr < island_count:
            size = rng.randint(1, min(7, island_count - curr))
            if size >= 3 and rng.random() < 0.45:
                for edge in make_cycle(curr, size):
                    add_edge(edge[0], edge[1])
            else:
                for idx in range(1, size):
                    add_edge(curr + rng.randrange(idx), curr + idx)
            curr += size
        if not edges:
            add_edge(0, 1)
    elif mode == 2:
        for idx in range(1, island_count):
            if rng.random() < 0.72:
                add_edge(rng.randrange(idx), idx)
        extra = rng.randint(0, island_count // 3)
        for _ in range(extra):
            add_edge(rng.randrange(island_count), rng.randrange(island_count))
        if not edges:
            add_edge(0, 1)
    elif mode == 3:
        if island_count >= 3 and rng.random() < 0.5:
            add_edge(0, 1)
            add_edge(1, 2)
            add_edge(0, 2)
        else:
            add_edge(0, 1)
        for _ in range(rng.randint(0, max(1, island_count // 4))):
            add_edge(rng.randrange(island_count), rng.randrange(island_count))
    else:
        curr = 0
        reps = []
        while curr + 3 <= island_count and rng.random() < 0.75:
            add_edge(curr, curr + 1)
            add_edge(curr + 1, curr + 2)
            add_edge(curr, curr + 2)
            reps.append(curr)
            curr += 3
        for node in range(curr, island_count):
            if reps and rng.random() < 0.55:
                add_edge(rng.choice(reps), node)
            elif node > curr and rng.random() < 0.45:
                add_edge(rng.randrange(curr, node), node)
        if not edges:
            add_edge(0, 1)

    return (island_count, edges)


def make_dense_max_case(variant):
    if variant % 4 == 0:
        edges = make_clique_subset(0, 45, 990)
        for idx in range(45, 55):
            edges.append((idx - 1 if idx > 45 else 0, idx))
        return (100, edges)
    if variant % 4 == 1:
        edges = make_clique_subset(0, 45, 990)
        for idx in range(10):
            edges.append((idx, 45 + idx))
        return (100, edges)
    if variant % 4 == 2:
        edges = []
        for idx in range(99):
            edges.append((idx, idx + 1))
        extra = make_clique_subset(0, 45, 901)
        seen = {(min(u, v), max(u, v)) for u, v in edges}
        for u, v in extra:
            if (u, v) not in seen and len(edges) < 1000:
                seen.add((u, v))
                edges.append((u, v))
        return (100, edges)
    edges = []
    seen = set()
    for base in range(0, 99, 3):
        for edge in make_cycle(base, 3):
            edges.append(edge)
            seen.add((min(edge[0], edge[1]), max(edge[0], edge[1])))
    step = 1
    while len(edges) < 1000:
        for u in range(100):
            v = u + step
            if v >= 100:
                break
            if (u, v) not in seen:
                seen.add((u, v))
                edges.append((u, v))
                if len(edges) >= 1000:
                    break
        step += 1
    return (100, edges)


def run_self_checks():
    assert oracle(SAMPLE) == "2\n0\n1\n4\n"
    assert oracle_case(4, [(0, 1), (1, 2), (0, 2)]) == 2
    assert oracle_case(5, [(0, 1), (1, 2), (0, 2), (3, 4)]) == 2
    assert oracle_case(5, [(0, 1), (1, 2), (0, 2)]) == 2 + 1
    assert oracle_case(7, [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5), (0, 6), (3, 6)]) == 1


def build_suite():
    run_self_checks()
    suite = Suite(
        "CIRCUITS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=600000,
        max_output_bytes=30000,
    )

    suite.sample(SAMPLE)

    suite.add("02_tiny", "n3_m1_01", format_bundle([(3, [(0, 1)])]))
    suite.add("02_tiny", "n3_m1_12", format_bundle([(3, [(1, 2)])]))
    suite.add("02_tiny", "n3_m2_path", format_bundle([(3, [(0, 1), (1, 2)])]))
    suite.add("02_tiny", "n3_m3_tri", format_bundle([(3, [(0, 1), (1, 2), (0, 2)])]))
    suite.add("02_tiny", "n4_m1", format_bundle([(4, [(0, 1)])]))
    suite.add("02_tiny", "n4_m2_match", format_bundle([(4, [(0, 1), (2, 3)])]))
    suite.add("02_tiny", "n4_star", format_bundle([(4, [(0, 1), (0, 2), (0, 3)])]))
    suite.add("02_tiny", "n4_c4", format_bundle([(4, make_cycle(0, 4))]))
    suite.add("02_tiny", "n4_k4", format_bundle([(4, make_clique_subset(0, 4, 6))]))

    suite.add("03_boundary", "n100_m1", format_bundle([(100, [(0, 1)])]))
    suite.add("03_boundary", "n100_m1000", format_bundle([make_dense_max_case(0)]))
    suite.add("03_boundary", "n100_tree", format_bundle([(100, [(i, i + 1) for i in range(99)])]))
    suite.add("03_boundary", "tri_plus_iso1", format_bundle([(4, make_cycle(0, 3))]))
    suite.add("03_boundary", "tri_plus_iso_edge", format_bundle([(5, make_cycle(0, 3) + [(3, 4)])]))
    suite.add("03_boundary", "tri_plus_iso2", format_bundle([(5, make_cycle(0, 3))]))
    suite.add("03_boundary", "tri_plus_iso3", format_bundle([(6, make_cycle(0, 3))]))
    suite.add("03_boundary", "n100_edges_at_ends", format_bundle([(100, [(0, 99)])]))

    suite.add("04_structured", "star100", format_bundle([(100, [(0, i) for i in range(1, 100)])]))
    suite.add("04_structured", "disjoint_tris_and_one", format_bundle([(100, [e for b in range(0, 99, 3) for e in make_cycle(b, 3)])]))
    suite.add("04_structured", "chain_of_tris", format_bundle([(99, [e for b in range(0, 99, 3) for e in make_cycle(b, 3)] + [(b + 2, b + 3) for b in range(0, 96, 3)])]))
    suite.add("04_structured", "bowtie", format_bundle([(5, [(0, 1), (1, 2), (0, 2), (2, 3), (3, 4), (2, 4)])]))
    suite.add("04_structured", "iso_edge_forest", format_bundle([(100, [(i, i + 1) for i in range(0, 100, 2)])]))
    suite.add("04_structured", "good_bad_good_line", format_bundle([(7, make_cycle(0, 3) + make_cycle(3, 3) + [(0, 6), (3, 6)])]))
    suite.add("04_structured", "caterpillar", format_bundle([(100, [(i, i + 1) for i in range(50)] + [(i, 51 + i) for i in range(49)])]))

    y_shape_edges = (
        make_cycle(0, 3)
        + make_cycle(3, 3) + [(0, 6), (3, 6)]
        + make_cycle(7, 3) + [(0, 10), (7, 10)]
        + make_cycle(11, 3) + [(0, 14), (11, 14)]
    )
    suite.add("05_adversarial", "y_shape_zero_bad_leaves", format_bundle([(15, y_shape_edges)]))
    many_gbg = []
    for base in range(0, 98, 7):
        many_gbg.extend(make_cycle(base, 3))
        many_gbg.extend(make_cycle(base + 3, 3))
        many_gbg.append((base, base + 6))
        many_gbg.append((base + 3, base + 6))
    suite.add("05_adversarial", "fourteen_gbg", format_bundle([(98, many_gbg)]))
    many_mixed_leaves = []
    for base in range(0, 100, 4):
        many_mixed_leaves.extend(make_cycle(base, 3))
        many_mixed_leaves.append((base, base + 3))
    suite.add("05_adversarial", "twentyfive_mixed_leaves", format_bundle([(100, many_mixed_leaves)]))
    two_stars = [(0, 1), (0, 2), (0, 3), (4, 5), (4, 6), (4, 7)]
    suite.add("05_adversarial", "two_stars_merge", format_bundle([(8, two_stars)]))
    dense_plus_tail = make_clique_subset(0, 45, 990) + [(0, 45), (45, 46)]
    suite.add("05_adversarial", "dense_plus_tail", format_bundle([(100, dense_plus_tail)]))
    mixed_two_bad = make_cycle(0, 3) + [(0, 3), (3, 4)]
    suite.add("05_adversarial", "mixed_two_bad_chain", format_bundle([(5, mixed_two_bad)]))
    good_chain_with_bad_mid = make_cycle(0, 3) + make_cycle(3, 3) + make_cycle(6, 3) + [(0, 9), (3, 9), (3, 10), (6, 10)]
    suite.add("05_adversarial", "good_bad_good_bad_good", format_bundle([(11, good_chain_with_bad_mid)]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            if idx < 100:
                n = rng.randint(3, 12)
            elif idx < 165:
                n = rng.randint(13, 40)
            else:
                n = rng.randint(41, 100)
            cases.append(make_random_graph(rng, n, idx % 5))
        return format_bundle(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    n3_edges = [(0, 1), (1, 2), (0, 2)]
    n3_cases = []
    for mask in range(1, 1 << 3):
        chosen = [n3_edges[i] for i in range(3) if (mask >> i) & 1]
        n3_cases.append((3, chosen))
    suite.add("07_exhaustive", "all_n3_graphs", format_bundle(n3_cases))

    n4_edges = [(u, v) for u in range(4) for v in range(u + 1, 4)]
    n4_cases = []
    for mask in range(1, 1 << 6):
        chosen = [n4_edges[i] for i in range(6) if (mask >> i) & 1]
        n4_cases.append((4, chosen))
    suite.add("07_exhaustive", "all_n4_graphs", format_bundle(n4_cases))

    all_n5_small = []
    n5_edges = [(u, v) for u in range(5) for v in range(u + 1, 5)]
    for pair in itertools.combinations(n5_edges, 2):
        all_n5_small.append((5, list(pair)))
    suite.add("07_exhaustive", "all_n5_m2", format_bundle(all_n5_small))

    max_in_cases = [make_dense_max_case(i) for i in range(100)]
    suite.add("08_max_input", "hundred_max_dense", format_bundle(max_in_cases))

    max_out_cases = [(100, [(i % 99, (i % 99) + 1)]) for i in range(10000)]
    suite.add("09_max_output", "ten_thousand_max_ans", format_bundle(max_out_cases))

    fmt_cases = [
        (3, [(0, 1)]),
        (4, make_cycle(0, 3)),
        (5, make_cycle(0, 3) + [(3, 4)]),
        (7, make_cycle(0, 3) + make_cycle(3, 3) + [(0, 6), (3, 6)]),
    ]
    suite.add("10_format", "blank_lines_between", format_bundle(fmt_cases, sep="\n", lead="\n"))
    spaced = "   3   1   \n  1   3  \n\n  4 4\n1 2\n1 4\n1 3\n2 3\n\n  -1   -1  \n"
    suite.add("10_format", "extra_spaces", spaced, raw=True, expected=oracle(spaced))

    state_cases = [
        (100, [(0, 1)]),
        (3, make_cycle(0, 3)),
        (4, make_cycle(0, 3)),
        (100, make_dense_max_case(3)[1]),
        (5, make_cycle(0, 3)),
        (6, make_cycle(0, 3)),
        (99, [(i, i + 1) for i in range(98)]),
        (3, [(0, 2)]),
        (98, many_gbg),
        (3, make_cycle(0, 3)),
    ] * 10
    suite.add("11_state", "alternating_sizes", format_bundle(state_cases))

    numeric_cases = [
        (100, [(0, 99)]),
        (100, [(0, 1)]),
        (100, [(98, 99)]),
        (100, make_dense_max_case(0)[1]),
        (3, [(0, 1), (1, 2), (0, 2)]),
        (3, [(0, 1)]),
    ]
    suite.add("12_numeric", "extreme_bounds", format_bundle(numeric_cases))

    long_run_cases = [make_dense_max_case(i) for i in range(105)]
    suite.add("13_long_run", "dense_105_cases", format_bundle(long_run_cases))
    long_run_trees = [(100, [(i, i + 1) for i in range(99)]) for _ in range(300)]
    suite.add("13_long_run", "trees_300_cases", format_bundle(long_run_trees))

    extreme_cases = []
    for i in range(25):
        extreme_cases.append(make_dense_max_case(i))
        extreme_cases.append((100, many_mixed_leaves))
        extreme_cases.append((100, [(i % 99, (i % 99) + 1)]))
    suite.add("14_extreme", "combined_maxima", format_bundle(extreme_cases))

    no_nl_body = format_bundle([(3, [(0, 1)]), (4, make_cycle(0, 3))]).rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", no_nl_body, raw=True, expected=oracle(no_nl_body))
    crlf_body = format_bundle([(3, [(0, 1)]), (9, make_cycle(0, 3) + make_cycle(3, 3) + make_cycle(6, 3) + [(0, 3), (3, 6)])], line_end="\r\n")
    suite.add("15_envelope", "crlf_lines", crlf_body, raw=True, expected=oracle(crlf_body))
    leading_zeros = "003\t001\n001\t003\n\n004 004 \n001 002\n001 004\n001 003\n002 003\n-1\t-1\n"
    suite.add("15_envelope", "leading_zeros_tabs", leading_zeros, raw=True, expected=oracle(leading_zeros))

    deep_chains = [(100, [(i, i + 1) for i in range(99)]) for _ in range(50)]
    suite.add("16_recursion", "fifty_chains_100", format_bundle(deep_chains))
    lollipop = make_cycle(0, 50) + [(49, i) for i in range(50, 100)]
    suite.add("16_recursion", "lollipop_100", format_bundle([(100, lollipop)]))

    mem_cases = [make_dense_max_case(i % 4) for i in range(60)]
    suite.add("17_memory", "max_tables_60", format_bundle(mem_cases))

    suite.skip(
        "18_precision",
        "CIRCUITS uses only integer counts of islands and routes with no floating-point arithmetic, division rounding, or real-valued comparisons.",
    )
    suite.skip(
        "19_collision",
        "CIRCUITS vertices are dense integers 1 through 100 stored in flat indexed arrays with no hash map, hash set, or string keys anywhere.",
    )

    trap_cases = [
        (7, make_cycle(0, 3) + make_cycle(3, 3) + [(0, 6), (3, 6)]),
        (15, y_shape_edges),
        (8, two_stars),
        (5, make_cycle(0, 3)),
        (5, make_cycle(0, 3) + [(3, 4)]),
        (4, make_cycle(0, 3)),
        (6, make_cycle(0, 3) + make_cycle(3, 3) + [(0, 3)]),
        (8, make_cycle(0, 3) + make_cycle(3, 3) + [(0, 6), (3, 7)]),
    ]
    suite.add("20_heuristic_trap", "naive_counters_fail", format_bundle(trap_cases))

    report = suite.write()
    print(f"wrote {report['case_count']} cases ({report['max_input_bytes']}B max in, {report['max_output_bytes']}B max out)")


if __name__ == "__main__":
    build_suite()
