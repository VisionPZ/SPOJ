#!/usr/bin/env python3
import collections
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def reachable_nodes(adj, start, banned=0):
    seen = {start}
    queue = collections.deque([start])
    while queue:
        node = queue.popleft()
        for nxt in adj[node]:
            if nxt != banned and nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return seen


def find_candidates_by_removal(point_count, adj, source_point):
    comp = reachable_nodes(adj, source_point)
    cuts = []
    for node in range(1, point_count + 1):
        if node == source_point or node not in comp:
            continue
        rem = reachable_nodes(adj, source_point, banned=node)
        if len(rem) < len(comp) - 1:
            cuts.append(node)
    if cuts:
        return cuts
    return [node for node in range(1, point_count + 1) if node != source_point]


def max_flow_edmonds_karp(point_count, matrix, source_point, sink_point):
    cap = [row[:] for row in matrix]
    adj = [[] for _ in range(point_count + 1)]
    for u in range(1, point_count + 1):
        for v in range(u + 1, point_count + 1):
            if cap[u][v] > 0:
                adj[u].append(v)
                adj[v].append(u)
    total = 0
    while True:
        parent = [-1] * (point_count + 1)
        parent[source_point] = source_point
        queue = collections.deque([source_point])
        while queue and parent[sink_point] == -1:
            node = queue.popleft()
            for nxt in adj[node]:
                if parent[nxt] == -1 and cap[node][nxt] > 0:
                    parent[nxt] = node
                    queue.append(nxt)
                    if nxt == sink_point:
                        break
        if parent[sink_point] == -1:
            break
        bottleneck = None
        cur = sink_point
        while cur != source_point:
            prev = parent[cur]
            avail = cap[prev][cur]
            if bottleneck is None or avail < bottleneck:
                bottleneck = avail
            cur = prev
        cur = sink_point
        while cur != source_point:
            prev = parent[cur]
            cap[prev][cur] -= bottleneck
            cap[cur][prev] += bottleneck
            cur = prev
        total += bottleneck
    return total


def max_flow_push_relabel(point_count, matrix, source_point, sink_point):
    node_count = point_count + 1
    cap = [row[:] for row in matrix]
    adj = [[] for _ in range(node_count)]
    for u in range(1, node_count):
        for v in range(u + 1, node_count):
            if cap[u][v] > 0:
                adj[u].append(v)
                adj[v].append(u)
    height = [0] * node_count
    excess = [0] * node_count
    ptr = [0] * node_count
    in_queue = [False] * node_count
    queue = collections.deque()

    height[source_point] = point_count
    for nxt in adj[source_point]:
        flow = cap[source_point][nxt]
        if flow > 0:
            cap[source_point][nxt] -= flow
            cap[nxt][source_point] += flow
            excess[nxt] += flow
            excess[source_point] -= flow
            if nxt != sink_point and not in_queue[nxt]:
                in_queue[nxt] = True
                queue.append(nxt)

    def global_relabel():
        dist = [point_count] * node_count
        dist[sink_point] = 0
        bfs = collections.deque([sink_point])
        while bfs:
            cur = bfs.popleft()
            next_d = dist[cur] + 1
            for prev in adj[cur]:
                if cap[prev][cur] > 0 and dist[prev] > next_d:
                    dist[prev] = next_d
                    bfs.append(prev)
        dist[source_point] = point_count
        for node in range(1, node_count):
            if node != source_point:
                height[node] = dist[node]

    global_relabel()
    relabel_steps = 0
    relabel_limit = max(point_count * 4, 20)

    while queue:
        node = queue.popleft()
        in_queue[node] = False
        while excess[node] > 0:
            if ptr[node] < len(adj[node]):
                nxt = adj[node][ptr[node]]
                if cap[node][nxt] > 0 and height[node] == height[nxt] + 1:
                    pushed = excess[node] if excess[node] < cap[node][nxt] else cap[node][nxt]
                    cap[node][nxt] -= pushed
                    cap[nxt][node] += pushed
                    excess[node] -= pushed
                    excess[nxt] += pushed
                    if nxt != source_point and nxt != sink_point and not in_queue[nxt]:
                        in_queue[nxt] = True
                        queue.append(nxt)
                else:
                    ptr[node] += 1
            else:
                best_h = 2 * point_count + 5
                for nxt in adj[node]:
                    if cap[node][nxt] > 0 and height[nxt] + 1 < best_h:
                        best_h = height[nxt] + 1
                height[node] = best_h
                ptr[node] = 0
                relabel_steps += 1
                if relabel_steps >= relabel_limit:
                    relabel_steps = 0
                    global_relabel()
                if height[node] >= point_count:
                    break
    return excess[sink_point]


