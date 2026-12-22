#!/usr/bin/env python3
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

OUTPUT_PREFIX = "Rafael will find his love for "
OUTPUT_SUFFIX = " RS2D."
MAX_COST = 1_000_000
MAX_NODES = 1_000_000
MAX_EDGES = 1_000_000
MAX_CASES = 20
INF = 10**18


def parse_tokens(text):
    return [int(tok) for tok in text.split()]


def floyd_warshall(node_count, edges):
    dist = [[INF] * (node_count + 1) for _ in range(node_count + 1)]
    for node in range(1, node_count + 1):
        dist[node][node] = 0
    for src, dst, cost in edges:
        if cost < dist[src][dst]:
            dist[src][dst] = cost
    for mid in range(1, node_count + 1):
        row_mid = dist[mid]
        for src in range(1, node_count + 1):
            via = dist[src][mid]
            if via == INF:
                continue
            row_src = dist[src]
            for dst in range(1, node_count + 1):
                cand = via + row_mid[dst]
                if cand < row_src[dst]:
                    row_src[dst] = cand
    return dist[1][node_count]


def bellman_ford(node_count, edges):
    dist = [INF] * (node_count + 1)
    dist[1] = 0
    for _ in range(node_count - 1):
        changed = False
        for src, dst, cost in edges:
            cand = dist[src] + cost
            if cand < dist[dst]:
                dist[dst] = cand
                changed = True
        if not changed:
            break
    return dist[node_count]


def dijkstra_binary_heap(node_count, edges):
    if node_count == 1:
        return 0
    adj = [[] for _ in range(node_count + 1)]
    for src, dst, cost in edges:
        adj[src].append((dst, cost))
    dist = [INF] * (node_count + 1)
    dist[1] = 0
    queue = [(0, 1)]
    heappop = heapq.heappop
    heappush = heapq.heappush
    while queue:
        cur_dist, node = heappop(queue)
        if cur_dist != dist[node]:
            continue
        if node == node_count:
            return cur_dist
        for nxt, cost in adj[node]:
            cand = cur_dist + cost
            if cand < dist[nxt]:
                dist[nxt] = cand
                heappush(queue, (cand, nxt))
    return dist[node_count]


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    lines = []
    for _ in range(case_count):
        node_count = int(tokens[pos])
        edge_count = int(tokens[pos + 1])
        pos += 2
        if node_count == 1:
            pos += edge_count * 3
            answer = 0
        elif node_count <= 25 and edge_count <= 120:
            edges = []
            for _ in range(edge_count):
                edges.append((int(tokens[pos]), int(tokens[pos + 1]), int(tokens[pos + 2])))
                pos += 3
            answer = bellman_ford(node_count, edges)
        else:
            adj = [[] for _ in range(node_count + 1)]
            for _ in range(edge_count):
                src = int(tokens[pos])
                dst = int(tokens[pos + 1])
                cost = int(tokens[pos + 2])
                pos += 3
                adj[src].append((dst, cost))
            dist = [INF] * (node_count + 1)
            dist[1] = 0
            queue = [(0, 1)]
            heappop = heapq.heappop
            heappush = heapq.heappush
            answer = INF
            while queue:
                cur_dist, node = heappop(queue)
                if cur_dist != dist[node]:
                    continue
                if node == node_count:
                    answer = cur_dist
                    break
                for nxt, cost in adj[node]:
                    cand = cur_dist + cost
                    if cand < dist[nxt]:
                        dist[nxt] = cand
                        heappush(queue, (cand, nxt))
        lines.append(f"{OUTPUT_PREFIX}{answer}{OUTPUT_SUFFIX}")
    return "\n".join(lines) + "\n"


def format_case(instances):
    parts = [str(len(instances))]
    for node_count, edges in instances:
        parts.append(f"{node_count} {len(edges)}")
        parts.extend(f"{src} {dst} {cost}" for src, dst, cost in edges)
    return "\n".join(parts) + "\n"


def make_chain_text(node_count, edge_cost, extra_edges=()):
    lines = ["1", f"{node_count} {node_count - 1 + len(extra_edges)}"]
    lines.extend(f"{idx} {idx + 1} {edge_cost}" for idx in range(1, node_count))
    lines.extend(f"{src} {dst} {cost}" for src, dst, cost in extra_edges)
    return "\n".join(lines) + "\n"


