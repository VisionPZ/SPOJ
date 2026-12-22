#!/usr/bin/env python3
from __future__ import annotations

import itertools
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_case(text: str) -> tuple[int, list[int], list[int]]:
    tokens = text.split()
    island_count = int(tokens[0])
    assert len(tokens) == 1 + 2 * island_count
    target = [0] * (island_count + 1)
    length = [0] * (island_count + 1)
    for idx in range(1, island_count + 1):
        dest = int(tokens[2 * idx - 1])
        dist = int(tokens[2 * idx])
        assert 1 <= dest <= island_count and dest != idx
        assert 1 <= dist <= 1_000_000
        target[idx] = dest
        length[idx] = dist
    return island_count, target, length


def solve_oracle_graph(island_count: int, target: list[int], length: list[int]) -> int:
    state = [0] * (island_count + 1)
    on_cycle = [False] * (island_count + 1)
    cycles: list[list[int]] = []
    for start in range(1, island_count + 1):
        if state[start] != 0:
            continue
        path: list[int] = []
        pos: dict[int, int] = {}
        cur = start
        while state[cur] == 0:
            state[cur] = 1
            pos[cur] = len(path)
            path.append(cur)
            cur = target[cur]
        if state[cur] == 1:
            cyc = path[pos[cur]:]
            cycles.append(cyc)
            for node in cyc:
                on_cycle[node] = True
        for node in path:
            state[node] = 2

    children: list[list[tuple[int, int]]] = [[] for _ in range(island_count + 1)]
    for node in range(1, island_count + 1):
        if not on_cycle[node]:
            children[target[node]].append((node, length[node]))

    def tree_farthest(root: int) -> tuple[int, int]:
        order: list[int] = []
        stack: list[int] = [root]
        while stack:
            node = stack.pop()
            order.append(node)
            for nxt, _ in children[node]:
                stack.append(nxt)
        depth: dict[int, int] = {}
        diam: dict[int, int] = {}
        for node in reversed(order):
            top_one = 0
            top_two = 0
            best_d = 0
            for nxt, weight in children[node]:
                cand = depth[nxt] + weight
                if cand >= top_one:
                    top_two = top_one
                    top_one = cand
                elif cand > top_two:
                    top_two = cand
                if diam[nxt] > best_d:
                    best_d = diam[nxt]
            if top_one + top_two > best_d:
                best_d = top_one + top_two
            depth[node] = top_one
            diam[node] = best_d
        return depth[root], diam[root]

    total = 0
    for cyc in cycles:
        k = len(cyc)
        depths = [0] * k
        edges = [0] * k
        comp_best = 0
        for idx, node in enumerate(cyc):
            dep, dia = tree_farthest(node)
            depths[idx] = dep
            edges[idx] = length[node]
            if dia > comp_best:
                comp_best = dia
        doubled_len = 2 * k
        prefix = [0] * doubled_len
        vals = [0] * doubled_len
        for step in range(1, doubled_len):
            prefix[step] = prefix[step - 1] + edges[(step - 1) % k]
        for step in range(doubled_len):
            vals[step] = depths[step % k] - prefix[step]
        dq: deque[int] = deque()
        for step in range(doubled_len):
            while dq and dq[0] < step - (k - 1):
                dq.popleft()
            if dq:
                cand = depths[step % k] + prefix[step] + vals[dq[0]]
                if cand > comp_best:
                    comp_best = cand
            while dq and vals[dq[-1]] <= vals[step]:
                dq.pop()
            dq.append(step)
        total += comp_best
    return total


