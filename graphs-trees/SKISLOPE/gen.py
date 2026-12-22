#!/usr/bin/env python3
from math import gcd
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
while str(ROOT) != "/" and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """2
4 5
1 4 30 60
1 2 50 40
1 3 60 20
2 4 60 50
3 4 50 50
3 3
1 2 50 40
1 3 40 20
2 3 20 30
"""

MAX_INPUT_BYTES = 20 * (11 + 20000 * 18) + 3
MAX_OUTPUT_BYTES = 20 * 8


def unit_effort_for_speed(max_speed):
    if max_speed >= 60:
        return 10
    return 70 - max_speed


def format_ratio_ceil(num, den):
    if den == 0:
        return "0.0000"
    scaled = (num * 10000 + den - 1) // den
    return f"{scaled // 10000}.{scaled % 10000:04d}"


def dinkelbach_case(node_count, edges):
    if node_count <= 1 or not edges:
        return "0.0000"
    adj = [[] for _ in range(node_count + 1)]
    in_degree = [0] * (node_count + 1)
    is_ascending = True
    for top_flat, bottom_flat, max_speed, length in edges:
        unit_cost = unit_effort_for_speed(max_speed)
        adj[top_flat].append((bottom_flat, unit_cost * length, length))
        if top_flat >= bottom_flat:
            is_ascending = False
        in_degree[bottom_flat] += 1
    if is_ascending:
        order = list(range(1, node_count + 1))
    else:
        order = [node for node in range(1, node_count + 1) if in_degree[node] == 0]
        read_idx = 0
        while read_idx < len(order):
            curr = order[read_idx]
            read_idx += 1
            for nxt, _, _ in adj[curr]:
                in_degree[nxt] -= 1
                if in_degree[nxt] == 0:
                    order.append(nxt)
    inf = 1 << 120
    best_e = [0] * (node_count + 1)
    best_d = [0] * (node_count + 1)
    seen = [False] * (node_count + 1)
    seen[1] = True
    for curr in order:
        if not seen[curr]:
            continue
        for nxt, edge_e, edge_d in adj[curr]:
            if not seen[nxt]:
                seen[nxt] = True
                best_e[nxt] = best_e[curr] + edge_e
                best_d[nxt] = best_d[curr] + edge_d
    if not seen[node_count]:
        return "0.0000"
    num = best_e[node_count]
    den = best_d[node_count]
    if den == 0:
        return "0.0000"
    common = gcd(num, den)
    num //= common
    den //= common
    dist = [inf] * (node_count + 1)
    path_e = [0] * (node_count + 1)
    path_d = [0] * (node_count + 1)
    while True:
        for node in range(1, node_count + 1):
            dist[node] = inf
        dist[1] = 0
        path_e[1] = 0
        path_d[1] = 0
        for curr in order:
            curr_dist = dist[curr]
            if curr_dist == inf:
                continue
            curr_e = path_e[curr]
            curr_d = path_d[curr]
            for nxt, edge_e, edge_d in adj[curr]:
                cand_dist = curr_dist + edge_e * den - edge_d * num
                if cand_dist < dist[nxt]:
                    dist[nxt] = cand_dist
                    path_e[nxt] = curr_e + edge_e
                    path_d[nxt] = curr_d + edge_d
        if dist[node_count] >= 0:
            break
        new_num = path_e[node_count]
        new_den = path_d[node_count]
        common = gcd(new_num, new_den)
        num = new_num // common
        den = new_den // common
    return format_ratio_ceil(num, den)


