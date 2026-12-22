#!/usr/bin/env python3
from __future__ import annotations

import heapq
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_NODES = 100000
MAX_EDGES = 250000
MAX_WEIGHT = 10000
MAX_QUERIES = 10000
MAX_INPUT_BYTES = 4514509
MAX_OUTPUT_BYTES = 40000

SAMPLE_TEXT = """9
2 5 9
15
1 2 8
1 3 5
2 4 6
2 5 8
2 6 5
3 4 6
3 9 4
4 6 4
4 9 3
5 6 3
5 7 4
6 7 2
6 9 5
7 8 7
8 9 6
2
1
2
"""

INF_DIST = 10**18
NODE_SHIFT = 18
NODE_MASK = (1 << NODE_SHIFT) - 1


def dijkstra(source: int, node_count: int, adj: list[list[tuple[int, int]]]) -> list[int]:
    dist = [INF_DIST] * (node_count + 1)
    dist[source] = 0
    heap = [source]
    heappop = heapq.heappop
    heappush = heapq.heappush
    while heap:
        entry = heappop(heap)
        cur_dist = entry >> NODE_SHIFT
        cur_node = entry & NODE_MASK
        if cur_dist != dist[cur_node]:
            continue
        for nxt_node, weight in adj[cur_node]:
            cand_dist = cur_dist + weight
            if cand_dist < dist[nxt_node]:
                dist[nxt_node] = cand_dist
                heappush(heap, (cand_dist << NODE_SHIFT) | nxt_node)
    return dist


def dominance_fast(node_count: int, dist_a: list[int], dist_b: list[int], dist_c: list[int]) -> list[bool]:
    unique_b = sorted(set(dist_b[1:]))
    rank_map = {val: idx + 1 for idx, val in enumerate(unique_b)}
    rank_count = len(unique_b)
    rank_b = [0] * (node_count + 1)
    for node in range(1, node_count + 1):
        rank_b[node] = rank_map[dist_b[node]]
    order_a = sorted(range(1, node_count + 1), key=lambda node: dist_a[node])
    fenwick = [INF_DIST] * (rank_count + 1)
    is_bad = [False] * (node_count + 1)
    group_pos = 0
    while group_pos < node_count:
        cur_a = dist_a[order_a[group_pos]]
        group_end = group_pos + 1
        while group_end < node_count and dist_a[order_a[group_end]] == cur_a:
            group_end += 1
        for pos in range(group_pos, group_end):
            node = order_a[pos]
            tree_idx = rank_b[node] - 1
            best_c = INF_DIST
            while tree_idx > 0:
                val = fenwick[tree_idx]
                if val < best_c:
                    best_c = val
                tree_idx -= tree_idx & -tree_idx
            if best_c < dist_c[node]:
                is_bad[node] = True
        for pos in range(group_pos, group_end):
            node = order_a[pos]
            val = dist_c[node]
            tree_idx = rank_b[node]
            while tree_idx <= rank_count:
                if val < fenwick[tree_idx]:
                    fenwick[tree_idx] = val
                tree_idx += tree_idx & -tree_idx
        group_pos = group_end
    return is_bad


def dominance_brute(node_count: int, dist_a: list[int], dist_b: list[int], dist_c: list[int]) -> list[bool]:
    is_bad = [False] * (node_count + 1)
    for target in range(1, node_count + 1):
        ta = dist_a[target]
        tb = dist_b[target]
        tc = dist_c[target]
        for other in range(1, node_count + 1):
            if dist_a[other] < ta and dist_b[other] < tb and dist_c[other] < tc:
                is_bad[target] = True
                break
    return is_bad