def solve_oracle_brute(island_count: int, target: list[int], length: list[int]) -> int:
    adj: list[list[tuple[int, int]]] = [[] for _ in range(island_count + 1)]
    for node in range(1, island_count + 1):
        dest = target[node]
        dist = length[node]
        adj[node].append((dest, dist))
        adj[dest].append((node, dist))
    seen_comp = [False] * (island_count + 1)
    total = 0
    for start in range(1, island_count + 1):
        if seen_comp[start]:
            continue
        comp: list[int] = []
        stack = [start]
        seen_comp[start] = True
        while stack:
            node = stack.pop()
            comp.append(node)
            for nxt, _ in adj[node]:
                if not seen_comp[nxt]:
                    seen_comp[nxt] = True
                    stack.append(nxt)
        best_map: dict[tuple[int, int], int] = {}
        for node in comp:
            dest = target[node]
            key = (node, dest) if node < dest else (dest, node)
            if key not in best_map or length[node] > best_map[key]:
                best_map[key] = length[node]
        simple_adj: list[list[tuple[int, int]]] = [[] for _ in range(island_count + 1)]
        for (left, right), dist in best_map.items():
            simple_adj[left].append((right, dist))
            simple_adj[right].append((left, dist))
        comp_best = 0
        used = [False] * (island_count + 1)

        def dfs(node: int, acc: int) -> None:
            nonlocal comp_best
            if acc > comp_best:
                comp_best = acc
            for nxt, dist in simple_adj[node]:
                if not used[nxt]:
                    used[nxt] = True
                    dfs(nxt, acc + dist)
                    used[nxt] = False

        for node in comp:
            used[node] = True
            dfs(node, 0)
            used[node] = False
        total += comp_best
    return total


def oracle(text: str) -> str:
    island_count, target, length = parse_case(text)
    return str(solve_oracle_graph(island_count, target, length))


def format_case(edges: list[tuple[int, int]]) -> str:
    lines = [str(len(edges))]
    for dest, dist in edges:
        lines.append(f"{dest} {dist}")
    return "\n".join(lines) + "\n"


def check_self_tests() -> None:
    sample_edges = [(3, 8), (7, 2), (4, 2), (1, 4), (1, 9), (3, 4), (2, 3)]
    assert oracle(format_case(sample_edges)).strip() == "24"
    sample_n, sample_t, sample_l = parse_case(format_case(sample_edges))
    assert solve_oracle_brute(sample_n, sample_t, sample_l) == 24
    tiny_edges = [(2, 5), (1, 9)]
    tiny_n, tiny_t, tiny_l = parse_case(format_case(tiny_edges))
    assert solve_oracle_graph(tiny_n, tiny_t, tiny_l) == solve_oracle_brute(tiny_n, tiny_t, tiny_l) == 9
    tri_edges = [(2, 1), (3, 10), (1, 100)]
    tri_n, tri_t, tri_l = parse_case(format_case(tri_edges))
    assert solve_oracle_graph(tri_n, tri_t, tri_l) == solve_oracle_brute(tri_n, tri_t, tri_l) == 110


def make_random_edges(rng, island_count: int, max_len: int) -> list[tuple[int, int]]:
    edges: list[tuple[int, int]] = []
    for node in range(1, island_count + 1):
        dest = rng.randint(1, island_count - 1)
        if dest >= node:
            dest += 1
        dist = rng.randint(1, max_len)
        edges.append((dest, dist))
    return edges


def make_cycle_edges(island_count: int, weight_fn) -> list[tuple[int, int]]:
    edges: list[tuple[int, int]] = []
    for node in range(1, island_count + 1):
        dest = node + 1 if node < island_count else 1
        edges.append((dest, weight_fn(node)))
    return edges


def make_two_cycles(pair_count: int, weight_fn) -> list[tuple[int, int]]:
    edges: list[tuple[int, int]] = []
    for idx in range(pair_count):
        left = 2 * idx + 1
        right = left + 1
        edges.append((right, weight_fn(left)))
        edges.append((left, weight_fn(right)))
    return edges


def make_chain_into_two_cycle(island_count: int, weight_fn) -> list[tuple[int, int]]:
    edges: list[tuple[int, int]] = []
    for node in range(1, island_count):
        edges.append((node + 1, weight_fn(node)))
    edges.append((island_count - 1, weight_fn(island_count)))
    return edges


def make_star_into_two_cycle(island_count: int, weight_fn) -> list[tuple[int, int]]:
    edges: list[tuple[int, int]] = []
    for node in range(1, island_count):
        edges.append((island_count, weight_fn(node)))
    edges.append((island_count - 1, weight_fn(island_count)))
    return edges


