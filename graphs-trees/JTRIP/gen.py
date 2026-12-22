#!/usr/bin/env python3
from collections import defaultdict
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

IMPOSSIBLE = "Round trip does not exist."
MAX_STREET_ID = 1994
MAX_JUNCTION_ID = 44
MAX_INPUT_BYTES = 320000
MAX_OUTPUT_BYTES = 280000

SAMPLE_INPUT = """1 2 1
2 3 2
3 1 6
1 2 5
2 3 3
3 1 4
0 0
1 2 1
2 3 2
1 3 3
2 4 4
0 0
0 0
"""


def can_reach_bitmask(source, target, adj_masks):
    seen = 1 << source
    frontier = seen
    goal = 1 << target
    while frontier:
        if frontier & goal:
            return True
        next_frontier = 0
        pending = frontier
        while pending:
            lsb = pending & -pending
            next_frontier |= adj_masks[lsb.bit_length() - 1]
            pending ^= lsb
        frontier = next_frontier & ~seen
        seen |= frontier
    return False


def solve_block_fleury(edges):
    if not edges:
        return ""
    start = min(edges[0][0], edges[0][1])
    degrees = defaultdict(int)
    adj = defaultdict(list)
    pair_counts = defaultdict(int)
    adj_masks = defaultdict(int)
    vertices = set()

    for first, second, street in edges:
        vertices.add(first)
        vertices.add(second)
        if first == second:
            degrees[first] += 2
            adj[first].append((street, first))
        else:
            degrees[first] += 1
            degrees[second] += 1
            adj[first].append((street, second))
            adj[second].append((street, first))
            low, high = (first, second) if first < second else (second, first)
            pair_counts[(low, high)] += 1
            adj_masks[first] |= 1 << second
            adj_masks[second] |= 1 << first

    for vertex in vertices:
        if degrees[vertex] % 2 != 0:
            return IMPOSSIBLE

    seen = {start}
    stack = [start]
    while stack:
        node = stack.pop()
        for _, neighbor in adj[node]:
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    if len(seen) != len(vertices):
        return IMPOSSIBLE

    for vertex in vertices:
        adj[vertex].sort()

    used = set()
    cursors = {vertex: 0 for vertex in vertices}
    route = []
    current = start
    total_edges = len(edges)

    while len(route) < total_edges:
        picked = False
        neighbors = adj[current]
        remaining_here = degrees[current]
        scan_index = cursors[current]
        while scan_index < len(neighbors):
            street, target = neighbors[scan_index]
            if street in used:
                scan_index += 1
                continue
            if current == target or remaining_here == 1:
                valid = True
            else:
                low, high = (current, target) if current < target else (target, current)
                pair_counts[(low, high)] -= 1
                if pair_counts[(low, high)] > 0:
                    valid = True
                else:
                    adj_masks[current] ^= 1 << target
                    adj_masks[target] ^= 1 << current
                    valid = can_reach_bitmask(current, target, adj_masks)
                    adj_masks[current] |= 1 << target
                    adj_masks[target] |= 1 << current
                pair_counts[(low, high)] += 1

            if valid:
                used.add(street)
                route.append(str(street))
                if current == target:
                    degrees[current] -= 2
                else:
                    degrees[current] -= 1
                    degrees[target] -= 1
                    low, high = (current, target) if current < target else (target, current)
                    pair_counts[(low, high)] -= 1
                    if pair_counts[(low, high)] == 0:
                        adj_masks[current] ^= 1 << target
                        adj_masks[target] ^= 1 << current
                if scan_index == cursors[current]:
                    cursors[current] = scan_index + 1
                current = target
                picked = True
                break
            scan_index += 1

        if not picked:
            return IMPOSSIBLE

    return " ".join(route)


def oracle(text):
    tokens = text.split()
    pos = 0
    outputs = []
    total = len(tokens)
    while pos + 1 < total:
        first = int(tokens[pos])
        second = int(tokens[pos + 1])
        pos += 2
        if first == 0 and second == 0:
            break
        block = []
        while True:
            if pos >= total:
                break
            street = int(tokens[pos])
            pos += 1
            block.append((first, second, street))
            if pos + 1 >= total:
                break
            first = int(tokens[pos])
            second = int(tokens[pos + 1])
            pos += 2
            if first == 0 and second == 0:
                break
        outputs.append(solve_block_fleury(block) + "\n\n")
    return "".join(outputs)