def oracle(text: str) -> str:
    tokens = list(map(int, text.split()))
    cursor = 0
    node_count = tokens[cursor]
    apt_a = tokens[cursor + 1]
    apt_b = tokens[cursor + 2]
    apt_c = tokens[cursor + 3]
    edge_count = tokens[cursor + 4]
    cursor += 5
    assert 3 <= node_count <= MAX_NODES
    assert len({apt_a, apt_b, apt_c}) == 3
    adj: list[list[tuple[int, int]]] = [[] for _ in range(node_count + 1)]
    for _ in range(edge_count):
        x = tokens[cursor]
        y = tokens[cursor + 1]
        weight = tokens[cursor + 2]
        cursor += 3
        adj[x].append((y, weight))
        adj[y].append((x, weight))
    query_count = tokens[cursor]
    cursor += 1
    queries = tokens[cursor : cursor + query_count]
    assert len(queries) == query_count
    dist_a = dijkstra(apt_a, node_count, adj)
    dist_b = dijkstra(apt_b, node_count, adj)
    dist_c = dijkstra(apt_c, node_count, adj)
    is_bad = dominance_fast(node_count, dist_a, dist_b, dist_c)
    if node_count <= 250:
        brute_bad = dominance_brute(node_count, dist_a, dist_b, dist_c)
        assert is_bad == brute_bad
    apt_set = {apt_a, apt_b, apt_c}
    lines = []
    for query_node in queries:
        if query_node in apt_set:
            assert not is_bad[query_node]
        lines.append("NO" if is_bad[query_node] else "YES")
    return "\n".join(lines) + "\n"


def format_case(
    node_count: int,
    apt_a: int,
    apt_b: int,
    apt_c: int,
    edges: list[tuple[int, int, int]],
    queries: list[int],
) -> str:
    parts = [f"{node_count}", f"{apt_a} {apt_b} {apt_c}", f"{len(edges)}"]
    parts.extend(f"{x} {y} {weight}" for x, y, weight in edges)
    parts.append(f"{len(queries)}")
    parts.extend(str(query_node) for query_node in queries)
    return "\n".join(parts) + "\n"


def make_random_bounded_graph(
    rng: random.Random,
    node_count: int,
    target_edges: int,
    weight_min: int = 1,
    weight_max: int = MAX_WEIGHT,
    max_degree: int = 5,
) -> list[tuple[int, int, int]]:
    degree = [0] * (node_count + 1)
    used: set[tuple[int, int]] = set()
    edges: list[tuple[int, int, int]] = []
    available = [1]
    for node in range(2, node_count + 1):
        while True:
            pick = available[rng.randrange(len(available))]
            if degree[pick] < max_degree:
                break
        edge_key = (pick, node) if pick < node else (node, pick)
        used.add(edge_key)
        degree[pick] += 1
        degree[node] += 1
        edges.append((pick, node, rng.randint(weight_min, weight_max)))
        if degree[pick] == max_degree:
            available.remove(pick)
        available.append(node)
    candidates = [node for node in range(1, node_count + 1) if degree[node] < max_degree]
    attempts = 0
    max_attempts = max(200, target_edges * 8)
    while len(edges) < target_edges and len(candidates) >= 2 and attempts < max_attempts:
        attempts += 1
        first = candidates[rng.randrange(len(candidates))]
        second = candidates[rng.randrange(len(candidates))]
        if first == second:
            continue
        edge_key = (first, second) if first < second else (second, first)
        if edge_key in used:
            continue
        used.add(edge_key)
        degree[first] += 1
        degree[second] += 1
        edges.append((first, second, rng.randint(weight_min, weight_max)))
        if degree[first] == max_degree:
            candidates.remove(first)
        if degree[second] == max_degree:
            candidates.remove(second)
    return edges


def make_five_regular_edges(
    node_count: int,
    weight_fn,
) -> list[tuple[int, int, int]]:
    half = node_count // 2
    edges: list[tuple[int, int, int]] = []
    for idx in range(node_count):
        node_u = idx + 1
        node_v1 = ((idx + 1) % node_count) + 1
        node_v2 = ((idx + 2) % node_count) + 1
        edges.append((node_u, node_v1, weight_fn(node_u, node_v1)))
        edges.append((node_u, node_v2, weight_fn(node_u, node_v2)))
    for idx in range(half):
        node_u = idx + 1
        node_v = idx + half + 1
        edges.append((node_u, node_v, weight_fn(node_u, node_v)))
    return edges


def make_path_edges(node_count: int, weight_fn) -> list[tuple[int, int, int]]:
    return [(node, node + 1, weight_fn(node)) for node in range(1, node_count)]


def make_grid_edges(rows: int, cols: int, weight_fn) -> list[tuple[int, int, int]]:
    edges = []
    for row in range(rows):
        for col in range(cols):
            node = row * cols + col + 1
            if col + 1 < cols:
                right = node + 1
                edges.append((node, right, weight_fn(node, right)))
            if row + 1 < rows:
                down = node + cols
                edges.append((node, down, weight_fn(node, down)))
    return edges