def solve_case(point_count, edges, source_point):
    matrix = [[0] * (point_count + 1) for _ in range(point_count + 1)]
    adj = [set() for _ in range(point_count + 1)]
    for first_node, second_node, cap in edges:
        if first_node == second_node:
            continue
        matrix[first_node][second_node] += cap
        matrix[second_node][first_node] += cap
        adj[first_node].add(second_node)
        adj[second_node].add(first_node)
    candidates = find_candidates_by_removal(point_count, adj, source_point)
    comp = reachable_nodes(adj, source_point)
    flows = []
    for sink_point in candidates:
        if sink_point not in comp:
            flows.append(0)
        else:
            flows.append(max_flow_push_relabel(point_count, matrix, source_point, sink_point))
    flows.sort(reverse=True)
    return flows


def oracle(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    blocks = []
    case_number = 0
    while pos + 1 < total:
        point_count = int(tokens[pos])
        tunnel_count = int(tokens[pos + 1])
        pos += 2
        edges = []
        for _ in range(tunnel_count):
            first_node = int(tokens[pos])
            second_node = int(tokens[pos + 1])
            cap = int(tokens[pos + 2])
            pos += 3
            edges.append((first_node, second_node, cap))
        source_point = int(tokens[pos])
        pos += 1
        flows = solve_case(point_count, edges, source_point)
        case_number += 1
        lines = [f"Case {case_number}", "", f"Points: {len(flows)}"]
        lines.extend(str(value) for value in flows)
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def format_case(point_count, edges, source_point):
    lines = [f"{point_count} {len(edges)}"]
    for first_node, second_node, cap in edges:
        lines.append(f"{first_node} {second_node} {cap}")
    lines.append(str(source_point))
    return "\n".join(lines)


def format_cases(cases):
    return "\n".join(format_case(pc, edges, src) for pc, edges, src in cases) + "\n"


def check_oracle():
    sample_text = format_cases([
        (4, [(1, 2, 5), (1, 4, 8), (2, 3, 3), (2, 4, 11), (3, 4, 6)], 1),
        (5, [(1, 2, 5), (1, 4, 8), (2, 3, 3), (2, 4, 11), (3, 4, 6), (4, 5, 12)], 2),
    ])
    expected_sample = (
        "Case 1\n\nPoints: 3\n13\n13\n9\n\n"
        "Case 2\n\nPoints: 1\n19\n"
    )
    assert oracle(sample_text) == expected_sample
    diamond = [[0] * 5 for _ in range(5)]
    for u, v, c in [(1, 2, 100), (1, 3, 100), (2, 3, 1), (2, 4, 100), (3, 4, 100)]:
        diamond[u][v] += c
        diamond[v][u] += c
    assert max_flow_push_relabel(4, diamond, 1, 4) == 200
    assert max_flow_edmonds_karp(4, diamond, 1, 4) == 200
    rng = random.Random(12345)
    for _ in range(25):
        n = rng.randint(2, 10)
        mat = [[0] * (n + 1) for _ in range(n + 1)]
        for u in range(1, n + 1):
            for v in range(u + 1, n + 1):
                if rng.random() < 0.45:
                    w = rng.randint(1, 50)
                    mat[u][v] += w
                    mat[v][u] += w
        s = rng.randint(1, n)
        for t in range(1, n + 1):
            if t == s:
                continue
            pr = max_flow_push_relabel(n, mat, s, t)
            ek = max_flow_edmonds_karp(n, mat, s, t)
            assert pr == ek
    star_case = format_case(4, [(1, 2, 7), (1, 3, 4), (1, 4, 9)], 1) + "\n"
    assert oracle(star_case) == "Case 1\n\nPoints: 3\n9\n7\n4\n"


def make_biconnected_ring(n, rng, cap_lo, cap_hi, extra_edges=0):
    edges = [(i, i + 1, rng.randint(cap_lo, cap_hi)) for i in range(1, n)]
    edges.append((n, 1, rng.randint(cap_lo, cap_hi)))
    for _ in range(extra_edges):
        u = rng.randint(1, n)
        v = rng.randint(1, n - 1)
        if v >= u:
            v += 1
        edges.append((u, v, rng.randint(cap_lo, cap_hi)))
    return edges


def make_random_connected(rng, n, extra_prob=0.25, cap_lo=1, cap_hi=1000):
    order = list(range(1, n + 1))
    rng.shuffle(order)
    edges = []
    for i in range(1, n):
        parent = order[rng.randint(0, i - 1)]
        node = order[i]
        edges.append((parent, node, rng.randint(cap_lo, cap_hi)))
    if n >= 2:
        for i in range(n):
            for j in range(i + 1, n):
                if rng.random() < extra_prob:
                    edges.append((order[i], order[j], rng.randint(cap_lo, cap_hi)))
    return edges


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        if idx < 175:
            n = rng.randint(2, 9)
            cap_hi = rng.choice([5, 50, 1000, 100000])
            mode = rng.randint(0, 4)
            if mode == 0:
                edges = make_random_connected(rng, n, 0.0, 1, cap_hi)
            elif mode == 1:
                edges = make_random_connected(rng, n, 0.35, 1, cap_hi)
            elif mode == 2:
                edges = make_biconnected_ring(n, rng, 1, cap_hi, rng.randint(0, n))
            elif mode == 3:
                edges = make_random_connected(rng, n, 0.2, 1, cap_hi)
                for _ in range(rng.randint(1, 5)):
                    u = rng.randint(1, n)
                    v = rng.randint(1, n)
                    edges.append((u, v, rng.randint(1, cap_hi)))
            else:
                edge_cnt = rng.randint(1, max(1, n))
                edges = [(rng.randint(1, n), rng.randint(1, n), rng.randint(1, cap_hi)) for _ in range(edge_cnt)]
        else:
            n = rng.randint(10, 16)
            cap_hi = rng.choice([100, 100000, 1000000000])
            edges = make_random_connected(rng, n, 0.2, 1, cap_hi)
        src = rng.randint(1, n)
        cases.append((n, edges, src))
    return format_cases(cases)


def build_suite():
    check_oracle()
    suite = Suite(
        "PROBMOR",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=200000,
        max_output_bytes=40000,
    )
    suite.skip(
        "18_precision",
        "All tunnel capacities and worker counts are strictly positive integers; no floating-point arithmetic is used.",
    )
    suite.skip(
        "19_collision",
        "Vertices are integers from 1 to 100 indexed directly in flat arrays; no hash table or hash container is used.",
    )

    sample_text = format_cases([
        (4, [(1, 2, 5), (1, 4, 8), (2, 3, 3), (2, 4, 11), (3, 4, 6)], 1),
        (5, [(1, 2, 5), (1, 4, 8), (2, 3, 3), (2, 4, 11), (3, 4, 6), (4, 5, 12)], 2),
    ])
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_self_loop", format_case(1, [(1, 1, 5)], 1))
    suite.add("02_tiny", "n2_single_edge", format_case(2, [(1, 2, 7)], 1))
    suite.add("02_tiny", "n2_parallel_edges", format_case(2, [(1, 2, 3), (2, 1, 9), (1, 2, 1)], 2))
    suite.add("02_tiny", "n3_path_src_end", format_case(3, [(1, 2, 5), (2, 3, 8)], 1))
    suite.add("02_tiny", "n3_path_src_mid", format_case(3, [(1, 2, 5), (2, 3, 8)], 2))
    suite.add("02_tiny", "n3_triangle", format_case(3, [(1, 2, 4), (2, 3, 6), (3, 1, 5)], 3))

    suite.add("03_boundary", "n100_path_src1", format_case(100, [(i, i + 1, i) for i in range(1, 100)], 1))
    suite.add("03_boundary", "n100_path_src100", format_case(100, [(i, i + 1, 100 - i) for i in range(1, 100)], 100))
    suite.add("03_boundary", "n100_ring_cap1", format_case(100, [(i, (i % 100) + 1, 1) for i in range(1, 101)], 1))
    suite.add("03_boundary", "n100_star_center_src", format_case(100, [(1, i, i * 10) for i in range(2, 101)], 1))
    suite.add("03_boundary", "n100_star_leaf_src", format_case(100, [(1, i, i * 10) for i in range(2, 101)], 50))
    suite.add("03_boundary", "min_and_max_cap", format_case(4, [(1, 2, 1), (2, 3, 2147483647), (3, 4, 1), (4, 1, 2147483647)], 1))
    suite.add("03_boundary", "disconnected_src_isolated", format_case(5, [(2, 3, 4), (3, 4, 5), (4, 5, 6)], 1))
    suite.add("03_boundary", "disconnected_two_comp", format_case(6, [(1, 2, 5), (2, 3, 6), (3, 1, 7), (4, 5, 8), (5, 6, 9)], 1))

    all_eq_cycle = [(i, (i % 20) + 1, 13) for i in range(1, 21)]
    suite.add("04_structured", "equal_cap_cycle", format_case(20, all_eq_cycle, 10))
    barbell = (
        [(1, 2, 5), (2, 3, 5), (3, 1, 5)]
        + [(3, 4, 100), (4, 5, 100)]
        + [(5, 6, 7), (6, 7, 7), (7, 5, 7)]
    )
    suite.add("04_structured", "barbell_bridge", format_case(7, barbell, 1))
    bowtie = [(1, 2, 10), (2, 3, 10), (3, 1, 10), (3, 4, 4), (4, 5, 4), (5, 3, 4)]
    suite.add("04_structured", "bowtie_src_cut", format_case(5, bowtie, 3))
    suite.add("04_structured", "bowtie_src_side", format_case(5, bowtie, 1))
    bipartite = []
    for left in range(1, 11):
        for right in range(11, 21):
            bipartite.append((left, right, (left * right) % 17 + 1))
    suite.add("04_structured", "complete_bipartite_k10_10", format_case(20, bipartite, 1))
    ladder = []
    for i in range(1, 16):
        ladder.append((i, i + 1, 20 + i))
        ladder.append((i + 16, i + 17, 40 - i))
    for i in range(1, 17):
        ladder.append((i, i + 16, 15))
    suite.add("04_structured", "ladder_32", format_case(32, ladder, 1))
    caterpillar = [(i, i + 1, 50) for i in range(1, 20)] + [(i, 20 + i, i * 2) for i in range(1, 20)]
    suite.add("04_structured", "caterpillar_39", format_case(39, caterpillar, 1))

    adv_rng = random.Random(9001)
    k50_edges = []
    for u in range(1, 51):
        for v in range(u + 1, 51):
            k50_edges.append((u, v, adv_rng.randint(1, 100000)))
    suite.add("05_adversarial", "complete_k50", format_case(50, k50_edges, 1))
    layered = []
    for node in range(2, 26):
        layered.append((1, node, 1000))
    for node in range(2, 26):
        for nxt in range(26, 50):
            layered.append((node, nxt, 1 if (node + nxt) % 2 == 0 else 2))
    for node in range(26, 50):
        layered.append((node, 50, 1000))
    suite.add("05_adversarial", "layered_bottleneck_50", format_case(50, layered, 1))
    multi_cut_chain = []
    for block in range(10):
        base = block * 5 + 1
        multi_cut_chain.append((base, base + 1, 10))
        multi_cut_chain.append((base, base + 2, 10))
        multi_cut_chain.append((base + 1, base + 3, 10))
        multi_cut_chain.append((base + 2, base + 3, 10))
        multi_cut_chain.append((base + 3, base + 4, 15))
        if block < 9:
            multi_cut_chain.append((base + 4, base + 5, 25))
    suite.add("05_adversarial", "chain_of_diamonds_50", format_case(50, multi_cut_chain, 1))
    dense_parallel = []
    for idx in range(500):
        u = (idx % 20) + 1
        v = ((idx * 7) % 20) + 1
        dense_parallel.append((u, v, 1000 + idx))
    suite.add("05_adversarial", "parallel_and_self_loops", format_case(20, dense_parallel, 5))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exhaustive_items = []
    edges_k4 = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
    for mask in range(1, 64):
        if mask % 3 != 0:
            continue
        selected = []
        for bit, (u, v) in enumerate(edges_k4):
            if (mask >> bit) & 1:
                selected.append((u, v, bit + 1))
        exhaustive_items.append((f"k4_mask_{mask:02d}", format_case(4, selected, 1)))
    for label, text in exhaustive_items:
        suite.add("07_exhaustive", label, text)

    max_in_rng = random.Random(202608)
    max_in_edges = []
    for u in range(1, 101):
        for v in range(u + 1, 101):
            max_in_edges.append((u, v, max_in_rng.randint(100000000, 999999999)))
    while len(max_in_edges) < 12000:
        u = max_in_rng.randint(1, 100)
        v = max_in_rng.randint(1, 99)
        if v >= u:
            v += 1
        max_in_edges.append((u, v, max_in_rng.randint(100000000, 999999999)))
    suite.add("08_max_input", "dense_n100_12000_edges", format_case(100, max_in_edges, 1))

    max_out_rng = random.Random(202609)
    max_out_cases = []
    for _ in range(40):
        ring_edges = make_biconnected_ring(100, max_out_rng, 100000000, 999999999, 25)
        max_out_cases.append((100, ring_edges, max_out_rng.randint(1, 100)))
    suite.add("09_max_output", "40x_biconnected_n100", format_cases(max_out_cases))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n\n  4   5  \n\n1  2  5\n1 4 8\n2 3 3\n2 4 11\n3 4 6\n\n  1 \n\n\n5 6\n1 2 5\n1 4 8\n2 3 3\n2 4 11\n3 4 6\n4 5 12\n2\n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_and_tabs",
        "4\t5\r\n1\t2\t5\r\n1\t4\t8\r\n2\t3\t3\r\n2\t4\t11\r\n3\t4\t6\r\n1\r\n5\t6\r\n1\t2\t5\r\n1\t4\t8\r\n2\t3\t3\r\n2\t4\t11\r\n3\t4\t6\r\n4\t5\t12\r\n2\r\n",
        raw=True,
    )

    state_block_a = (4, [(1, 2, 5), (1, 4, 8), (2, 3, 3), (2, 4, 11), (3, 4, 6)], 1)
    state_block_b = (5, [(1, 2, 5), (1, 4, 8), (2, 3, 3), (2, 4, 11), (3, 4, 6), (4, 5, 12)], 2)
    state_block_c = (3, [(1, 2, 100), (2, 3, 1)], 1)
    suite.add(
        "11_state",
        "repeated_mixed_blocks",
        format_cases([state_block_b, state_block_a, state_block_c, state_block_a, state_block_b, state_block_c, state_block_a]),
    )
    suite.add(
        "11_state",
        "large_then_tiny",
        format_cases([
            (100, [(i, (i % 100) + 1, 999999) for i in range(1, 101)], 1),
            (2, [(1, 2, 3)], 1),
            (1, [(1, 1, 42)], 1),
            (2, [(1, 2, 9)], 2),
        ]),
    )

    suite.add(
        "12_numeric",
        "int32_overflow_sum",
        format_case(4, [(1, 2, 2000000000), (1, 3, 2000000000), (2, 4, 2000000000), (3, 4, 2000000000)], 1),
    )
    suite.add(
        "12_numeric",
        "cap_1e12_parallel",
        format_case(4, [(1, 2, 1000000000000)] * 5 + [(2, 3, 1000000000000), (3, 4, 1000000000000), (4, 1, 1000000000000)], 1),
    )
    suite.add(
        "12_numeric",
        "cap_1e15_cut",
        format_case(5, [(1, 2, 1000000000000000), (1, 3, 1000000000000000), (1, 4, 1000000000000000), (2, 5, 1000000000000000), (3, 5, 1000000000000000), (4, 5, 1000000000000000)], 1),
    )

    long_rng = random.Random(202613)
    long_cases = []
    for _ in range(12):
        edges = make_biconnected_ring(100, long_rng, 1000, 1000000, 400)
        long_cases.append((100, edges, long_rng.randint(1, 100)))
    suite.add("13_long_run", "12x_n100_500_edges", format_cases(long_cases))

    extreme_rng = random.Random(202614)
    extreme_cases = []
    for _ in range(5):
        edges = make_biconnected_ring(100, extreme_rng, 100000000000, 999999999999, 600)
        extreme_cases.append((100, edges, extreme_rng.randint(1, 100)))
    suite.add("14_extreme", "5x_n100_large_cap_dense", format_cases(extreme_cases))

    suite.add(
        "15_envelope",
        "no_trailing_nl_and_leading_zeros",
        "004 005\n001 002 005\n001 004 008\n002 003 003\n002 004 011\n003 004 006\n001",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "single_line_tokens_tabs_crlf",
        "4 5\t1 2 5   1 4 8\r\n2 3 3\t\t2 4 11   3 4 6 1   ",
        raw=True,
    )

    suite.add("16_recursion", "deep_chain_n100", format_case(100, [(i, i + 1, 1000 + i) for i in range(1, 100)], 1))

    mem_rng = random.Random(202617)
    mem_edges = []
    for u in range(1, 101):
        for v in range(u + 1, 101):
            mem_edges.append((u, v, mem_rng.randint(1, 1000000)))
    suite.add("17_memory", "full_k100_4950_edges", format_case(100, mem_edges, 100))

    suite.add(
        "20_heuristic_trap",
        "augmenting_reversal_diamond",
        format_case(4, [(1, 2, 100), (1, 3, 100), (2, 3, 1), (2, 4, 100), (3, 4, 100)], 1),
    )
    suite.add(
        "20_heuristic_trap",
        "source_is_only_cut_vertex",
        format_case(5, [(1, 2, 10), (2, 3, 10), (3, 1, 10), (1, 4, 25), (4, 5, 25), (5, 1, 25)], 1),
    )
    suite.add(
        "20_heuristic_trap",
        "parallel_edge_overwrite_trap",
        format_case(3, [(1, 2, 50), (1, 2, 60), (2, 3, 80), (1, 3, 1)], 1),
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