def verify_oracle_constants():
    assert oracle(SAMPLE_INPUT) == "1 2 3 5 4 6\n\nRound trip does not exist.\n\n"
    assert solve_block_fleury([(7, 7, 12)]) == "12"
    assert solve_block_fleury([(1, 1, 1), (2, 2, 2)]) == IMPOSSIBLE
    assert solve_block_fleury([
        (2, 1, 1), (2, 1, 2), (2, 3, 3), (3, 4, 4), (4, 2, 5), (2, 5, 6), (5, 2, 7)
    ]) == "1 3 4 5 6 7 2"


def format_blocks(blocks, sep="\n", end="\n", zero_pad=False):
    parts = []
    for block in blocks:
        for first, second, street in block:
            if zero_pad:
                parts.append(f"{first:02d} {second:02d} {street:04d}")
            else:
                parts.append(f"{first} {second} {street}")
        parts.append("0 0")
    parts.append("0 0")
    return sep.join(parts) + end


def make_eulerian_walk(rng, edge_count, vertex_pool, shuffle_ids=True, id_start=1, id_step=1):
    vertices = [rng.choice(vertex_pool) for _ in range(edge_count)]
    ids = [id_start + index * id_step for index in range(edge_count)]
    if shuffle_ids:
        rng.shuffle(ids)
    edges = []
    for index in range(edge_count):
        first = vertices[index]
        second = vertices[(index + 1) % edge_count]
        edges.append((first, second, ids[index]))
    return edges


def make_complete_double_or_odd(vertex_count, id_start=1):
    edges = []
    street = id_start
    for left in range(1, vertex_count + 1):
        for right in range(left + 1, vertex_count + 1):
            edges.append((left, right, street))
            street += 1
    return edges


def make_bouquet(center, petals, extra_loops=0, reverse_ids=False):
    edges = []
    street = 1
    for petal_index in range(petals):
        node = center + petal_index + 1
        edges.append((center, node, street))
        street += 1
        edges.append((node, center, street))
        street += 1
    for _ in range(extra_loops):
        edges.append((center, center, street))
        street += 1
    if reverse_ids:
        total = len(edges)
        edges = [(u, v, total + 1 - z) for u, v, z in edges]
    return edges


def make_max_dense_block(seed, edge_count=MAX_STREET_ID, vertex_count=MAX_JUNCTION_ID):
    rng = random.Random(seed)
    pool = list(range(1, vertex_count + 1))
    edges = make_eulerian_walk(rng, edge_count, pool, shuffle_ids=True)
    return edges


def make_max_cycle_chain(seed, edge_count=MAX_STREET_ID, vertex_count=MAX_JUNCTION_ID):
    rng = random.Random(seed)
    edges = []
    total_pairs = edge_count // 2
    ids = list(range(1, edge_count + 1))
    rng.shuffle(ids)
    id_pos = 0
    for step in range(total_pairs):
        left = (step % vertex_count) + 1
        right = ((step + 1) % vertex_count) + 1
        edges.append((left, right, ids[id_pos]))
        edges.append((right, left, ids[id_pos + 1]))
        id_pos += 2
    if edge_count % 2 == 1:
        edges.append((1, 1, ids[id_pos]))
    return edges


def make_parallel_collision_block(edge_count=MAX_STREET_ID, include_loops=True):
    edges = []
    rng = random.Random(990011)
    ids = list(range(1, edge_count + 1))
    rng.shuffle(ids)
    split = edge_count - 100 if include_loops else edge_count
    if split % 2 == 1:
        split -= 1
    for index in range(split):
        if index % 2 == 0:
            edges.append((1, 2, ids[index]))
        else:
            edges.append((2, 1, ids[index]))
    for index in range(split, edge_count):
        edges.append((1 if index % 2 == 0 else 2, 1 if index % 2 == 0 else 2, ids[index]))
    return edges


def make_random_block_set(rng, target_count):
    blocks = []
    generated = 0
    while generated < target_count:
        kind = rng.random()
        edge_count = rng.randint(1, min(35, max(1, target_count - generated)))
        vertex_max = rng.randint(1, min(MAX_JUNCTION_ID, max(2, edge_count + 1)))
        pool = list(range(1, vertex_max + 1))
        if kind < 0.72:
            block = make_eulerian_walk(rng, edge_count, pool, shuffle_ids=True)
        elif kind < 0.86:
            block = make_eulerian_walk(rng, edge_count, pool, shuffle_ids=True)
            if edge_count >= 2:
                extra_u = rng.choice(pool)
                extra_v = rng.choice([v for v in pool if v != extra_u] or pool)
                block.append((extra_u, extra_v, edge_count + 1))
        else:
            block = []
            ids = list(range(1, edge_count + 1))
            rng.shuffle(ids)
            for idx in range(edge_count):
                block.append((rng.choice(pool), rng.choice(pool), ids[idx]))
        if rng.random() < 0.4 and block:
            u, v, z = block[0]
            block[0] = (max(u, v), min(u, v), z)
        blocks.append(block)
        generated += len(block)
    return format_blocks(blocks)