def brute_force_case(node_count, edges):
    adj = [[] for _ in range(node_count + 1)]
    for top_flat, bottom_flat, max_speed, length in edges:
        unit_cost = unit_effort_for_speed(max_speed)
        adj[top_flat].append((bottom_flat, unit_cost * length, length))
    best_num = None
    best_den = None
    stack = [(1, 0, 0)]
    while stack:
        node, total_e, total_d = stack.pop()
        if node == node_count:
            if total_d > 0:
                if best_num is None or total_e * best_den < best_num * total_d:
                    best_num = total_e
                    best_den = total_d
            continue
        for nxt, edge_e, edge_d in adj[node]:
            stack.append((nxt, total_e + edge_e, total_d + edge_d))
    if best_num is None:
        return "0.0000"
    return format_ratio_ceil(best_num, best_den)


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    results = []
    for _ in range(case_count):
        node_count = int(tokens[pos])
        edge_count = int(tokens[pos + 1])
        pos += 2
        edges = []
        for _ in range(edge_count):
            top_flat = int(tokens[pos])
            bottom_flat = int(tokens[pos + 1])
            max_speed = int(tokens[pos + 2])
            length = int(tokens[pos + 3])
            pos += 4
            edges.append((top_flat, bottom_flat, max_speed, length))
        results.append(dinkelbach_case(node_count, edges))
    return "\n".join(results) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for node_count, edges in cases:
        lines.append(f"{node_count} {len(edges)}")
        for top_flat, bottom_flat, max_speed, length in edges:
            lines.append(f"{top_flat} {bottom_flat} {max_speed} {length}")
    return "\n".join(lines) + "\n"


def build_max_byte_case(case_seed):
    node_count = 1000
    target_edges = 20000
    edges = [(1, 100, 100, 1000)]
    for node in range(100, 999):
        edges.append((node, node + 1, 100 if (node + case_seed) % 2 == 0 else 0, 1000))
    for gap in range(2, 40):
        for start in range(100, 1001 - gap):
            if len(edges) >= target_edges:
                break
            speed = 100 - ((start + gap + case_seed) % 101)
            length = 1000 - ((start * 3 + gap + case_seed) % 100)
            edges.append((start, start + gap, speed, length))
        if len(edges) >= target_edges:
            break
    return (node_count, edges)


def build_long_run_case(case_seed):
    node_count = 1000
    target_edges = 20000
    edges = []
    for node in range(1, 1000):
        speed = 0 if node < 995 else 60
        edges.append((node, node + 1, speed, 1000))
    step = 2
    while len(edges) < target_edges:
        for start in range(1, 1000 - step):
            if len(edges) >= target_edges:
                break
            if start < 500 and start + step < 999:
                edges.append((start, start + step, case_seed % 15, 1000 - (start + case_seed) % 200))
            else:
                edges.append((start, start + step, (case_seed * 3 + start) % 10, 999))
        step += 1
    return (node_count, edges)


def build_random_block(rng, per_seed):
    cases = []
    total_edges = 0
    while len(cases) < 10 or (total_edges < per_seed and len(cases) < 20):
        node_count = rng.randint(2, 30)
        edges = []
        for node in range(1, node_count):
            nxt = rng.randint(node + 1, node_count)
            edges.append((node, nxt, rng.randint(0, 100), rng.randint(1, 1000)))
        extra = rng.randint(0, max(10, min(80, node_count * 4)))
        for _ in range(extra):
            top_flat = rng.randint(1, node_count - 1)
            bottom_flat = rng.randint(top_flat + 1, node_count)
            edges.append((top_flat, bottom_flat, rng.randint(0, 100), rng.randint(1, 1000)))
        cases.append((node_count, edges))
        total_edges += len(edges)
    return format_cases(cases)


def make_exhaustive():
    items = []
    base_subsets = [
        [(1, 3)],
        [(1, 2), (2, 3)],
        [(1, 3), (1, 2)],
        [(1, 3), (2, 3)],
        [(1, 2), (2, 3), (1, 3)],
    ]
    speeds = [0, 40, 60, 100]
    lengths = [1, 7]
    batch = []
    batch_idx = 0
    for topology in base_subsets:
        for spd_a in speeds:
            for len_a in lengths:
                edges = []
                for idx, (top_flat, bottom_flat) in enumerate(topology):
                    spd = spd_a if idx == 0 else speeds[(spd_a + idx) % len(speeds)]
                    length = len_a if idx == 0 else lengths[(len_a + idx) % len(lengths)]
                    edges.append((top_flat, bottom_flat, spd, length))
                batch.append((3, edges))
                if len(batch) == 20:
                    items.append((f"n3_b{batch_idx:02d}", format_cases(batch)))
                    batch = []
                    batch_idx += 1
    if batch:
        items.append((f"n3_b{batch_idx:02d}", format_cases(batch)))
    return items


