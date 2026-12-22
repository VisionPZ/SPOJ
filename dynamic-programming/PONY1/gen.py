#!/usr/bin/env python3
import itertools
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

MOD = 999999937


def solve_case_bfs(city_count, edges):
    if city_count <= 1:
        return 1
    adj = {}
    for first_city, second_city in edges:
        if first_city == second_city:
            continue
        adj.setdefault(first_city, []).append(second_city)
        adj.setdefault(second_city, []).append(first_city)
    visited = set()
    sizes = []
    for start_city in adj:
        if start_city in visited:
            continue
        visited.add(start_city)
        queue = deque([start_city])
        comp_size = 0
        while queue:
            cur = queue.popleft()
            comp_size += 1
            for nxt in adj[cur]:
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        sizes.append(comp_size)
    touched_count = sum(sizes)
    isolated_count = city_count - touched_count
    component_count = len(sizes) + isolated_count
    if component_count <= 1:
        return 1
    size_product = 1
    for comp_size in sizes:
        size_product = (size_product * comp_size) % MOD
    return (size_product * pow(city_count, component_count - 2, MOD)) % MOD


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    if not tokens:
        return ""
    pos = 0
    case_count = tokens[pos]
    pos += 1
    answers = []
    for _ in range(case_count):
        city_count = tokens[pos]
        route_count = tokens[pos + 1]
        pos += 2
        edges = []
        for _ in range(route_count):
            edges.append((tokens[pos], tokens[pos + 1]))
            pos += 2
        answers.append(str(solve_case_bfs(city_count, edges)))
    return ("\n".join(answers) + "\n") if answers else ""


def brute_force_ways(city_count, edges):
    parent = list(range(city_count + 1))

    def find(node):
        while parent[node] != node:
            node = parent[node]
        return node

    def union(u, v):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            return True
        return False

    for u, v in edges:
        union(u, v)
    comp_count = sum(1 for i in range(1, city_count + 1) if find(i) == i)
    need = comp_count - 1
    if need == 0:
        return 1
    candidates = []
    for u in range(1, city_count + 1):
        for v in range(u + 1, city_count + 1):
            if find(u) != find(v):
                candidates.append((u, v))
    ways = 0
    for chosen in itertools.combinations(candidates, need):
        tmp = parent[:]

        def tfind(x):
            while tmp[x] != x:
                x = tmp[x]
            return x

        ok = True
        for u, v in chosen:
            ru, rv = tfind(u), tfind(v)
            if ru == rv:
                ok = False
                break
            tmp[ru] = rv
        if ok:
            ways += 1
    return ways


def format_cases(cases):
    lines = [str(len(cases))]
    for city_count, edges in cases:
        lines.append(f"{city_count} {len(edges)}")
        for u, v in edges:
            lines.append(f"{u} {v}")
    return "\n".join(lines) + "\n"


def self_check():
    assert solve_case_bfs(4, []) == brute_force_ways(4, []) == 16
    assert solve_case_bfs(3, [(1, 2)]) == brute_force_ways(3, [(1, 2)]) == 2
    assert solve_case_bfs(5, [(1, 2), (2, 3), (3, 4), (2, 5)]) == 1
    assert solve_case_bfs(7, [(2, 3), (3, 4), (2, 4), (5, 6), (6, 7), (7, 5)]) == 63
    assert solve_case_bfs(5, [(1, 2), (3, 4)]) == brute_force_ways(5, [(1, 2), (3, 4)])
    assert solve_case_bfs(6, [(1, 2), (2, 3), (1, 3), (4, 5)]) == brute_force_ways(6, [(1, 2), (2, 3), (1, 3), (4, 5)])


