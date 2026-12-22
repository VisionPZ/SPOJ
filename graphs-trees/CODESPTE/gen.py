#!/usr/bin/env python3
from __future__ import annotations

import math
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 1000000007
MAX_T = 20
MAX_N = 10000
MAX_INPUT_BYTES = 1977723
MAX_OUTPUT_BYTES = 200
FACT = [1] * (MAX_N + 1)
for idx in range(1, MAX_N + 1):
    FACT[idx] = (FACT[idx - 1] * idx) % MOD

SAMPLE_INPUT = """2
3
0 1
1 2
5
0 1
1 2
2 3
2 4
"""


def held_karp_oracle(node_count: int, edges: list[tuple[int, int]]) -> int:
    if node_count <= 2:
        return 1
    adj = [[] for _ in range(node_count)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    square_mask = [0] * node_count
    for u in range(node_count):
        for v in adj[u]:
            square_mask[u] |= 1 << v
            for w in adj[v]:
                if w != u:
                    square_mask[u] |= 1 << w
    full_mask = (1 << node_count) - 1
    dp = [[0] * node_count for _ in range(1 << node_count)]
    dp[1][0] = 1
    for mask in range(1, full_mask + 1):
        if not (mask & 1):
            continue
        row = dp[mask]
        for u in range(node_count):
            ways = row[u]
            if not ways:
                continue
            cand = square_mask[u] & ~mask
            while cand:
                lsb = cand & -cand
                v = lsb.bit_length() - 1
                dp[mask | lsb][v] += ways
                cand ^= lsb
    total = 0
    for u in range(1, node_count):
        if square_mask[u] & 1:
            total += dp[full_mask][u]
    return total % MOD


def bfs_farthest(start: int, adj: list[list[int]]) -> tuple[int, list[int]]:
    node_count = len(adj)
    parent = [-1] * node_count
    dist = [-1] * node_count
    dist[start] = 0
    queue = deque([start])
    farthest = start
    while queue:
        u = queue.popleft()
        if dist[u] > dist[farthest]:
            farthest = u
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                parent[v] = u
                queue.append(v)
    return farthest, parent


def diameter_caterpillar_oracle(node_count: int, edges: list[tuple[int, int]]) -> int:
    if node_count <= 2:
        return 1
    adj = [[] for _ in range(node_count)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    end_a, _ = bfs_farthest(0, adj)
    end_b, parent = bfs_farthest(end_a, adj)
    diameter_path = []
    cur = end_b
    while cur != -1:
        diameter_path.append(cur)
        cur = parent[cur]
    spine = diameter_path[1:-1]
    if len(spine) == 1:
        return FACT[node_count - 1]
    spine_set = set(spine)
    for node in range(node_count):
        if node in spine_set:
            continue
        if len(adj[node]) != 1 or adj[node][0] not in spine_set:
            return 0
    ways = 2
    for node in spine:
        leaf_neighbors = sum(1 for nbr in adj[node] if nbr not in spine_set)
        ways = (ways * FACT[leaf_neighbors]) % MOD
    return ways


def solve_tree(node_count: int, edges: list[tuple[int, int]]) -> int:
    if node_count <= 12:
        return held_karp_oracle(node_count, edges)
    return diameter_caterpillar_oracle(node_count, edges)


def oracle(text: str) -> str:
    tokens = [int(tok) for tok in text.split()]
    pos = 0
    case_count = tokens[pos]
    pos += 1
    out_lines = []
    for _ in range(case_count):
        node_count = tokens[pos]
        pos += 1
        edges = []
        for _ in range(node_count - 1):
            u = tokens[pos]
            v = tokens[pos + 1]
            pos += 2
            edges.append((u, v))
        out_lines.append(str(solve_tree(node_count, edges)))
    return "\n".join(out_lines) + "\n"


def format_cases(cases: list[tuple[int, list[tuple[int, int]]]],
                 sep: str = "\n",
                 eol: str = "\n",
                 leading: str = "",
                 trailing: str = "",
                 edge_sep: str = " ") -> str:
    parts = [leading, str(len(cases)), eol]
    for node_count, edges in cases:
        parts.append(str(node_count))
        parts.append(eol)
        for u, v in edges:
            parts.append(f"{u}{edge_sep}{v}{eol}")
        if sep and sep != eol:
            parts.append(sep)
    text = "".join(parts) + trailing
    return text


def relabel_case(node_count: int, edges: list[tuple[int, int]],
                 perm: list[int], rng: random.Random | None = None) -> tuple[int, list[tuple[int, int]]]:
    out_edges = []
    for u, v in edges:
        a, b = perm[u], perm[v]
        if rng is not None and rng.random() < 0.5:
            a, b = b, a
        out_edges.append((a, b))
    if rng is not None:
        rng.shuffle(out_edges)
    return node_count, out_edges


def make_path(node_count: int) -> tuple[int, list[tuple[int, int]]]:
    return node_count, [(i, i + 1) for i in range(node_count - 1)]


def make_star(node_count: int, center: int = 0) -> tuple[int, list[tuple[int, int]]]:
    edges = []
    for v in range(node_count):
        if v != center:
            edges.append((center, v))
    return node_count, edges


def make_caterpillar(leaves_per_spine: list[int]) -> tuple[int, list[tuple[int, int]]]:
    spine_len = len(leaves_per_spine)
    edges = [(i, i + 1) for i in range(spine_len - 1)]
    next_node = spine_len
    for spine_idx, leaf_count in enumerate(leaves_per_spine):
        for _ in range(leaf_count):
            edges.append((spine_idx, next_node))
            next_node += 1
    return next_node, edges


def make_spider(leg_lengths: list[int]) -> tuple[int, list[tuple[int, int]]]:
    edges = []
    next_node = 1
    for length in leg_lengths:
        prev = 0
        for _ in range(length):
            edges.append((prev, next_node))
            prev = next_node
            next_node += 1
    return next_node, edges


def make_binary_tree(node_count: int) -> tuple[int, list[tuple[int, int]]]:
    return node_count, [((i - 1) // 2, i) for i in range(1, node_count)]


def make_high_byte_caterpillar(leaf_counts: list[int]) -> tuple[int, list[tuple[int, int]]]:
    node_count, edges = make_caterpillar(leaf_counts)
    assert node_count == MAX_N
    perm = [0] * node_count
    small_ids = list(range(0, 1000))
    big_ids = list(range(1000, node_count))
    used_small = 0
    for idx in range(node_count):
        if idx >= node_count - 1000:
            perm[idx] = small_ids[used_small]
            used_small += 1
        else:
            perm[idx] = big_ids[idx]
    return relabel_case(node_count, edges, perm)


def make_high_byte_star(center: int = 9999) -> tuple[int, list[tuple[int, int]]]:
    return make_star(MAX_N, center=center)


def make_random_tree(node_count: int, rng: random.Random) -> tuple[int, list[tuple[int, int]]]:
    edges = []
    for v in range(1, node_count):
        u = rng.randrange(0, v)
        edges.append((u, v))
    perm = list(range(node_count))
    rng.shuffle(perm)
    return relabel_case(node_count, edges, perm, rng)


def make_random_caterpillar(target_n: int, rng: random.Random) -> tuple[int, list[tuple[int, int]]]:
    if target_n <= 2:
        return make_path(target_n)
    spine_len = rng.randint(1, target_n - 2)
    leaves = [0] * spine_len
    if spine_len == 1:
        leaves[0] = target_n - 1
    else:
        leaves[0] = 1
        leaves[-1] = 1
        rem = target_n - spine_len - 2
        for _ in range(rem):
            leaves[rng.randrange(spine_len)] += 1
    node_count, edges = make_caterpillar(leaves)
    perm = list(range(node_count))
    rng.shuffle(perm)
    return relabel_case(node_count, edges, perm, rng)


def make_random_seed_block(rng: random.Random, per_seed: int) -> str:
    cases = []
    total_items = 0
    while len(cases) < MAX_T and total_items < per_seed:
        kind = rng.randrange(4)
        if kind == 0:
            n = rng.randint(1, 10)
            cases.append(make_random_tree(n, rng))
        elif kind == 1:
            n = rng.randint(3, 12)
            cases.append(make_random_caterpillar(n, rng))
        elif kind == 2:
            n = rng.randint(13, 40)
            cases.append(make_random_caterpillar(n, rng))
        else:
            n = rng.randint(13, 35)
            cases.append(make_random_tree(n, rng))
        total_items += n
    if not cases:
        cases.append(make_path(3))
    return format_cases(cases)


def verify_oracle_constants() -> None:
    assert oracle(SAMPLE_INPUT) == "2\n4\n"
    assert held_karp_oracle(1, []) == 1
    assert held_karp_oracle(2, [(0, 1)]) == 1
    assert held_karp_oracle(*make_star(4)) == 6
    assert held_karp_oracle(*make_star(5)) == 24
    assert held_karp_oracle(*make_spider([2, 2, 2])) == 0
    assert held_karp_oracle(*make_caterpillar([1, 2, 1])) == 4
    assert held_karp_oracle(*make_caterpillar([2, 0, 2])) == 8
    assert diameter_caterpillar_oracle(*make_star(4)) == 6
    assert diameter_caterpillar_oracle(*make_star(5)) == 24
    assert diameter_caterpillar_oracle(*make_spider([2, 2, 2])) == 0
    assert diameter_caterpillar_oracle(*make_caterpillar([1, 2, 1])) == 4
    assert diameter_caterpillar_oracle(*make_caterpillar([2, 0, 2])) == 8
    rng = random.Random(20261222)
    for _ in range(100):
        n = rng.randint(3, 10)
        t = make_random_tree(n, rng)
        assert held_karp_oracle(*t) == diameter_caterpillar_oracle(*t)


def main() -> None:
    verify_oracle_constants()
    suite = Suite(
        "CODESPTE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_single", format_cases([(1, [])]))
    suite.add("02_tiny", "n2_edge", format_cases([(2, [(0, 1)])]))
    suite.add("02_tiny", "n3_and_n4", format_cases([
        make_path(3),
        make_star(4, center=0),
        make_star(4, center=3),
        make_path(4),
    ]))

    suite.add("03_boundary", "t1_max_n_path", format_cases([make_path(MAX_N)]))
    suite.add("03_boundary", "t1_max_n_star", format_cases([make_star(MAX_N, center=0)]))
    suite.add("03_boundary", "t1_max_n_star_high", format_cases([make_star(MAX_N, center=MAX_N - 1)]))
    suite.add("03_boundary", "t20_min_n", format_cases([(1, []) if i % 2 == 0 else (2, [(0, 1)]) for i in range(MAX_T)]))
    suite.add("03_boundary", "t1_max_double_star", format_cases([make_caterpillar([4999, 4999])]))

    suite.add("04_structured", "paths_and_stars", format_cases([
        make_path(5),
        make_path(12),
        make_path(100),
        make_star(6, center=2),
        make_star(12, center=11),
        make_star(500, center=0),
    ]))
    suite.add("04_structured", "combs_and_alternating", format_cases([
        make_caterpillar([1] * 6),
        make_caterpillar([2, 0, 2, 0, 2]),
        make_caterpillar([1, 0, 0, 0, 1]),
        make_caterpillar([3, 3]),
        make_caterpillar([1, 2, 3, 2, 1]),
        make_caterpillar([1, 0] * 100 + [1]),
        make_caterpillar([1] * 5000),
    ]))
    perm_rev = list(range(MAX_N - 1, -1, -1))
    suite.add("04_structured", "reversed_labels", format_cases([
        relabel_case(*make_path(MAX_N), perm_rev),
        relabel_case(*make_caterpillar([2500, 0, 2500, 0, 4995]), perm_rev),
    ]))

    suite.add("05_adversarial", "non_caterpillars", format_cases([
        make_spider([2, 2, 2]),
        make_spider([2, 2, 2, 2]),
        make_spider([3, 3, 3]),
        make_spider([2, 2, 5]),
        make_spider([3333, 3333, 3333]),
        make_binary_tree(7),
        make_binary_tree(15),
        make_binary_tree(MAX_N),
    ]))
    almost_cat_edges = [(i, i + 1) for i in range(9997)] + [(4998, 9998), (9998, 9999)]
    suite.add("05_adversarial", "almost_caterpillar_branch", format_cases([
        (MAX_N, almost_cat_edges),
        make_caterpillar([1] + [0] * 9996 + [1]),
        make_caterpillar([9997, 1]),
    ]))

    suite.random_cases(make_random_seed_block, seeds=32, per_seed=200)

    exhaustive_cases = []
    exhaustive_cases.append((1, []))
    exhaustive_cases.append((2, [(0, 1)]))
    exhaustive_cases.append(make_path(3))
    exhaustive_cases.append(make_path(4))
    exhaustive_cases.append(make_star(4))
    exhaustive_cases.append(make_path(5))
    exhaustive_cases.append(make_caterpillar([2, 1]))
    exhaustive_cases.append(make_star(5))
    exhaustive_cases.append(make_path(6))
    exhaustive_cases.append(make_caterpillar([2, 0, 1]))
    exhaustive_cases.append(make_caterpillar([1, 2, 1]))
    exhaustive_cases.append(make_caterpillar([2, 2]))
    exhaustive_cases.append(make_caterpillar([3, 1]))
    exhaustive_cases.append(make_star(6))
    exhaustive_cases.append(make_caterpillar([1, 1, 1]))
    exhaustive_cases.append(make_caterpillar([1, 0, 0, 1]))
    exhaustive_cases.append(make_caterpillar([2, 1, 1]))
    exhaustive_cases.append(make_spider([2, 2, 2]))
    exhaustive_cases.append(make_caterpillar([3, 2]))
    exhaustive_cases.append(make_caterpillar([1, 3, 1]))
    suite.add("07_exhaustive", "all_small_topologies_n1_to_7", format_cases(exhaustive_cases))

    cat_enum = []
    for k in (2, 3):
        if k == 2:
            for d0 in range(1, 5):
                for d1 in range(1, 5):
                    cat_enum.append(make_caterpillar([d0, d1]))
        else:
            for d0 in range(1, 3):
                for d1 in range(0, 3):
                    for d2 in range(1, 3):
                        cat_enum.append(make_caterpillar([d0, d1, d2]))
    suite.add("07_exhaustive", "caterpillar_grid_k2_k3", format_cases(cat_enum[:20]))
    suite.add("07_exhaustive", "caterpillar_grid_k2_k3_tail", format_cases(cat_enum[20:]))

    max_in_cases = []
    for i in range(MAX_T):
        if i % 2 == 0:
            leaf_counts = [1] + [0] * 8998 + [999]
            max_in_cases.append(make_high_byte_caterpillar(leaf_counts))
        else:
            max_in_cases.append(make_high_byte_star(center=9999 - (i // 2)))
    suite.add("08_max_input", "t20_n10000_four_digit", format_cases(max_in_cases))

    max_out_cases = []
    n_candidate = 10000
    while len(max_out_cases) < MAX_T:
        if FACT[n_candidate - 1] >= 100000000:
            max_out_cases.append(make_star(n_candidate, center=n_candidate - 1))
        n_candidate -= 1
    suite.add("09_max_output", "t20_nine_digit_answers", format_cases(max_out_cases))

    suite.add("10_format", "blank_lines_and_spaces",
              "\n  3  \n\n  3\n 0  1 \n1   2\n\n5\n0 1\n1 2\n2 3\n2 4\n\n\n 1 \n\n",
              raw=True, expected="2\n4\n1\n")

    state_cases = [
        make_caterpillar([4, 3, 2]),
        make_spider([2, 2, 2]),
        make_caterpillar([4, 3, 2]),
        make_star(10),
        (1, []),
        (2, [(0, 1)]),
        make_caterpillar([4, 3, 2]),
        make_binary_tree(31),
        make_star(10),
        make_path(100),
        make_caterpillar([1, 2, 3, 4]),
        make_spider([3, 3, 3]),
        make_caterpillar([1, 2, 3, 4]),
        make_star(50),
        make_path(2),
        make_path(1),
        make_caterpillar([50, 50]),
        make_binary_tree(50),
        make_star(50),
        make_caterpillar([50, 50]),
    ]
    suite.add("11_state", "repeated_and_mixed", format_cases(state_cases))

    numeric_cases = [
        make_star(MAX_N, center=0),
        make_caterpillar([4999, 4999]),
        make_caterpillar([3332, 3333, 3332]),
        make_caterpillar([9997, 1]),
        make_caterpillar([500, 500, 500, 500, 500]),
        make_caterpillar([20] * 40),
        make_caterpillar([1000] * 9),
        make_caterpillar([2, 0, 0, 2]),
        make_caterpillar([10] * 100),
        make_caterpillar([100] * 90),
    ]
    suite.add("12_numeric", "large_factorial_products_mod", format_cases(numeric_cases))

    long_run_cases = []
    for i in range(MAX_T):
        mode = i % 5
        if mode == 0:
            long_run_cases.append(make_path(MAX_N))
        elif mode == 1:
            long_run_cases.append(make_star(MAX_N, center=i))
        elif mode == 2:
            long_run_cases.append(make_caterpillar([4999, 4999]))
        elif mode == 3:
            long_run_cases.append(make_binary_tree(MAX_N))
        else:
            long_run_cases.append(make_spider([3333, 3333, 3333]))
    suite.add("13_long_run", "t20_n10000_mixed_worst", format_cases(long_run_cases))

    extreme_cases = []
    n_ext = MAX_N
    for i in range(MAX_T):
        while FACT[n_ext - 1] < 100000000:
            n_ext -= 1
        if i % 2 == 0:
            extreme_cases.append(make_high_byte_star(center=9999 - i))
        else:
            leaves = [2499, 2500, 2499, 1500, 997]
            extreme_cases.append(make_high_byte_caterpillar(leaves))
        n_ext -= 1
    suite.add("14_extreme", "t20_max_in_and_out_combined", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_nl_crlf_tabs_zeros",
              "0003\r\n  003\t\r\n000\t001  \r\n001   002\r\n\r\n05\r\n0\t1\r\n1\t2\r\n2\t3\r\n2\t4\r\n   \r\n001",
              raw=True, expected="2\n4\n1\n")

    recursion_cases = []
    for i in range(MAX_T):
        if i % 2 == 0:
            recursion_cases.append(make_path(MAX_N))
        else:
            rng = random.Random(9000 + i)
            perm = list(range(MAX_N))
            rng.shuffle(perm)
            recursion_cases.append(relabel_case(*make_path(MAX_N), perm, rng))
    suite.add("16_recursion", "t20_n10000_deep_chains", format_cases(recursion_cases))

    memory_cases = [make_high_byte_star(center=9999 - i) for i in range(MAX_T)]
    suite.add("17_memory", "t20_n10000_max_tables", format_cases(memory_cases))

    suite.skip("18_precision", "all inputs and outputs are exact integers modulo 1000000007 with no floating-point arithmetic in the statement")
    suite.skip("19_collision", "vertex IDs are contiguous integers from 0 to N - 1 indexed directly in flat arrays with no hash container or string keys")

    trap_cases = [
        make_spider([2, 2, 2]),
        make_star(5, center=0),
        make_star(5, center=4),
        make_caterpillar([1, 0, 0, 1]),
        make_caterpillar([5, 5]),
        make_caterpillar([2, 0, 0, 0, 2]),
        (7, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6)]),
        (8, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 7)]),
        make_spider([2, 2, 2, 1]),
        (6, [(0, 1), (1, 2), (1, 3), (1, 4), (1, 5)]),
    ]
    suite.add("20_heuristic_trap", "naive_degree_and_star_traps", format_cases(trap_cases))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['total_input_bytes']}B in, "
          f"{report['total_output_bytes']}B out, max_in={report['max_input_bytes']}B, "
          f"max_out={report['max_output_bytes']}B, seeds={report['random_seed_count']}")


if __name__ == "__main__":
    main()