def make_exhaustive_cases():
    cases = []
    base_edges = [(1, 2), (2, 1), (2, 3), (3, 1)]
    for mask in range(1, 1 << len(base_edges)):
        subset = []
        street = 1
        for bit, (u, v) in enumerate(base_edges):
            if (mask >> bit) & 1:
                subset.append((u, v, street))
                street += 1
        cases.append((f"sub{mask:02d}", format_blocks([subset])))

    triangle_pairs = [(1, 2), (2, 3), (3, 1), (1, 1)]
    for order_idx, id_perm in enumerate([
        (1, 2, 3, 4), (4, 3, 2, 1), (2, 4, 1, 3), (3, 1, 4, 2)
    ]):
        block = [
            (triangle_pairs[i][0], triangle_pairs[i][1], id_perm[i])
            for i in range(4)
        ]
        cases.append((f"tri{order_idx}", format_blocks([block])))
    return cases


def main():
    verify_oracle_constants()
    suite = Suite(
        "JTRIP",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_loop", format_blocks([[(1, 1, 1)]]))
    suite.add("02_tiny", "single_edge_imp", format_blocks([[(4, 5, 1)]]))
    suite.add("02_tiny", "two_parallel", format_blocks([[(2, 1, 2), (1, 2, 1)]]))
    suite.add("02_tiny", "two_loops_disc", format_blocks([[(1, 1, 1), (2, 2, 2)]]))
    suite.add("02_tiny", "empty_input", "0 0\n")

    suite.add("03_boundary", "max_ids_loop", format_blocks([[(44, 44, MAX_STREET_ID)]]))
    suite.add("03_boundary", "start_reversed", format_blocks([
        [(44, 1, 10), (1, 2, 2), (2, 44, 1), (1, 44, 3), (44, 2, 4), (2, 1, 5)]
    ]))
    suite.add("03_boundary", "complete_k5", format_blocks([make_complete_double_or_odd(5)]))
    suite.add("03_boundary", "complete_k7", format_blocks([make_complete_double_or_odd(7)]))
    suite.add("03_boundary", "k6_odd_imp", format_blocks([make_complete_double_or_odd(6)]))
    suite.add("03_boundary", "single_max_block", format_blocks([make_max_dense_block(3001)]))

    suite.add("04_structured", "sorted_cycle44", format_blocks([
        [(i, (i % 44) + 1, i) for i in range(1, 45)]
    ]))
    suite.add("04_structured", "reverse_cycle44", format_blocks([
        [(i, (i % 44) + 1, 45 - i) for i in range(1, 45)]
    ]))
    suite.add("04_structured", "bouquet_20", format_blocks([make_bouquet(1, 20, 5, False)]))
    suite.add("04_structured", "bouquet_rev", format_blocks([make_bouquet(1, 20, 5, True)]))
    suite.add("04_structured", "all_self_loops", format_blocks([
        [(44, 44, i) for i in range(1, 201)]
    ]))
    suite.add("04_structured", "alternating_parallel", format_blocks([
        [(1, 2, i) if i % 2 == 1 else (2, 1, i) for i in range(1, 201)]
    ]))

    suite.add("05_adversarial", "bridge_chain_multi", format_blocks([
        make_max_cycle_chain(5001, MAX_STREET_ID, MAX_JUNCTION_ID)
    ]))
    suite.add("05_adversarial", "nested_loops_trap", format_blocks([
        [(2, 1, 1), (2, 1, 2), (2, 3, 3), (3, 2, 4), (2, 4, 5), (4, 2, 6), (1, 5, 7), (5, 1, 8)]
    ]))
    suite.add("05_adversarial", "late_odd_pair", format_blocks([
        make_max_cycle_chain(5002, MAX_STREET_ID - 2, MAX_JUNCTION_ID) + [(1, 2, MAX_STREET_ID - 1)]
    ]))
    suite.add("05_adversarial", "disjoint_even_pair", format_blocks([
        [(1, 2, 1), (2, 3, 2), (3, 1, 3), (4, 5, 4), (5, 6, 5), (6, 4, 6)]
    ]))

    suite.random_cases(make_random_block_set, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_blocks = [make_max_dense_block(8000 + idx) for idx in range(17)]
    suite.add("08_max_input", "dense_17_blocks", format_blocks(max_in_blocks))

    max_out_blocks = [make_max_dense_block(9000 + idx) for idx in range(32)]
    suite.add("09_max_output", "dense_32_blocks", format_blocks(max_out_blocks))

    suite.add("10_format", "blank_lines_spaces", (
        "\n   1   2   1  \n\n  2  3  2\n3 1 6\n1 2 5\n2 3 3\n3 1 4\n  0   0  \n\n"
        "  1\t2\t1\n2\t3\t2\n1\t3\t3\n2\t4\t4\n0\t0\n\n0  0\n"
    ))
    suite.add("10_format", "crlf_blocks", format_blocks([
        [(1, 2, 1), (2, 3, 2), (3, 1, 3)],
        [(1, 2, 1), (2, 3, 2), (3, 4, 3)],
    ], sep="\r\n", end="\r\n"))

    repeated_blocks = [
        [(1, 2, 1), (2, 3, 2), (3, 1, 6), (1, 2, 5), (2, 3, 3), (3, 1, 4)],
        [(1, 2, 1), (2, 3, 2), (1, 3, 3), (2, 4, 4)],
        [(44, 44, 1994)],
        [(2, 1, 2), (1, 2, 1)],
    ] * 15
    suite.add("11_state", "mixed_60_blocks", format_blocks(repeated_blocks))

    suite.add("12_numeric", "sparse_high_streets", format_blocks([
        [(44, 43, 1994), (43, 42, 1993), (42, 44, 1992), (42, 42, 1991), (44, 44, 1)]
    ]))
    suite.add("12_numeric", "full_range_1994", format_blocks([
        make_eulerian_walk(random.Random(12001), MAX_STREET_ID, [1, 2, 43, 44], shuffle_ids=True)
    ]))

    long_run_blocks = [make_max_cycle_chain(13000 + idx, MAX_STREET_ID, MAX_JUNCTION_ID) for idx in range(25)]
    suite.add("13_long_run", "chain_25_max", format_blocks(long_run_blocks))

    extreme_blocks = []
    for idx in range(16):
        extreme_blocks.append(make_max_dense_block(14000 + idx, MAX_STREET_ID, MAX_JUNCTION_ID))
    extreme_blocks.append(make_parallel_collision_block(MAX_STREET_ID, include_loops=True))
    extreme_blocks.append([(44, 44, i) for i in range(1, MAX_STREET_ID + 1)])
    suite.add("14_extreme", "combined_18_max", format_blocks(extreme_blocks))

    suite.add("15_envelope", "no_trailing_nl", format_blocks([
        [(1, 2, 1), (2, 3, 2), (3, 1, 3)]
    ], end=""), raw=True)
    suite.add("15_envelope", "leading_zeros_tabs", format_blocks([
        [(1, 2, 1), (2, 3, 2), (3, 1, 6), (1, 2, 5), (2, 3, 3), (3, 1, 4)]
    ], sep="\r\n", end="\r\n", zero_pad=True), raw=True)

    suite.add("16_recursion", "depth_1994_walk", format_blocks([
        [(i % 44 + 1, (i + 1) % 44 + 1, i + 1) for i in range(MAX_STREET_ID - 2)]
        + [((MAX_STREET_ID - 2) % 44 + 1, 1, MAX_STREET_ID - 1), (1, 1, MAX_STREET_ID)]
    ]))

    suite.add("17_memory", "max_table_12_blocks", format_blocks([
        make_max_dense_block(17000 + idx, MAX_STREET_ID, MAX_JUNCTION_ID) for idx in range(12)
    ]))

    suite.skip(
        "18_precision",
        "All inputs, junction numbers, street numbers, and outputs are exact integers with no floating-point arithmetic or rounding."
    )

    suite.add("19_collision", "parallel_1994_edges", format_blocks([
        make_parallel_collision_block(MAX_STREET_ID, include_loops=True)
    ]))

    suite.add("20_heuristic_trap", "greedy_bridge_trap", format_blocks([
        [(3, 1, 1), (1, 2, 2), (2, 3, 3), (3, 4, 4), (4, 5, 5), (5, 3, 6), (1, 6, 7), (6, 1, 8)]
    ]))
    suite.add("20_heuristic_trap", "vertex_vs_street_lex", format_blocks([
        [(1, 4, 1), (4, 1, 2), (1, 2, 10), (2, 3, 3), (3, 1, 4)]
    ]))
    suite.add("20_heuristic_trap", "first_endpoint_order", format_blocks([
        [(5, 1, 1), (1, 2, 2), (2, 5, 3), (1, 3, 4), (3, 1, 5)]
    ]))

    suite.write()


if __name__ == "__main__":
    main()