def make_ladder_edges(rungs: int, weight_fn) -> list[tuple[int, int, int]]:
    edges = []
    for idx in range(rungs):
        top = idx + 1
        bot = rungs + idx + 1
        edges.append((top, bot, weight_fn(top, bot)))
        if idx + 1 < rungs:
            edges.append((top, top + 1, weight_fn(top, top + 1)))
            edges.append((bot, bot + 1, weight_fn(bot, bot + 1)))
    return edges


def make_all_connected_4() -> list[tuple[str, str]]:
    all_pairs = list(itertools.combinations(range(1, 5), 2))
    seen: set[tuple[tuple[int, int], ...]] = set()
    items = []
    for mask in range(1, 1 << len(all_pairs)):
        chosen = [all_pairs[bit] for bit in range(len(all_pairs)) if (mask >> bit) & 1]
        adj = {node: [] for node in range(1, 5)}
        for x, y in chosen:
            adj[x].append(y)
            adj[y].append(x)
        visited = {1}
        stack = [1]
        while stack:
            cur = stack.pop()
            for nxt in adj[cur]:
                if nxt not in visited:
                    visited.add(nxt)
                    stack.append(nxt)
        if len(visited) != 4:
            continue
        key = tuple(chosen)
        if key in seen:
            continue
        seen.add(key)
        edges = [(x, y, idx + 1) for idx, (x, y) in enumerate(chosen)]
        text = format_case(4, 1, 2, 3, edges, [1, 2, 3, 4])
        items.append((f"conn4_m{mask:02d}", text))
        if len(items) >= 12:
            break
    return items