def make_random_instance(rng, node_count, edge_count, max_cost):
    edges = []
    for idx in range(1, node_count):
        edges.append((idx, idx + 1, rng.randint(1, max_cost)))
    for _ in range(edge_count - (node_count - 1)):
        edges.append((rng.randint(1, node_count), rng.randint(1, node_count), rng.randint(1, max_cost)))
    rng.shuffle(edges)
    return node_count, edges


def make_random_block(rng, per_seed):
    instance_count = rng.randint(2, 6)
    instances = []
    edges_per = max(10, per_seed // instance_count)
    for idx in range(instance_count):
        if idx % 3 == 0:
            node_count = rng.randint(2, min(40, edges_per + 1))
            max_cost = 10
        elif idx % 3 == 1:
            node_count = rng.randint(5, min(60, edges_per + 1))
            max_cost = 1000
        else:
            node_count = rng.randint(10, min(80, edges_per + 1))
            max_cost = MAX_COST
        edge_count = max(node_count - 1, edges_per + rng.randint(0, 15))
        if node_count == 1:
            instances.append((1, [(1, 1, rng.randint(1, max_cost))]))
        else:
            instances.append(make_random_instance(rng, node_count, edge_count, max_cost))
    return format_case(instances)


def make_exhaustive_cases():
    base_edges = [(1, 2), (2, 3), (1, 3), (2, 1), (3, 2)]
    results = []
    packed = []
    for mask in range(1, 1 << len(base_edges)):
        chosen = []
        for bit, (src, dst) in enumerate(base_edges):
            if mask & (1 << bit):
                chosen.append((src, dst, 1 if (bit % 2 == 0) else 2))
        reachable = {1}
        for _ in range(3):
            for src, dst, _ in chosen:
                if src in reachable:
                    reachable.add(dst)
        if 3 in reachable:
            packed.append((3, chosen))
    for chunk_start in range(0, len(packed), 16):
        chunk = packed[chunk_start:chunk_start + 16]
        results.append((f"n3_part{chunk_start // 16:02d}", format_case(chunk)))
    return results


def verify_oracles():
    sample_edges_1 = [
        (1, 2, 7), (1, 5, 14), (1, 3, 9), (2, 4, 15),
        (2, 3, 10), (3, 5, 2), (3, 4, 11), (5, 6, 9), (4, 6, 6),
    ]
    sample_edges_2 = [
        (1, 2, 1), (1, 3, 5), (2, 4, 2), (3, 4, 2),
        (3, 5, 3), (2, 5, 3), (4, 5, 1),
    ]
    assert floyd_warshall(6, sample_edges_1) == 20
    assert bellman_ford(6, sample_edges_1) == 20
    assert dijkstra_binary_heap(6, sample_edges_1) == 20
    assert floyd_warshall(5, sample_edges_2) == 4
    assert bellman_ford(5, sample_edges_2) == 4
    assert dijkstra_binary_heap(5, sample_edges_2) == 4
    assert bellman_ford(1, [(1, 1, 999)]) == 0
    assert dijkstra_binary_heap(1, [(1, 1, 999)]) == 0
    for _ in range(10):
        rng = random.Random(1000 + _)
        n_test = rng.randint(2, 12)
        test_edges = [(i, i + 1, rng.randint(1, 50)) for i in range(1, n_test)]
        for _ in range(rng.randint(1, 20)):
            test_edges.append((rng.randint(1, n_test), rng.randint(1, n_test), rng.randint(1, 50)))
        ans_fw = floyd_warshall(n_test, test_edges)
        ans_bf = bellman_ford(n_test, test_edges)
        ans_dj = dijkstra_binary_heap(n_test, test_edges)
        assert ans_fw == ans_bf == ans_dj


def build_suite():
    verify_oracles()
    sample_input = (
        "2\n"
        "6 9\n"
        "1 2 7\n"
        "1 5 14\n"
        "1 3 9\n"
        "2 4 15\n"
        "2 3 10\n"
        "3 5 2\n"
        "3 4 11\n"
        "5 6 9\n"
        "4 6 6\n"
        "5 7\n"
        "1 2 1\n"
        "1 3 5\n"
        "2 4 2\n"
        "3 4 2\n"
        "3 5 3\n"
        "2 5 3\n"
        "4 5 1\n"
    )
    sample_expected = (
        "Rafael will find his love for 20 RS2D.\n"
        "Rafael will find his love for 4 RS2D.\n"
    )
    assert oracle(sample_input) == sample_expected

    suite = Suite(
        "RS2D",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=20_000_000,
        max_output_bytes=980,
    )
    suite.add("01_sample", "sample", sample_input, expected=sample_expected)

    suite.add("02_tiny", "single_node_loop", format_case([(1, [(1, 1, 1)])]))
    suite.add("02_tiny", "single_node_multi_loops", format_case([(1, [(1, 1, 5), (1, 1, 1000000), (1, 1, 1)])]))
    suite.add("02_tiny", "two_nodes_single_edge", format_case([(2, [(1, 2, 1)])]))
    suite.add("02_tiny", "two_nodes_parallel", format_case([(2, [(1, 2, 100), (1, 2, 7), (1, 2, 50), (2, 1, 1)])]))
    suite.add("02_tiny", "three_nodes_bypass", format_case([(3, [(1, 3, 10), (1, 2, 3), (2, 3, 4)])]))

    suite.add("03_boundary", "min_two_nodes", format_case([(2, [(1, 2, 1), (2, 2, 1)])]))
    suite.add("03_boundary", "max_single_edge_cost", format_case([(2, [(1, 2, MAX_COST)])]))
    suite.add("03_boundary", "self_loop_max_cost", format_case([(1, [(1, 1, MAX_COST)])]))
    suite.add("03_boundary", "twelve_digit_chain", make_chain_text(100_001, MAX_COST))
    suite.add("03_boundary", "max_k_min_graphs", format_case([(1, [(1, 1, 1)]) if i % 2 == 0 else (2, [(1, 2, MAX_COST)]) for i in range(MAX_CASES)]))

    reverse_chain = [(1, 199, 3)] + [(i, i - 1, 2) for i in range(199, 1, -1)] + [(2, 200, 5)]
    diamond_edges = []
    for k in range(50):
        base = 3 * k + 1
        diamond_edges.extend([
            (base, base + 1, 10),
            (base, base + 2, 3),
            (base + 1, base + 3, 1),
            (base + 2, base + 3, 9),
        ])
    star_edges = [(1, i, i * 100) for i in range(2, 101)] + [(i, 101, 1) for i in range(2, 101)]
    complete_edges = [(u, v, (u * 37 + v * 13) % 97 + 1) for u in range(1, 16) for v in range(1, 16) if u != v]
    equal_edges = [(i, i + 1, 42) for i in range(1, 100)] + [(i, i + 2, 42) for i in range(1, 99)]
    suite.add("04_structured", "reverse_numbered_chain", format_case([(200, reverse_chain)]))
    suite.add("04_structured", "diamond_chain", format_case([(151, diamond_edges)]))
    suite.add("04_structured", "star_fan_out_in", format_case([(101, star_edges)]))
    suite.add("04_structured", "complete_directed_15", format_case([(15, complete_edges)]))
    suite.add("04_structured", "all_equal_weights", format_case([(100, equal_edges)]))

    parallel_dec = [(1, 2, 1_000_000 - i) for i in range(50_000)]
    anti_spfa = []
    for i in range(1, 2000):
        anti_spfa.append((i, i + 1, 1))
    for i in range(1, 1998):
        anti_spfa.append((i, 2000, 100_000 - i))
    dead_end = [(1, 2, 1)]
    for i in range(2, 500):
        dead_end.append((i, i + 1, 1))
        dead_end.append((i, 2, 1))
    dead_end.append((1, 501, 1_000_000))
    cascade = []
    for i in range(1, 500):
        cascade.append((i, i + 1, 1))
        for j in range(1, 4):
            if i + j * 10 <= 500:
                cascade.append((i, i + j * 10, 1000 - j))
    suite.add("05_adversarial", "parallel_decreasing_50k", format_case([(2, parallel_dec)]))
    suite.add("05_adversarial", "anti_spfa_shortcuts", format_case([(2000, anti_spfa)]))
    suite.add("05_adversarial", "cheap_dead_end_trap", format_case([(501, dead_end)]))
    suite.add("05_adversarial", "relaxation_cascade", format_case([(500, cascade)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_text = make_chain_text(MAX_NODES, MAX_COST, extra_edges=[(1, 1, 1)])
    max_in_expected = f"{OUTPUT_PREFIX}{(MAX_NODES - 1) * MAX_COST}{OUTPUT_SUFFIX}\n"
    suite.add("08_max_input", "million_chain", max_in_text, expected=max_in_expected)

    max_out_instances = [(1001, [(i, i + 1, MAX_COST) for i in range(1, 1001)]) for _ in range(MAX_CASES)]
    max_out_expected = "".join(f"{OUTPUT_PREFIX}{1000 * MAX_COST}{OUTPUT_SUFFIX}\n" for _ in range(MAX_CASES))
    suite.add("09_max_output", "twenty_ten_digit", format_case(max_out_instances), expected=max_out_expected)

    format_text = "\n  2  \n\n  3   3\n\n1   2   5\n 2  3   4 \n1 3 12\n\n\n  2  1 \n1   2   7\n\n"
    suite.add("10_format", "blank_lines_and_spaces", format_text)

    state_instances = [
        (500, [(i, i + 1, 10) for i in range(1, 500)]),
        (1, [(1, 1, 99999)]),
        (500, [(i, i + 1, 10) for i in range(1, 500)]),
        (2, [(1, 2, 3)]),
        (10, [(i, i + 1, i) for i in range(1, 10)] + [(1, 10, 100)]),
        (1, [(1, 1, 1)]),
        (500, [(i, i + 1, 10) for i in range(1, 500)]),
    ]
    suite.add("11_state", "mixed_sizes_and_repeats", format_case(state_instances))

    suite.add("12_numeric", "over_int32_signed", make_chain_text(3000, MAX_COST))
    suite.add("12_numeric", "over_uint32", make_chain_text(5000, MAX_COST))
    suite.add("12_numeric", "max_twelve_digits_chain", format_case([
        (100_001, [(i, i + 1, MAX_COST) for i in range(1, 100_001)]),
        (2, [(1, 2, MAX_COST)]),
    ]), expected=(
        f"{OUTPUT_PREFIX}{100_000 * MAX_COST}{OUTPUT_SUFFIX}\n"
        f"{OUTPUT_PREFIX}{MAX_COST}{OUTPUT_SUFFIX}\n"
    ))

    long_rng = random.Random(20269999)
    long_instances = []
    for idx in range(MAX_CASES):
        long_instances.append(make_random_instance(long_rng, 4000, 10000, MAX_COST))
    suite.add("13_long_run", "twenty_medium_graphs", format_case(long_instances))

    extreme_rng = random.Random(20267777)
    extreme_instances = [
        (100_001, [(i, i + 1, MAX_COST) for i in range(1, 100_001)] + [
            (extreme_rng.randint(1, 100_001), extreme_rng.randint(1, 100_001), MAX_COST)
            for _ in range(100_000)
        ])
    ]
    for _ in range(MAX_CASES - 1):
        extreme_instances.append((1001, [(i, i + 1, MAX_COST) for i in range(1, 1001)]))
    extreme_text = format_case(extreme_instances)
    suite.add("14_extreme", "max_k_cost_and_large_graph", extreme_text)

    env_crlf = "2\r\n0003\t00003\r\n01\t02\t00010\r\n02\t03\t00020\r\n01\t03\t00099\r\n\r\n001\t001\r\n1\t1\t00007   "
    env_expected = f"{OUTPUT_PREFIX}30{OUTPUT_SUFFIX}\n{OUTPUT_PREFIX}0{OUTPUT_SUFFIX}\n"
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_crlf, expected=env_expected, raw=True)

    chain_200k_expected = f"{OUTPUT_PREFIX}{199_999 * MAX_COST}{OUTPUT_SUFFIX}\n"
    suite.add("16_recursion", "deep_chain_200k", make_chain_text(200_000, MAX_COST), expected=chain_200k_expected)

    mem_rng = random.Random(20265555)
    mem_lines = ["1", f"{MAX_NODES} {MAX_EDGES}"]
    for i in range(1, MAX_NODES):
        mem_lines.append(f"{i} {i + 1} {mem_rng.randint(10, MAX_COST)}")
    mem_lines.append(f"1 {MAX_NODES} {MAX_COST}")
    mem_text = "\n".join(mem_lines) + "\n"
    mem_expected = f"{OUTPUT_PREFIX}{MAX_COST}{OUTPUT_SUFFIX}\n"
    suite.add("17_memory", "million_nodes_and_edges_shortcut", mem_text, expected=mem_expected)

    suite.skip("18_precision", "RS2D input edge costs and output path totals are exact positive integers with no floating-point values, division, or rounding.")
    suite.skip("19_collision", "RS2D uses dense vertex labels 1..N indexed directly in flat arrays with no hashing or hash-table containers required.")

    greedy_trap = [(1, 2, 1), (2, 4, 1_000_000), (1, 3, 2), (3, 4, 2)]
    bfs_trap = [(1, 4, 1000), (1, 2, 1), (2, 3, 1), (3, 4, 1)]
    suite.add("20_heuristic_trap", "greedy_and_bfs_fail", format_case([(4, greedy_trap), (4, bfs_trap)]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B, total={report['total_input_bytes'] + report['total_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
