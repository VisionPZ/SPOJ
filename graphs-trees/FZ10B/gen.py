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


def dinic_max_flow(adj, source, sink):
    node_count = len(adj)
    residual = [row[:] for row in adj]
    total_flow = 0
    while True:
        level = [-1] * node_count
        level[source] = 0
        queue = deque([source])
        while queue:
            current = queue.popleft()
            if current == sink:
                break
            next_level = level[current] + 1
            row = residual[current]
            for nxt in range(node_count):
                if level[nxt] == -1 and row[nxt] > 0:
                    level[nxt] = next_level
                    queue.append(nxt)
        if level[sink] == -1:
            break
        pointer = [0] * node_count

        def send(current, pushed):
            if current == sink:
                return pushed
            row = residual[current]
            next_level = level[current] + 1
            while pointer[current] < node_count:
                nxt = pointer[current]
                if level[nxt] == next_level and row[nxt] > 0:
                    sent = send(nxt, pushed if pushed < row[nxt] else row[nxt])
                    if sent > 0:
                        row[nxt] -= sent
                        residual[nxt][current] += sent
                        return sent
                pointer[current] += 1
            return 0

        while True:
            pushed = send(source, 1 << 62)
            if pushed == 0:
                break
            total_flow += pushed
    return total_flow


def solve_case_dinic(node_count, entrance, edges):
    adj = [[0] * node_count for _ in range(node_count)]
    for left, right, cap in edges:
        if left != right:
            adj[left][right] += cap
            adj[right][left] += cap
    best = 1 << 62
    for target in range(node_count):
        if target == entrance:
            continue
        flow = dinic_max_flow(adj, entrance, target)
        if flow < best:
            best = flow
            if best == 0:
                return 0
    return best


def oracle(text):
    tokens = text.split()
    pos = 0
    outputs = []
    while pos + 2 < len(tokens):
        node_count = int(tokens[pos])
        edge_count = int(tokens[pos + 1])
        entrance = int(tokens[pos + 2])
        pos += 3
        if node_count == 0 and edge_count == 0 and entrance == 0:
            break
        edges = []
        for _ in range(edge_count):
            left = int(tokens[pos]) - 1
            right = int(tokens[pos + 1]) - 1
            cap = int(tokens[pos + 2])
            pos += 3
            edges.append((left, right, cap))
        outputs.append(str(solve_case_dinic(node_count, entrance - 1, edges)))
    return "\n".join(outputs) + "\n" if outputs else ""


def format_cases(cases):
    lines = []
    for node_count, entrance, edges in cases:
        lines.append(f"{node_count} {len(edges)} {entrance}")
        for left, right, cap in edges:
            lines.append(f"{left} {right} {cap}")
    lines.append("0 0 0")
    return "\n".join(lines) + "\n"


def format_case(node_count, entrance, edges):
    return format_cases([(node_count, entrance, edges)])


def clique_padded(node_count, cap, total_edges, seed):
    rng = random.Random(seed)
    edges = []
    for left in range(1, node_count + 1):
        for right in range(left + 1, node_count + 1):
            edges.append((left, right, cap))
    extra = total_edges - len(edges)
    for _ in range(extra):
        left = rng.randint(1, node_count - 2)
        right = rng.randint(left + 1, node_count - 1)
        edges.append((left, right, cap))
    return edges


def dumbbell_case(half_size, clique_cap, bridge_count, bridge_cap, total_edges, seed):
    rng = random.Random(seed)
    edges = []
    for left in range(1, half_size + 1):
        for right in range(left + 1, half_size + 1):
            edges.append((left, right, clique_cap))
    for left in range(half_size + 1, 2 * half_size + 1):
        for right in range(left + 1, 2 * half_size + 1):
            edges.append((left, right, clique_cap))
    for step in range(bridge_count):
        left = 1 + (step % half_size)
        right = half_size + 1 + (step % half_size)
        edges.append((left, right, bridge_cap))
    extra = total_edges - len(edges)
    for _ in range(extra):
        side = rng.randint(0, 1)
        base = 1 if side == 0 else half_size + 1
        left = rng.randint(base, base + half_size - 2)
        right = rng.randint(left + 1, base + half_size - 1)
        edges.append((left, right, clique_cap))
    return edges