def make_binary_tree_into_two_cycle(island_count: int, weight_fn) -> list[tuple[int, int]]:
    edges: list[tuple[int, int]] = [(2, weight_fn(1))]
    for node in range(2, island_count + 1):
        edges.append((node // 2, weight_fn(node)))
    return edges


def build_suite() -> Suite:
    check_self_tests()
    max_in_bytes = 7 + (100_000 - 1) * 15 + 14
    max_out_bytes = len("99999000000\n")
    suite = Suite(
        "IOIISL08",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    sample_text = "7\n3 8\n7 2\n4 2\n1 4\n1 9\n3 4\n2 3\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "two_equal", format_case([(2, 2), (1, 2)]))
    suite.add("02_tiny", "two_unequal_asc", format_case([(2, 3), (1, 7)]))
    suite.add("02_tiny", "two_unequal_desc", format_case([(2, 7), (1, 3)]))
    suite.add("02_tiny", "tri_equal", format_case([(2, 5), (3, 5), (1, 5)]))
    suite.add("02_tiny", "two_cycle_tail", format_case([(2, 4), (3, 1), (2, 8)]))
    suite.add("02_tiny", "four_two_pairs", format_case([(2, 2), (1, 5), (4, 9), (3, 3)]))

    suite.add("03_boundary", "min_all", format_case([(2, 1), (1, 1)]))
    suite.add("03_boundary", "two_max_len", format_case([(2, 1_000_000), (1, 1_000_000)]))
    suite.add("03_boundary", "two_mixed_min_max", format_case([(2, 1), (1, 1_000_000)]))
    suite.add("03_boundary", "three_max_len", format_case([(2, 1_000_000), (3, 1_000_000), (1, 1_000_000)]))
    suite.add("03_boundary", "endpoints_one_n", format_case([(5, 1), (1, 1_000_000), (1, 1), (5, 1_000_000), (1, 500_000)]))

    suite.add("04_structured", "sorted_chain", format_case(make_chain_into_two_cycle(500, lambda idx: idx)))
    suite.add("04_structured", "reverse_chain", format_case(make_chain_into_two_cycle(500, lambda idx: 1_000_001 - idx)))
    suite.add("04_structured", "all_equal_cycle", format_case(make_cycle_edges(500, lambda idx: 42)))
    suite.add("04_structured", "alternating_cycle", format_case(make_cycle_edges(500, lambda idx: 1_000_000 if idx % 2 == 0 else 1)))
    suite.add("04_structured", "duplicate_star", format_case(make_star_into_two_cycle(500, lambda idx: 777)))
    suite.add("04_structured", "binary_tree", format_case(make_binary_tree_into_two_cycle(1023, lambda idx: (idx * 37) % 1000 + 1)))

    suite.add("05_adversarial", "huge_cycle", format_case(make_cycle_edges(100_000, lambda idx: (idx * 997) % 1_000_000 + 1)))
    suite.add("05_adversarial", "max_components", format_case(make_two_cycles(50_000, lambda idx: 1_000_000 if idx % 2 == 1 else 1)))
    suite.add("05_adversarial", "huge_star", format_case(make_star_into_two_cycle(100_000, lambda idx: 999_000 + idx % 1000)))
    suite.add("05_adversarial", "huge_binary_tree", format_case(make_binary_tree_into_two_cycle(100_000, lambda idx: (idx * 131) % 1_000_000 + 1)))
    suite.add("05_adversarial", "huge_cycle_skewed", format_case(make_cycle_edges(100_000, lambda idx: 1_000_000 if idx == 50_000 else 1)))

    for seed in range(32):
        import random
        rng = random.Random(20260000 + seed * 7919)
        if seed < 12:
            count = rng.randint(2, 11)
            edges = make_random_edges(rng, count, rng.randint(1, 20))
            text = format_case(edges)
            parsed_n, parsed_t, parsed_l = parse_case(text)
            assert solve_oracle_graph(parsed_n, parsed_t, parsed_l) == solve_oracle_brute(parsed_n, parsed_t, parsed_l)
            suite.add("06_random", f"s{seed:02d}", text, seed=seed)
        elif seed < 24:
            count = rng.randint(50, 500)
            edges = make_random_edges(rng, count, 1_000_000)
            suite.add("06_random", f"s{seed:02d}", format_case(edges), seed=seed)
        else:
            count = rng.randint(5000, 12000)
            edges = make_random_edges(rng, count, 1_000_000)
            suite.add("06_random", f"s{seed:02d}", format_case(edges), seed=seed)

    exhaustive_idx = 0
    for choice in itertools.product([1, 2], [0, 2], [0, 1]):
        dests = [choice[0] + 1, choice[1] + 1, choice[2] + 1]
        edges = [(dests[0], 2), (dests[1], 5), (dests[2], 9)]
        text = format_case(edges)
        parsed_n, parsed_t, parsed_l = parse_case(text)
        assert solve_oracle_graph(parsed_n, parsed_t, parsed_l) == solve_oracle_brute(parsed_n, parsed_t, parsed_l)
        suite.add("07_exhaustive", f"n3_{exhaustive_idx:02d}", text)
        exhaustive_idx += 1

    suite.add("08_max_input", "max_bytes_star", format_case(make_star_into_two_cycle(100_000, lambda idx: 1_000_000)))
    suite.add("08_max_input", "max_bytes_cycle", format_case(make_cycle_edges(100_000, lambda idx: 1_000_000)))

    suite.add("09_max_output", "max_sum_cycle", format_case([(idx - 1 if idx > 1 else 100_000, 1_000_000) for idx in range(1, 100_001)]))
    suite.add("09_max_output", "max_pairs_sum", format_case(make_two_cycles(50_000, lambda idx: 1_000_000)))

    suite.add("10_format", "blank_lines_spaces", "\n  7 \n\n  3    8  \n 7\t2 \n\n4   2\n1   4\n1   9\n3   4\n2   3  \n\n")
    suite.add("11_state", "big_then_small_check", format_case(make_cycle_edges(2000, lambda idx: 999_999)))
    suite.add("11_state", "tiny_after_big", format_case([(2, 10), (3, 20), (1, 30)]))

    suite.add("12_numeric", "over_int32_signed", format_case(make_cycle_edges(2500, lambda idx: 1_000_000)))
    suite.add("12_numeric", "over_uint32", format_case(make_cycle_edges(5000, lambda idx: 1_000_000)))
    suite.add("12_numeric", "near_1e11", format_case(make_cycle_edges(99_999, lambda idx: 1_000_000)))

    multi_edges: list[tuple[int, int]] = []
    for comp_idx in range(1000):
        base = comp_idx * 100 + 1
        for offset in range(50):
            nxt = base + (offset + 1) % 50
            multi_edges.append((nxt, 900_000 + (comp_idx + offset) % 100_000))
        for offset in range(50):
            parent = base + offset if offset == 0 else base + 50 + offset - 1
            if offset == 0:
                multi_edges.append((base + offset, 1_000_000 - comp_idx))
            else:
                multi_edges.append((parent, 800_000 + offset * 1000))
    suite.add("13_long_run", "thousand_components", format_case(multi_edges))

    extreme_edges: list[tuple[int, int]] = []
    for node in range(1, 50_001):
        dest = node + 1 if node < 50_000 else 1
        extreme_edges.append((dest, 1_000_000))
    for node in range(50_001, 100_001):
        parent = 25_000 if node == 50_001 else node - 1
        extreme_edges.append((parent, 1_000_000))
    suite.add("14_extreme", "max_cycle_plus_max_tail", format_case(extreme_edges))

    suite.add("15_envelope", "crlf_leading_zeros", "0007\r\n0003\t0008\r\n07 02  \r\n4 2\r\n1 4\r\n1 9\r\n3 4\r\n2 3\r\n", raw=True, expected="24\n")
    suite.add("15_envelope", "no_trailing_newline", "7\n3 8\n7 2\n4 2\n1 4\n1 9\n3 4\n2 3", raw=True, expected="24\n")

    suite.add("16_recursion", "depth_99998_chain", format_case(make_chain_into_two_cycle(100_000, lambda idx: 1 + idx % 100)))

    suite.add("17_memory", "max_nodes_mixed", format_case(make_cycle_edges(60_000, lambda idx: 500_000 + idx % 500_000) + [(idx % 60_000 + 1, 900_000) for idx in range(40_000)]))

    suite.skip("18_precision", "all island bridge lengths and path totals are exact integers without floating point rounding")
    suite.skip("19_collision", "islands are dense integers from 1 to N indexed directly in arrays with no hashing needed")

    suite.add("20_heuristic_trap", "wrap_arc_beats_short", format_case([(2, 1), (3, 100), (4, 100), (1, 1), (1, 50), (3, 50)]))
    suite.add("20_heuristic_trap", "tree_diam_beats_cycle", format_case([(2, 1), (1, 1), (1, 1000), (1, 1000)]))
    suite.add("20_heuristic_trap", "parallel_max_not_min", format_case([(2, 100), (1, 5)]))

    return suite


if __name__ == "__main__":
    suite = build_suite()
    suite.write()