def main():
    self_check()
    suite = Suite(
        "PONY1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=1400000,
        max_output_bytes=100000,
    )

    suite.sample(
        "4\n"
        "4 0\n"
        "3 1\n"
        "1 2\n"
        "5 4\n"
        "1 2\n"
        "2 3\n"
        "3 4\n"
        "2 5\n"
        "7 6\n"
        "2 3\n"
        "3 4\n"
        "2 4\n"
        "5 6\n"
        "6 7\n"
        "7 5\n"
    )

    suite.add("02_tiny", "min_single", format_cases([(1, [])]))
    suite.add("02_tiny", "two_empty", format_cases([(2, [])]))
    suite.add("02_tiny", "two_connected", format_cases([(2, [(1, 2)])]))
    suite.add("02_tiny", "two_self_loop", format_cases([(2, [(1, 1)])]))
    suite.add("02_tiny", "three_all_shapes", format_cases([
        (3, []),
        (3, [(1, 2)]),
        (3, [(2, 3)]),
        (3, [(1, 3)]),
        (3, [(1, 2), (2, 3)]),
        (3, [(1, 2), (1, 2)]),
        (3, [(3, 3), (2, 2)]),
    ]))

    suite.add("03_boundary", "max_c_empty", format_cases([(1000000, [])]))
    suite.add("03_boundary", "max_c_one_edge", format_cases([(1000000, [(1, 1000000)])]))
    suite.add("03_boundary", "max_c_two_edges", format_cases([(1000000, [(1, 2), (999999, 1000000)])]))
    suite.add("03_boundary", "exact_cap_tree", format_cases([(100000, [(100000, i) for i in range(1, 100000)])]))
    suite.add("03_boundary", "one_above_cap", format_cases([(100001, [(i, i + 1) for i in range(1, 100000)])]))
    suite.add("03_boundary", "near_cap_tree", format_cases([(99999, [(i, i + 1) for i in range(1, 99999)])]))
    suite.add("03_boundary", "reversed_endpoints", format_cases([(10, [(10, 1), (9, 2), (8, 3), (7, 4), (6, 5)])]))

    suite.add("04_structured", "path_small", format_cases([(1000, [(i, i + 1) for i in range(1, 1000)])]))
    suite.add("04_structured", "star_large", format_cases([(100000, [(1, i) for i in range(2, 100001)])]))
    suite.add("04_structured", "disjoint_pairs", format_cases([(20000, [(2 * i - 1, 2 * i) for i in range(1, 10001)])]))
    suite.add("04_structured", "disjoint_triangles", format_cases([
        (30000, [edge for base in range(1, 30001, 3) for edge in ((base, base + 1), (base + 1, base + 2), (base, base + 2))]),
    ]))
    suite.add("04_structured", "reverse_path", format_cases([(50000, [(i + 1, i) for i in range(49999, 0, -1)])]))
    suite.add("04_structured", "two_equal_halves", format_cases([
        (100000, [(i, i + 1) for i in range(1, 50000)] + [(i, i + 1) for i in range(50001, 100000)]),
    ]))
    suite.add("04_structured", "alternating_ids", format_cases([
        (1000000, [(i, 1000001 - i) for i in range(1, 50000)]),
    ]))
    suite.add("04_structured", "self_loops_mixed", format_cases([
        (50000, [(i, i) for i in range(1, 25001)] + [(i, i + 1) for i in range(1, 10000)]),
    ]))

    suite.add("05_adversarial", "all_self_loops_max", format_cases([(1000000, [(1000000, 1000000)] * 99999)]))
    suite.add("05_adversarial", "all_duplicates_max", format_cases([(1000000, [(1, 1000000)] * 99999)]))
    suite.add("05_adversarial", "merge_worst_order", format_cases([
        (100000, [(100000 - i, 100000 - i + 1) for i in range(1, 100000)]),
    ]))
    suite.add("05_adversarial", "binary_merge_tree", format_cases([
        (65536, [(i, i + step) for step in [1 << p for p in range(16)] for i in range(1, 65536, step * 2) if i + step <= 65536][:65535]),
    ]))
    suite.add("05_adversarial", "clique_cycles_sparse", format_cases([
        (1000000, [(u, v) for u in range(1, 450) for v in range(u + 1, 450)][:99999]),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            if idx < 170:
                city_count = rng.randint(1, 30)
                max_r = min(city_count - 1, 40)
                route_count = rng.randint(0, max_r)
            elif idx < 195:
                city_count = rng.randint(31, 500)
                route_count = rng.randint(0, min(city_count - 1, 300))
            else:
                city_count = rng.randint(10000, 1000000)
                route_count = rng.randint(0, 100)
            edges = []
            for _ in range(route_count):
                kind = rng.random()
                if kind < 0.05:
                    city = rng.randint(1, city_count)
                    edges.append((city, city))
                elif kind < 0.12 and edges:
                    u, v = rng.choice(edges)
                    edges.append((v, u) if rng.random() < 0.5 else (u, v))
                else:
                    edges.append((rng.randint(1, city_count), rng.randint(1, city_count)))
            cases.append((city_count, edges))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        cases = []
        cases.append((1, []))
        cases.append((2, []))
        cases.append((2, [(1, 2)]))
        possible_3 = list(itertools.combinations([1, 2, 3], 2))
        for r in range(3):
            for combo in itertools.combinations(possible_3, r):
                cases.append((3, list(combo)))
        possible_4 = list(itertools.combinations([1, 2, 3, 4], 2))
        for r in range(4):
            for combo in itertools.combinations(possible_4, r):
                cases.append((4, list(combo)))
        return [
            ("all_c1_to_c4", format_cases(cases)),
            ("all_c3_with_dups", format_cases([
                (3, [(1, 2), (2, 1)]),
                (3, [(1, 2), (1, 1)]),
                (3, [(1, 1), (2, 2)]),
                (3, [(2, 3), (3, 2)]),
                (3, [(1, 3), (3, 1)]),
            ])),
        ]

    suite.exhaustive_cases(make_exhaustive)

    import random
    rng_max = random.Random(20261222)
    max_edges = []
    for _ in range(99999):
        u = rng_max.randint(100000, 1000000)
        v = rng_max.randint(100000, 1000000)
        max_edges.append((u, v))
    suite.add("08_max_input", "max_c_max_r_random", format_cases([(1000000, max_edges)]))

    max_out_cases = [(990001 + i, []) for i in range(10000)]
    suite.add("09_max_output", "ten_thousand_large_c", format_cases(max_out_cases))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  4  \n\n   4   0   \n\n 3\t1 \n  1   2  \n\n5 4\n1 2\n\n2 3\n3 4\n2 5\n\n7 6\n2 3\n3 4\n2 4\n5 6\n6 7\n7 5  \n\n",
    )
    suite.add(
        "10_format",
        "crlf_line_endings",
        "3\r\n4 0\r\n3 1\r\n1 2\r\n7 6\r\n2 3\r\n3 4\r\n2 4\r\n5 6\r\n6 7\r\n7 5\r\n",
    )

    suite.add("11_state", "mixed_reuse_ids", format_cases([
        (100000, [(1, 2), (2, 3), (3, 4), (4, 5)]),
        (100000, []),
        (100000, [(1, 5), (2, 4)]),
        (5, [(1, 2), (2, 3), (3, 4), (4, 5)]),
        (5, []),
        (5, [(1, 3)]),
        (1, []),
        (1000000, [(1, 1000000)]),
        (1000000, [(1, 2)]),
    ]))
    suite.add("11_state", "repeated_identical", format_cases([(10, [(1, 2), (3, 4), (5, 6), (7, 8)])] * 25))

    suite.add("12_numeric", "mod_overflow_two_huge_comps", format_cases([
        (100000, [(i, i + 1) for i in range(1, 50000)] + [(i, i + 1) for i in range(50001, 100000)]),
        (99999, [(i, i + 1) for i in range(1, 33333)] + [(i, i + 1) for i in range(33334, 66666)] + [(i, i + 1) for i in range(66667, 99999)]),
        (1000000, [(i, i + 1) for i in range(1, 50001)] + [(i, i + 1) for i in range(50002, 100001)]),
        (1000000, []),
        (999999, []),
        (999998, []),
        (999997, []),
    ]))
    suite.add("12_numeric", "product_wraps_modulus_many_times", format_cases([
        (100000, [(3 * i - 2, 3 * i - 1) for i in range(1, 33334)] + [(3 * i - 1, 3 * i) for i in range(1, 33334)]),
        (200000, [(5 * i - 4, 5 * i - 3) for i in range(1, 20001)] + [(5 * i - 3, 5 * i - 2) for i in range(1, 20001)]),
    ]))

    rng_lr = random.Random(20261223)
    long_cases = []
    for _ in range(3):
        edges = [(rng_lr.randint(1, 1000000), rng_lr.randint(1, 1000000)) for _ in range(99999)]
        long_cases.append((1000000, edges))
    suite.add("13_long_run", "three_max_random_graphs", format_cases(long_cases))
    suite.add("13_long_run", "many_high_exponent", format_cases([(999500 + i, []) for i in range(500)]))

    rng_ex = random.Random(20261224)
    ext_edges = [(1000000, 1000000), (1, 1000000), (1000000, 1)]
    for _ in range(99996):
        ext_edges.append((rng_ex.randint(900000, 1000000), rng_ex.randint(900000, 1000000)))
    ext_cases = [(1000000, ext_edges)] + [(999900 + i, []) for i in range(100)]
    suite.add("14_extreme", "max_c_max_r_high_ids_plus_batch", format_cases(ext_cases))

    env_text = "00004\r\n00004\t00000\r\n00003   00001\t \r\n\r\n00001\t00002\r\n00005 00004\r\n00001 00002\r\n00002 00003\r\n00003 00004\r\n00002 00005\r\n00007 00006\r\n00002 00003\r\n00003 00004\r\n00002 00004\r\n00005 00006\r\n00006 00007\r\n00007 00005"
    suite.add("15_envelope", "leading_zeros_tabs_no_eof_nl", env_text, expected=oracle(env_text), raw=True)

    env_text2 = "3\n4 0\n\n\n3 1\n1 2\n\n7 6\n2 3\n3 4\n2 4\n5 6\n6 7\n7 5   "
    suite.add("15_envelope", "blank_sep_trailing_spaces_no_nl", env_text2, expected=oracle(env_text2), raw=True)

    suite.add("16_recursion", "deep_path_100k", format_cases([
        (100000, [(i, i + 1) for i in range(1, 100000)]),
    ]))
    suite.add("16_recursion", "deep_path_in_1m", format_cases([
        (1000000, [(1000000 - i, 1000000 - i + 1) for i in range(1, 100000)]),
    ]))

    rng_mem = random.Random(20261225)
    perm_nodes = rng_mem.sample(range(1, 1000001), 199998)
    mem_edges = [(perm_nodes[2 * i], perm_nodes[2 * i + 1]) for i in range(99999)]
    suite.add("17_memory", "max_distinct_touched_200k", format_cases([(1000000, mem_edges)]))

    suite.skip(
        "18_precision",
        "Exact integer arithmetic modulo 999999937 only; problem statement defines no floating-point values or rounding rules.",
    )

    collision_edges_pow2 = []
    stride_ids = [1 + i * 1024 for i in range(976)]
    for i in range(len(stride_ids) - 1):
        collision_edges_pow2.append((stride_ids[i], stride_ids[i + 1]))
    prime_stride_ids = [(1 + i * 997) % 1000000 + 1 for i in range(50000)]
    collision_edges_prime = [(prime_stride_ids[i], prime_stride_ids[i + 1]) for i in range(49999)]
    suite.add("19_collision", "stride_pow2_and_prime", format_cases([
        (1000000, collision_edges_pow2),
        (1000000, collision_edges_prime),
    ]))

    suite.add("20_heuristic_trap", "cycles_and_partition_sizes", format_cases([
        (6, [(1, 2), (2, 3), (1, 3), (4, 5), (5, 6)]),
        (6, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]),
        (6, [(1, 2), (2, 3), (3, 4)]),
        (6, [(1, 2), (3, 4), (5, 6)]),
        (8, [(1, 2), (2, 3), (1, 3), (4, 5), (5, 6), (4, 6), (7, 8)]),
        (8, [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 8)]),
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