def main() -> None:
    suite = Suite(
        "FASTFOOD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_TEXT)

    suite.add("02_tiny", "triangle_3", format_case(3, 1, 2, 3, [(1, 2, 1), (2, 3, 1), (1, 3, 1)], [1, 2, 3]))
    suite.add("02_tiny", "path_3", format_case(3, 1, 2, 3, [(1, 2, 5), (2, 3, 7)], [1, 2, 3]))
    suite.add("02_tiny", "path_4_mid", format_case(4, 1, 2, 4, [(1, 2, 1), (2, 3, 1), (3, 4, 1)], [1, 2, 3, 4]))
    suite.add("02_tiny", "star_4", format_case(4, 2, 3, 4, [(1, 2, 2), (1, 3, 3), (1, 4, 4)], [1, 2, 3, 4]))
    suite.add("02_tiny", "star_6_maxdeg5", format_case(6, 2, 3, 4, [(1, 2, 1), (1, 3, 2), (1, 4, 3), (1, 5, 4), (1, 6, 5)], [1, 2, 3, 4, 5, 6]))

    suite.add("03_boundary", "min_weight_one", format_case(5, 1, 3, 5, make_path_edges(5, lambda idx: 1), [1, 2, 3, 4, 5]))
    suite.add("03_boundary", "max_weight_10000", format_case(5, 1, 3, 5, make_path_edges(5, lambda idx: MAX_WEIGHT), [1, 2, 3, 4, 5]))
    suite.add("03_boundary", "single_query_yes", format_case(5, 1, 3, 5, make_path_edges(5, lambda idx: 10), [1]))
    suite.add("03_boundary", "single_query_no", format_case(5, 2, 3, 4, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1)], [5]))
    suite.add("03_boundary", "query_endpoints", format_case(10, 4, 5, 6, make_path_edges(10, lambda idx: idx), [1, 10]))
    suite.add("03_boundary", "max_queries_small_graph", format_case(10, 1, 5, 10, make_path_edges(10, lambda idx: 3), [(idx % 10) + 1 for idx in range(MAX_QUERIES)]))

    suite.add("04_structured", "equal_triples_tied", format_case(6, 1, 2, 3, [(1, 4, 5), (2, 4, 5), (3, 4, 5), (1, 5, 5), (2, 5, 5), (3, 5, 5), (1, 6, 5), (2, 6, 5), (3, 6, 5)], [1, 2, 3, 4, 5, 6]))
    suite.add("04_structured", "tied_dist_a_group", format_case(7, 1, 2, 3, [(1, 4, 10), (1, 5, 10), (1, 6, 10), (1, 7, 10), (2, 4, 5), (2, 5, 2), (2, 6, 8), (2, 7, 4), (3, 4, 5), (3, 5, 8), (3, 6, 2), (3, 7, 3)], [1, 2, 3, 4, 5, 6, 7]))
    suite.add("04_structured", "grid_8x8_unit", format_case(64, 1, 8, 57, make_grid_edges(8, 8, lambda u, v: 1), list(range(1, 65))))
    suite.add("04_structured", "ladder_40_alt", format_case(80, 1, 40, 80, make_ladder_edges(40, lambda u, v: 1 + ((u + v) % 7)), list(range(1, 81))))
    suite.add("04_structured", "cycle_50_equal", format_case(50, 1, 17, 34, [(idx + 1, ((idx + 1) % 50) + 1, 100) for idx in range(50)], list(range(1, 51))))
    suite.add("04_structured", "repeated_apt_queries", format_case(12, 3, 7, 11, make_ladder_edges(6, lambda u, v: 4), [3, 7, 11] * 20))

    adv_edges = [
        (1, 4, 10), (2, 4, 10), (3, 4, 10),
        (1, 5, 10), (2, 5, 10), (3, 5, 9),
        (1, 6, 9), (2, 6, 9), (3, 6, 9),
        (4, 7, 1), (5, 7, 1),
    ]
    suite.add("05_adversarial", "strict_vs_weak_tie", format_case(7, 1, 2, 3, adv_edges, [1, 2, 3, 4, 5, 6, 7]))
    diamond_edges = [(1, 2, 5), (1, 3, 5), (2, 4, 5), (3, 4, 5), (4, 5, 5), (5, 6, 5), (5, 7, 5), (6, 8, 5), (7, 8, 5), (8, 9, 10), (9, 10, 10)]
    suite.add("05_adversarial", "multi_shortest_diamond", format_case(10, 1, 4, 10, diamond_edges, list(range(1, 11))))
    chain_adv = []
    for idx in range(1, 250):
        chain_adv.append((idx, idx + 1, 1))
        if idx + 2 <= 250 and idx % 2 == 1:
            chain_adv.append((idx, idx + 2, 10000 - idx))
    suite.add("05_adversarial", "relax_shortcut_trap", format_case(250, 1, 125, 250, chain_adv, list(range(1, 251))))
    suite.add("05_adversarial", "only_c_strictly_better", format_case(6, 1, 2, 3, [(1, 4, 5), (2, 4, 5), (3, 4, 6), (1, 5, 4), (2, 5, 4), (3, 5, 5), (1, 6, 5), (2, 6, 5), (3, 6, 4)], [1, 2, 3, 4, 5, 6]))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        node_count = rng.randint(4, 120)
        max_possible_edges = (node_count * 5) // 2
        min_edges = node_count - 1
        target_edges = rng.randint(min_edges, min(max_possible_edges, node_count * 2 + 10))
        edges = make_random_bounded_graph(rng, node_count, target_edges, 1, MAX_WEIGHT, 5)
        apts = rng.sample(range(1, node_count + 1), 3)
        query_count = min(MAX_QUERIES, max(10, rng.randint(per_seed // 2, per_seed)))
        queries = [rng.randint(1, node_count) for _ in range(query_count)]
        return format_case(node_count, apts[0], apts[1], apts[2], edges, queries)

    suite.random_cases(make_random_block, seeds=32, per_seed=60)
    suite.exhaustive_cases(make_all_connected_4)

    max_edges_full = make_five_regular_edges(MAX_NODES, lambda u, v: MAX_WEIGHT)
    max_queries_full = [MAX_NODES] * MAX_QUERIES
    max_input_case = format_case(MAX_NODES, 1, 33333, 66666, max_edges_full, max_queries_full)
    suite.add("08_max_input", "five_reg_100k_maxbytes", max_input_case)

    pareto_queries = list(range(1, MAX_QUERIES + 1))
    pareto_case = format_case(MAX_QUERIES, 1, MAX_QUERIES, MAX_QUERIES // 2, make_path_edges(MAX_QUERIES, lambda idx: 1), pareto_queries)
    suite.add("09_max_output", "all_yes_10k_distinct", pareto_case)

    fmt_text = "\n\n  9   \n  2\t5\t9  \n15\n\n" + "\n".join(SAMPLE_TEXT.splitlines()[3:]) + "\n\n"
    suite.add("10_format", "extra_blanks_tabs", fmt_text)

    suite.add("11_state", "only_apts_good", format_case(6, 2, 3, 4, [(2, 3, 1), (3, 4, 1), (2, 4, 1), (1, 2, 10), (1, 3, 10), (1, 4, 10), (5, 2, 20), (5, 3, 20), (5, 4, 20), (6, 2, 30), (6, 3, 30), (6, 4, 30)], [1, 2, 3, 4, 5, 6]))
    suite.add("11_state", "all_nodes_good", format_case(10, 1, 10, 5, make_path_edges(10, lambda idx: 2), list(range(1, 11))))

    num_path = make_path_edges(MAX_NODES, lambda idx: MAX_WEIGHT)
    suite.add("12_numeric", "max_dist_999990000", format_case(MAX_NODES, 1, 2, MAX_NODES, num_path, [1, 2, 3, 50000, 99999, MAX_NODES]))
    suite.add("12_numeric", "mixed_1_and_10000", format_case(8, 1, 4, 8, [(1, 2, 1), (2, 3, MAX_WEIGHT), (3, 4, 1), (4, 5, MAX_WEIGHT), (5, 6, 1), (6, 7, MAX_WEIGHT), (7, 8, 1)], list(range(1, 9))))

    rng_long = random.Random(20269901)
    long_edges = make_five_regular_edges(MAX_NODES, lambda u, v: rng_long.randint(1, MAX_WEIGHT))
    long_queries = [rng_long.randint(1, MAX_NODES) for _ in range(MAX_QUERIES)]
    suite.add("13_long_run", "five_reg_100k_randw", format_case(MAX_NODES, 7, 41003, 83017, long_edges, long_queries))

    extreme_edges = make_five_regular_edges(MAX_NODES, lambda u, v: MAX_WEIGHT if (u + v) % 2 == 0 else MAX_WEIGHT - 1)
    extreme_queries = [((idx * 9973) % MAX_NODES) + 1 for idx in range(MAX_QUERIES)]
    suite.add("14_extreme", "combined_max_near_equal", format_case(MAX_NODES, 1, 25001, 50001, extreme_edges, extreme_queries))

    env_lines = [
        "0009\t",
        "02\t 05\t 009  ",
        "0015",
    ]
    for line in SAMPLE_TEXT.splitlines()[3:]:
        parts = line.split()
        env_lines.append("\t".join(f"0{part}" for part in parts) + " ")
    env_text = "\r\n".join(env_lines)
    suite.add("15_envelope", "crlf_tabs_leadzeros_noeofnl", env_text, expected=oracle(SAMPLE_TEXT), raw=True)

    rec_edges = make_path_edges(MAX_NODES, lambda idx: 1 + (idx % 100))
    suite.add("16_recursion", "path_100k_deep_spt", format_case(MAX_NODES, 1, 50000, MAX_NODES, rec_edges, [1, 25000, 50000, 75000, MAX_NODES]))

    rng_mem = random.Random(20268802)
    mem_edges = make_five_regular_edges(MAX_NODES, lambda u, v: 1 + ((u * 31 + v * 17) % MAX_WEIGHT))
    mem_queries = [rng_mem.randint(1, MAX_NODES) for _ in range(MAX_QUERIES)]
    suite.add("17_memory", "five_reg_100k_heap_peak", format_case(MAX_NODES, 1, 50000, 99999, mem_edges, mem_queries))

    suite.skip(
        "18_precision",
        "All road lengths and shortest distances are exact integers with no floating-point or rounding operations.",
    )

    col_edges = []
    for idx in range(1, 51):
        col_edges.append((1, 3 + idx, 1024 - idx * 8))
        col_edges.append((2, 3 + idx, 512 + idx * 8))
        col_edges.append((3, 3 + idx, 2048))
    suite.add("19_collision", "power2_equal_sum_triples", format_case(53, 1, 2, 3, col_edges, list(range(1, 54))))

    trap_edges = [
        (1, 4, 1), (2, 4, 1), (3, 4, 100),
        (1, 5, 10), (2, 5, 10), (3, 5, 10),
        (1, 6, 1), (2, 6, 10), (3, 6, 10),
        (1, 7, 11), (2, 7, 11), (3, 7, 11),
        (1, 8, 10), (2, 8, 10), (3, 8, 9),
    ]
    suite.add("20_heuristic_trap", "sum_vs_strict_3d", format_case(8, 1, 2, 3, trap_edges, list(range(1, 9))))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