def make_random_case(rng, max_nodes, max_cap, max_extra):
    node_count = rng.randint(2, max_nodes)
    entrance = rng.randint(1, node_count)
    edges = []
    for node in range(2, node_count + 1):
        parent = rng.randint(1, node - 1)
        edges.append((parent, node, rng.randint(1, max_cap)))
    extra = rng.randint(0, max_extra)
    for _ in range(extra):
        left = rng.randint(1, node_count)
        right = rng.randint(1, node_count)
        edges.append((left, right, rng.randint(1, max_cap)))
    if rng.random() < 0.15:
        edges = [(left, right, cap) for left, right, cap in edges]
        rng.shuffle(edges)
    return (node_count, entrance, edges)


def verify_oracle():
    sample_text = (
        "5 5 1\n"
        "1 2 5\n"
        "2 4 6\n"
        "1 3 7\n"
        "3 4 3\n"
        "5 1 10\n"
        "0 0 0\n"
    )
    assert oracle(sample_text) == "8\n"
    assert oracle("2 1 1\n1 2 42\n0 0 0\n") == "42\n"
    assert oracle("3 3 2\n1 2 5\n2 3 5\n3 1 5\n0 0 0\n") == "10\n"
    assert oracle("4 4 1\n1 2 10\n1 2 15\n2 3 3\n3 4 7\n0 0 0\n") == "3\n"