def check_oracle_asserts():
    for s_max in range(101):
        brute_min = min(70 - s if s <= 60 else s - 50 for s in range(s_max + 1))
        assert unit_effort_for_speed(s_max) == brute_min
    assert oracle(SAMPLE_INPUT) == "14.4445\n30.0000\n"
    assert format_ratio_ceil(1000001, 100000) == "10.0001"
    assert format_ratio_ceil(1000000, 100000) == "10.0000"
    rng = random.Random(42)
    for _ in range(25):
        node_count = rng.randint(2, 6)
        edges = [(node, rng.randint(node + 1, node_count), rng.randint(0, 100), rng.randint(1, 100)) for node in range(1, node_count)]
        for _ in range(rng.randint(1, 6)):
            top_flat = rng.randint(1, node_count - 1)
            bottom_flat = rng.randint(top_flat + 1, node_count)
            edges.append((top_flat, bottom_flat, rng.randint(0, 100), rng.randint(1, 100)))
        assert dinkelbach_case(node_count, edges) == brute_force_case(node_count, edges)


def build_suite():
    check_oracle_asserts()
    suite = Suite(
        "SKISLOPE",
        oracle,
        ROOT / "graphs-trees" / "SKISLOPE",
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_n2_s60", format_cases([(2, [(1, 2, 60, 1)])]))
    suite.add("02_tiny", "min_n2_s0", format_cases([(2, [(1, 2, 0, 1)])]))
    suite.add("02_tiny", "min_n2_s100", format_cases([(2, [(1, 2, 100, 1000)])]))
    suite.add("02_tiny", "two_edges_chain", format_cases([(3, [(1, 2, 50, 1), (2, 3, 60, 1)])]))

    suite.add("03_boundary", "speed_kink", format_cases([
        (2, [(1, 2, 59, 100)]),
        (2, [(1, 2, 60, 100)]),
        (2, [(1, 2, 61, 100)]),
        (2, [(1, 2, 62, 100)]),
        (2, [(1, 2, 0, 1000)]),
        (2, [(1, 2, 100, 1000)]),
    ]))
    suite.add("03_boundary", "parallel_boundaries", format_cases([
        (2, [(1, 2, spd, 1000) for spd in (0, 1, 59, 60, 61, 100)]),
        (2, [(1, 2, spd, 1) for spd in (0, 30, 60, 90)]),
    ]))
    suite.add("03_boundary", "exact_integers", format_cases([
        (2, [(1, 2, 60, 1000)]),
        (2, [(1, 2, 50, 1000)]),
        (2, [(1, 2, 40, 1000)]),
        (2, [(1, 2, 0, 1000)]),
        (3, [(1, 2, 50, 100), (2, 3, 60, 100)]),
    ]))
    suite.add("03_boundary", "max_n_chain", format_cases([
        (1000, [(node, node + 1, node % 101, 1 + (node * 7) % 1000) for node in range(1, 1000)]),
    ]))

    suite.add("04_structured", "parallel_50", format_cases([
        (2, [(1, 2, (idx * 7) % 101, 1 + idx * 19) for idx in range(50)]),
    ]))
    suite.add("04_structured", "all_equal_speed", format_cases([
        (10, [(node, node + 1, 45, node * 10) for node in range(1, 10)] + [(1, 10, 45, 5)]),
    ]))
    suite.add("04_structured", "all_high_speed", format_cases([
        (12, [(node, node + 1, 100, 100) for node in range(1, 12)] + [(1, 6, 85, 50), (6, 12, 95, 50)]),
    ]))
    diamond_edges = []
    for layer in range(1, 10):
        left = layer * 2
        right = left + 1
        prev_l = 1 if layer == 1 else (layer - 1) * 2
        prev_r = 1 if layer == 1 else prev_l + 1
        diamond_edges.append((prev_l, left, 30 + layer, 200))
        diamond_edges.append((prev_l, right, 60, 50))
        if prev_r != prev_l:
            diamond_edges.append((prev_r, left, 60, 50))
            diamond_edges.append((prev_r, right, 30 + layer, 200))
    diamond_edges.append((18, 20, 60, 100))
    diamond_edges.append((19, 20, 10, 100))
    suite.add("04_structured", "diamond_layers", format_cases([(20, diamond_edges)]))
    suite.add("04_structured", "shuffled_order", format_cases([
        (20, list(reversed([(node, node + 1, 20 + node, 100 + node) for node in range(1, 20)]))),
    ]))

    suite.add("05_adversarial", "near_tie_ceil", format_cases([
        (1000, [(node, node + 1, 60, 1000) for node in range(1, 999)] + [(999, 1000, 59, 1)]),
        (1000, [(node, node + 1, 60, 1000) for node in range(1, 999)] + [(999, 1000, 0, 1)]),
    ]))
    unreachable = [(1, 100, 20, 100), (100, 200, 25, 100)]
    for node in range(2, 99):
        unreachable.append((node, node + 1, 60, 1000))
    for node in range(101, 199):
        unreachable.append((node, node + 1, 60, 1000))
    suite.add("05_adversarial", "unreachable_cheap", format_cases([(200, unreachable)]))
    suite.add("05_adversarial", "dead_end_traps", format_cases([
        (10, [(1, 2, 60, 1000), (2, 3, 60, 1000), (3, 4, 60, 1000), (1, 5, 10, 10), (5, 10, 15, 20), (4, 9, 60, 1000)]),
    ]))
    dense_edges = [(node, node + 1, (node * 13) % 70, 500 + (node % 500)) for node in range(1, 200)]
    for step in range(2, 16):
        for node in range(1, 200 - step):
            dense_edges.append((node, node + step, (node + step * 5) % 101, 300 + (node * step) % 700))
    suite.add("05_adversarial", "dense_competing", format_cases([(200, dense_edges)]))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    max_input_cases = [build_max_byte_case(seed) for seed in range(20)]
    suite.add("08_max_input", "t20_n1000_r20000", format_cases(max_input_cases))

    max_out_cases = [
        (2, [(1, 2, (idx * 5) % 61, 100 + idx * 7)]) for idx in range(20)
    ]
    suite.add("09_max_output", "t20_lines", format_cases(max_out_cases))

    fmt_text = (
        "\n\n   2   \n\n"
        "  4   5  \n"
        " 1 4   30   60 \n"
        "\n"
        "1\t2\t50\t40\n"
        "1 3 60 20\n"
        "2 4 60 50\n"
        "3 4 50 50\n\n"
        "  3 3\n"
        "1 2 50 40\n"
        "1 3 40 20\n"
        "2 3 20 30\n\n"
    )
    suite.add("10_format", "blank_spaces_tabs", fmt_text)

    state_cases = [
        (4, [(1, 2, 60, 100), (2, 4, 60, 100), (1, 3, 0, 1), (3, 4, 0, 1)]),
        (4, [(1, 2, 60, 100), (2, 4, 60, 100), (1, 3, 0, 1), (3, 4, 0, 1)]),
        (2, [(1, 2, 0, 1000)]),
        (2, [(1, 2, 0, 1000)]),
        (2, [(1, 2, 40, 1000)]),
        (5, [(1, 2, 100, 50), (2, 5, 100, 50), (1, 3, 10, 10), (3, 4, 10, 10), (4, 5, 10, 10)]),
        (2, [(1, 2, 55, 123)]),
    ]
    suite.add("11_state", "repeated_mixed", format_cases(state_cases))

    suite.add("12_numeric", "max_sums_and_edges", format_cases([
        (1000, [(node, node + 1, 0, 1000) for node in range(1, 1000)]),
        (1000, [(node, node + 1, 60, 1000) for node in range(1, 1000)]),
        (1000, [(node, node + 1, 100, 1000) for node in range(1, 1000)]),
        (1000, [(node, node + 1, 0, 1000) for node in range(1, 999)] + [(999, 1000, 1, 1000)]),
        (1000, [(node, node + 1, 60, 1000) for node in range(1, 999)] + [(999, 1000, 59, 1000)]),
        (1000, [(node, node + 1, 60, 1000) for node in range(1, 999)] + [(999, 1000, 59, 1)]),
    ]))

    long_run_cases = [build_long_run_case(seed) for seed in range(20)]
    suite.add("13_long_run", "t20_hard_bsearch", format_cases(long_run_cases))

    extreme_cases = []
    for seed in range(20):
        edges = [(node, node + 1, 100 if (node + seed) % 3 else 0, 1000) for node in range(1, 1000)]
        step = 2
        while len(edges) < 20000:
            for start in range(1, 1000 - step):
                if len(edges) >= 20000:
                    break
                speed = 100 if (start + seed + step) % 2 == 0 else (start + step) % 60
                edges.append((start, start + step, speed, 1000))
            step += 1
        extreme_cases.append((1000, edges))
    suite.add("14_extreme", "combined_max", format_cases(extreme_cases))

    env_no_nl = SAMPLE_INPUT.rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle(SAMPLE_INPUT), raw=True)
    env_crlf = (
        "002\r\n"
        "\r\n"
        "004\t005\r\n"
        "01 04 030 060  \r\n"
        "1\t2\t50\t40\r\n"
        "1 3 60 20\r\n"
        "2 4 60 50\r\n"
        "3 4 50 50\r\n"
        "   \r\n"
        "3 3\r\n"
        "1 2 50 40\r\n"
        "1 3 40 20\r\n"
        "2 3 20 30"
    )
    suite.add("15_envelope", "crlf_leading_zeros", env_crlf, expected=oracle(SAMPLE_INPUT), raw=True)
    huge_line_cases = [
        (30, [(node, node + 1, (node * 3 + seed) % 101, 50 + node * 10) for node in range(1, 30)])
        for seed in range(5)
    ]
    huge_tokens = format_cases(huge_line_cases).split()
    huge_line = " ".join(huge_tokens) + "\n"
    suite.add("15_envelope", "single_line_input", huge_line)

    suite.add("16_recursion", "deep_chain_1000", format_cases([
        (1000, [(node, node + 1, (node * 17) % 101, 1 + (node * 31) % 1000) for node in range(1, 1000)]),
        (1000, list(reversed([(node, node + 1, (node * 11) % 61, 1000) for node in range(1, 1000)]))),
    ]))

    mem_cases = []
    for seed in range(20):
        edges = [(node, node + 1, (node + seed) % 101, 1000) for node in range(1, 1000)]
        for extra in range(19001):
            top_flat = 1 + (extra % 990)
            bottom_flat = top_flat + 1 + ((extra // 990 + seed) % (1000 - top_flat))
            edges.append((top_flat, bottom_flat, (extra + seed) % 101, 1 + extra % 1000))
        mem_cases.append((1000, edges))
    suite.add("17_memory", "t20_max_edges", format_cases(mem_cases))

    suite.add("18_precision", "rounding_edges", format_cases([
        (3, [(1, 2, 55, 1000), (2, 3, 55, 1000)]),
        (3, [(1, 2, 55, 1000), (2, 3, 54, 1)]),
        (3, [(1, 2, 55, 999), (2, 3, 54, 1)]),
        (3, [(1, 2, 60, 1000), (2, 3, 59, 10)]),
        (3, [(1, 2, 60, 999), (2, 3, 50, 1)]),
        (4, [(1, 2, 40, 3), (2, 4, 60, 6), (1, 3, 50, 7), (3, 4, 30, 2)]),
        (1000, [(node, node + 1, 60, 1000) for node in range(1, 501)] + [(node, node + 1, 59, 1) for node in range(501, 1000)]),
        (3, [(1, 2, 60, 100), (2, 3, 50, 100)]),
        (3, [(1, 2, 60, 1000), (2, 3, 59, 5)]),
    ]))

    suite.skip(
        "19_collision",
        "flats are consecutive integers 1..N indexed directly in flat arrays; no hash table or string keys appear in the statement",
    )

    suite.add("20_heuristic_trap", "greedy_traps", format_cases([
        (4, [(1, 2, 60, 1), (2, 4, 0, 1000), (1, 3, 50, 1), (3, 4, 60, 1000)]),
        (3, [(1, 3, 0, 10), (1, 2, 60, 500), (2, 3, 60, 500)]),
        (2, [(1, 2, 100, 500)]),
        (4, [(1, 2, 20, 20), (2, 4, 20, 0), (1, 3, 55, 50), (3, 4, 55, 50)]),
        (4, [(1, 4, 30, 50), (1, 2, 60, 50), (2, 3, 60, 50), (3, 4, 50, 50)]),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