def build_suite():
    verify_oracle()
    suite = Suite(
        "FZ10B",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=750000,
        max_output_bytes=1200,
    )

    sample_text = (
        "5 5 1\n"
        "1 2 5\n"
        "2 4 6\n"
        "1 3 7\n"
        "3 4 3\n"
        "5 1 10\n"
        "0 0 0\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "two_nodes_one_edge", format_case(2, 1, [(1, 2, 1)]))
    suite.add("02_tiny", "two_nodes_s2", format_case(2, 2, [(2, 1, 7)]))
    suite.add("02_tiny", "three_nodes_path", format_case(3, 1, [(1, 2, 5), (2, 3, 2)]))
    suite.add("02_tiny", "three_nodes_triangle", format_case(3, 3, [(1, 2, 4), (2, 3, 6), (3, 1, 3)]))
    suite.add("02_tiny", "self_loop_and_edge", format_case(2, 1, [(1, 1, 100), (1, 2, 9), (2, 2, 50)]))
    suite.add("02_tiny", "disconnected_pair", format_case(2, 1, [(1, 1, 10)]))

    suite.add("03_boundary", "min_edge_cap", format_case(2, 2, [(1, 2, 1)]))
    suite.add("03_boundary", "max_edge_cap", format_case(2, 2, [(1, 2, 1000000)]))
    suite.add("03_boundary", "parallel_edges_two_nodes", format_case(2, 1, [(1, 2, 1000000)] * 5))
    suite.add("03_boundary", "entrance_at_max", format_case(6, 6, [(1, 2, 10), (2, 3, 10), (3, 4, 1), (4, 5, 10), (5, 6, 10)]))
    suite.add("03_boundary", "reversed_endpoints", format_case(4, 4, [(4, 3, 8), (3, 2, 3), (2, 1, 9), (4, 1, 4)]))
    suite.add("03_boundary", "heavy_self_loops", format_case(4, 1, [(1, 1, 1000000), (2, 2, 1000000), (1, 2, 5), (2, 3, 6), (3, 4, 4)]))

    suite.add("04_structured", "cycle_uniform", format_case(12, 1, [(i, i + 1, 17) for i in range(1, 12)] + [(12, 1, 17)]))
    suite.add("04_structured", "star_sorted", format_case(15, 1, [(1, i, i * 10) for i in range(2, 16)]))
    suite.add("04_structured", "star_center_not_s", format_case(15, 15, [(8, i, 100 - i) for i in range(1, 16) if i != 8]))
    suite.add("04_structured", "wheel_alternating", format_case(10, 1, [(1, i, 5 if i % 2 == 0 else 20) for i in range(2, 11)] + [(i, i + 1, 10) for i in range(2, 10)] + [(10, 2, 10)]))
    suite.add("04_structured", "complete_k10_equal", format_case(10, 5, [(i, j, 13) for i in range(1, 11) for j in range(i + 1, 11)]))
    suite.add("04_structured", "bipartite_k44", format_case(8, 1, [(i, j, 10) for i in range(1, 5) for j in range(5, 9)]))
    suite.add("04_structured", "chain_decreasing", format_case(20, 1, [(i, i + 1, 200 - i) for i in range(1, 20)]))
    suite.add("04_structured", "all_parallel_same_pair", format_case(5, 3, [(1, 2, 100)] * 5 + [(2, 3, 100)] * 5 + [(3, 4, 100)] * 5 + [(4, 5, 100)] * 5))

    suite.add("05_adversarial", "dumbbell_small", format_case(12, 1, dumbbell_case(6, 1000, 1, 3, 35, 101)))
    suite.add("05_adversarial", "dumbbell_300_one_bridge", format_case(300, 1, dumbbell_case(150, 1000000, 1, 1, 50000, 102)), expected="1\n")
    suite.add("05_adversarial", "k300_unit_regular", format_case(300, 1, clique_padded(300, 1, 44850, 103)), expected="299\n")
    suite.add("05_adversarial", "k300_equal_50k", format_case(300, 300, clique_padded(300, 1000, 50000, 104)), expected="299000\n")
    suite.add("05_adversarial", "two_bridges_300", format_case(300, 77, dumbbell_case(150, 100000, 7, 13, 50000, 105)), expected="91\n")

    def make_random_block(rng, per_seed):
        return format_cases([make_random_case(rng, 7 if idx % 3 != 0 else 10, 50 if idx % 2 == 0 else 1000000, 14) for idx in range(per_seed)])

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        edge_list_3 = [(1, 2), (2, 3), (1, 3)]
        for mask in range(1, 8):
            edges = []
            for bit, (left, right) in enumerate(edge_list_3):
                if (mask >> bit) & 1:
                    edges.append((left, right, bit + 1))
            items.append((f"n3_m{mask:02d}", format_case(3, 1, edges)))
        edge_list_4 = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
        for mask in (0b000111, 0b001011, 0b010101, 0b011110, 0b101111, 0b111111):
            edges = []
            for bit, (left, right) in enumerate(edge_list_4):
                if (mask >> bit) & 1:
                    edges.append((left, right, 1 + (bit % 3)))
            items.append((f"n4_m{mask:02x}", format_case(4, 2, edges)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_input_edges = clique_padded(300, 1000000, 50000, 808)
    suite.add("08_max_input", "k300_m50k_full_width", format_case(300, 300, max_input_edges), expected="299000000\n")

    max_output_cases = []
    for idx in range(200):
        cap = 1000000 - idx
        entrance = 1 if idx % 2 == 0 else 2
        max_output_cases.append((2, entrance, [(1, 2, cap)]))
    suite.add("09_max_output", "many_max_val_cases", format_cases(max_output_cases))

    format_text = (
        "\n"
        "  5   5   1  \n"
        "1 2 5\n"
        "\n"
        "2 4 6\n"
        "1 3 7\n"
        "3 4 3\n"
        "5 1 10\n"
        "\n"
        "  3   3   2\n"
        "1 2 9\n"
        "2 3 9\n"
        "3 1 9\n"
        "\n"
        "0 0 0\n"
        "\n"
    )
    suite.add("10_format", "blanks_and_spaces", format_text)

    state_cases = [
        (5, 1, [(1, 2, 5), (2, 4, 6), (1, 3, 7), (3, 4, 3), (5, 1, 10)]),
        (5, 1, [(1, 2, 5), (2, 4, 6), (1, 3, 7), (3, 4, 3), (5, 1, 10)]),
        (3, 1, [(1, 2, 1000000), (2, 3, 1000000), (3, 1, 1000000)]),
        (2, 1, [(1, 2, 1)]),
        (6, 3, [(1, 2, 50), (2, 3, 50), (3, 1, 50), (4, 5, 50), (5, 6, 50), (6, 4, 50), (2, 5, 2)]),
        (6, 3, [(1, 2, 50), (2, 3, 50), (3, 1, 50), (4, 5, 50), (5, 6, 50), (6, 4, 50), (2, 5, 2)]),
        (4, 2, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 1, 1)]),
    ]
    suite.add("11_state", "repeated_and_mixed", format_cases(state_cases))

    suite.add("12_numeric", "int64_overflow_50b", format_case(2, 1, [(1, 2, 1000000)] * 50000), expected="50000000000\n")
    suite.add("12_numeric", "int64_three_nodes_25b", format_case(3, 2, [(1, 2, 1000000)] * 25000 + [(2, 3, 1000000)] * 25000), expected="25000000000\n")
    suite.add("12_numeric", "sum_above_int32", format_case(4, 1, [(1, 2, 1000000)] * 1000 + [(2, 3, 1000000)] * 1000 + [(3, 4, 1000000)] * 1000 + [(1, 4, 1000000)] * 1000), expected="2000000000\n")

    long_run_cases = [
        (300, 1, clique_padded(300, 1, 44850, 1301)),
        (300, 150, clique_padded(300, 1, 44850, 1302)),
        (300, 300, clique_padded(300, 1000000, 50000, 1303)),
        (300, 2, dumbbell_case(150, 1000000, 3, 100, 50000, 1304)),
        (300, 299, dumbbell_case(150, 500000, 1, 7, 50000, 1305)),
    ]
    suite.add("13_long_run", "five_k300_cases", format_cases(long_run_cases), expected="299\n299\n299000000\n300\n7\n")

    extreme_edges = [(left, right, 1000000) for left in range(1, 301) for right in range(left + 1, 301)]
    rng_ext = random.Random(1400)
    while len(extreme_edges) < 50000:
        left = rng_ext.randint(1, 298)
        right = rng_ext.randint(left + 1, 299)
        extreme_edges.append((left, right, 1000000))
    suite.add("14_extreme", "max_n_m_s_k", format_case(300, 300, extreme_edges), expected="299000000\n")

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "5 5 1\n1 2 5\n2 4 6\n1 3 7\n3 4 3\n5 1 10\n0 0 0",
        expected="8\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_and_tabs_and_zeros",
        "005\t005\t001  \r\n01\t02\t0005\r\n\r\n2 4 6\t\r\n1 3 7\r\n3 4 3\r\n5 1 10\r\n000 000 000\r\n",
        expected="8\n",
        raw=True,
    )

    chain_edges = [(idx, idx + 1, 10 + (idx % 7)) for idx in range(1, 300)]
    suite.add("16_recursion", "chain_300", format_case(300, 1, chain_edges), expected="10\n")

    mem_edges = dumbbell_case(150, 999999, 5, 19, 50000, 1700)
    suite.add("17_memory", "max_adj_300x300", format_case(300, 300, mem_edges), expected="95\n")

    suite.skip(
        "18_precision",
        "Statement uses only integer road capacities K <= 1000000 and integer flow counts with no floating point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "Museum identifiers are dense integers 1..N with N <= 300 stored in flat fixed arrays without hashing or hash containers.",
    )

    trap_min_deg = dumbbell_case(6, 100, 1, 1, 31, 2001)
    suite.add("20_heuristic_trap", "min_degree_wrong", format_case(12, 1, trap_min_deg))
    trap_min_edge = [(idx, idx + 1, 1) for idx in range(1, 10)] + [(10, 1, 1)]
    suite.add("20_heuristic_trap", "min_edge_wrong", format_case(10, 1, trap_min_edge))
    trap_local_s = dumbbell_case(5, 1000, 1, 1, 21, 2003)
    suite.add("20_heuristic_trap", "local_s_clique", format_case(10, 3, trap_local_s))
    trap_two_bridge = dumbbell_case(5, 10, 2, 2, 22, 2004)
    suite.add("20_heuristic_trap", "two_bridge_sum", format_case(10, 1, trap_two_bridge))
    trap_non_adj = [(1, 2, 99), (3, 4, 99), (1, 3, 1), (1, 4, 1), (2, 3, 1)]
    suite.add("20_heuristic_trap", "heavy_pair_split", format_case(4, 1, trap_non_adj))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
