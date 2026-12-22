#!/usr/bin/env python3
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

FAR_LINE = "The pair of cities are not connected or too far away."
MAX_INPUT_TARGET = 4200000
MAX_OUTPUT_TARGET = 5400000

SAMPLE_INPUT = """2
5 7
1 2
2 3
3 4
4 5
2 5
2 4
1 2
4
1 4
1 2
5 3
5 4

2 0
2
1 1
1 2
"""

SAMPLE_EXPECTED = """Case #1:
2 2
1 2
2 2
1 1
Case #2:
0 1
The pair of cities are not connected or too far away.
"""


def parse_tokens(text):
    return [int(tok) for tok in text.split()]


def oracle(text):
    tokens = parse_tokens(text)
    if not tokens:
        return ""
    pos = 0
    case_count = tokens[pos]
    pos += 1
    out_lines = []
    for case_idx in range(1, case_count + 1):
        city_count = tokens[pos]
        edge_count = tokens[pos + 1]
        pos += 2
        adjacency = {}
        for _ in range(edge_count):
            first = tokens[pos]
            second = tokens[pos + 1]
            pos += 2
            if first == second:
                continue
            row_first = adjacency.get(first)
            if row_first is None:
                row_first = Counter()
                adjacency[first] = row_first
            row_first[second] += 1
            row_second = adjacency.get(second)
            if row_second is None:
                row_second = Counter()
                adjacency[second] = row_second
            row_second[first] += 1
        query_count = tokens[pos]
        pos += 1
        out_lines.append(f"Case #{case_idx}:")
        memo = {}
        for _ in range(query_count):
            first = tokens[pos]
            second = tokens[pos + 1]
            pos += 2
            if first == second:
                out_lines.append("0 1")
                continue
            key = (first, second) if first < second else (second, first)
            cached = memo.get(key)
            if cached is None:
                row_first = adjacency.get(first)
                row_second = adjacency.get(second)
                if not row_first or not row_second:
                    cached = FAR_LINE
                elif second in row_first:
                    cached = f"1 {row_first[second]}"
                else:
                    common = row_first.keys() & row_second.keys()
                    total = sum(row_first[mid] * row_second[mid] for mid in common)
                    cached = f"2 {total}" if total > 0 else FAR_LINE
                memo[key] = cached
            out_lines.append(cached)
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_cases(cases):
    blocks = []
    for city_count, edges, queries in cases:
        lines = [f"{city_count} {len(edges)}"]
        lines.extend(f"{u} {v}" for u, v in edges)
        lines.append(str(len(queries)))
        lines.extend(f"{u} {v}" for u, v in queries)
        blocks.append("\n".join(lines))
    return f"{len(cases)}\n" + "\n\n".join(blocks) + "\n"


def format_single_case(city_count, edges, queries):
    lines = ["1", f"{city_count} {len(edges)}"]
    lines.extend(f"{u} {v}" for u, v in edges)
    lines.append(str(len(queries)))
    lines.extend(f"{u} {v}" for u, v in queries)
    return "\n".join(lines) + "\n"


def run_oracle_asserts():
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    assert oracle("1\n3 4\n1 2\n1 2\n2 3\n2 3\n3\n1 3\n1 2\n1 1\n") == (
        "Case #1:\n2 4\n1 2\n0 1\n"
    )
    assert oracle("1\n3 3\n1 1\n1 2\n2 3\n3\n1 1\n1 3\n3 2\n") == (
        "Case #1:\n0 1\n2 1\n1 1\n"
    )
    assert oracle("1\n4 3\n1 2\n2 3\n3 4\n2\n1 4\n4 1\n") == (
        f"Case #1:\n{FAR_LINE}\n{FAR_LINE}\n"
    )


def build_tiny(suite):
    suite.add("02_tiny", "zero_cases", "0\n", expected="")
    suite.add("02_tiny", "one_city_no_query", format_single_case(1, [], []))
    suite.add("02_tiny", "one_city_self_query", format_single_case(1, [], [(1, 1)]))
    suite.add("02_tiny", "self_loops_only", format_single_case(2, [(1, 1), (2, 2), (1, 1)], [(1, 1), (1, 2), (2, 1), (2, 2)]))
    suite.add("02_tiny", "single_edge", format_single_case(2, [(1, 2)], [(1, 2), (2, 1), (1, 1), (2, 2)]))
    suite.add("02_tiny", "triangle_min", format_single_case(3, [(1, 2), (2, 3), (3, 1)], [(1, 2), (1, 3), (2, 3), (1, 1)]))


def build_boundary(suite):
    suite.add(
        "03_boundary",
        "max_city_empty_edges",
        format_single_case(100000, [], [(1, 1), (1, 100000), (100000, 1), (100000, 100000)]),
    )
    suite.add(
        "03_boundary",
        "max_city_single_edge_ends",
        format_single_case(100000, [(1, 100000)], [(1, 100000), (100000, 1), (1, 2), (50000, 100000)]),
    )
    edges_parallel = [(1, 2)] * 200000
    suite.add(
        "03_boundary",
        "max_parallel_single_pair",
        format_single_case(2, edges_parallel, [(1, 2), (2, 1), (1, 1), (2, 2)]),
        expected="Case #1:\n1 200000\n1 200000\n0 1\n0 1\n",
    )
    edges_two_step = [(1, 2)] * 100000 + [(2, 3)] * 100000
    suite.add(
        "03_boundary",
        "max_two_step_count",
        format_single_case(3, edges_two_step, [(1, 3), (3, 1), (1, 2), (2, 3), (1, 1), (2, 2)]),
        expected="Case #1:\n2 10000000000\n2 10000000000\n1 100000\n1 100000\n0 1\n0 1\n",
    )


def build_structured(suite):
    chain_n = 400
    chain_edges = [(i, i + 1) for i in range(1, chain_n)]
    chain_queries = [(i, i + 2) for i in range(1, chain_n - 1)] + [(1, 4), (chain_n, 1), (200, 201)]
    suite.add("04_structured", "chain_400", format_single_case(chain_n, chain_edges, chain_queries))

    cycle_edges = [(i, (i % 300) + 1) for i in range(1, 301)]
    cycle_queries = [(i, (i + 1) % 300 + 1) for i in range(1, 301)] + [(1, 300), (1, 299), (1, 4)]
    suite.add("04_structured", "cycle_300", format_single_case(300, cycle_edges, cycle_queries))

    star_edges = [(1, i) for i in range(2, 201)] + [(i, 1) for i in range(2, 50)]
    star_queries = [(2, i) for i in range(3, 201)] + [(1, 2), (1, 1), (5, 50)]
    suite.add("04_structured", "star_multi_200", format_single_case(200, star_edges, star_queries))

    clique_edges = [(i, j) for i in range(1, 31) for j in range(i + 1, 31)]
    clique_queries = [(i, j) for i in range(1, 31) for j in range(1, 31)]
    suite.add("04_structured", "clique_30", format_single_case(30, clique_edges, clique_queries))

    bip_edges = [(i, 25 + j) for i in range(1, 26) for j in range(1, 26)]
    bip_queries = [(i, j) for i in range(1, 26) for j in range(i + 1, 26)] + [(1, 26), (26, 27)]
    suite.add("04_structured", "bipartite_25_25", format_single_case(50, bip_edges, bip_queries))

    multi_edges = []
    for i in range(1, 6):
        for j in range(i + 1, 6):
            multi_edges.extend([(i, j)] * ((i + j) % 3 + 1))
    multi_edges.extend([(i, i) for i in range(1, 10)])
    multi_edges.extend([(6, 7), (7, 8), (8, 9), (7, 6), (8, 9)])
    multi_queries = [(i, j) for i in range(1, 10) for j in range(1, 10)]
    suite.add("04_structured", "mixed_multi_reversed", format_single_case(9, multi_edges, multi_queries))


def build_adversarial(suite):
    rng = random.Random(101)
    perm = list(range(1, 895))
    rng.shuffle(perm)
    left = perm[:447]
    right = perm[447:]
    k447_edges = [(u, v) for u in left for v in right]
    k447_queries = [(left[i], left[j]) for i in range(447) for j in range(i + 1, 447)]
    k447_expected = "Case #1:\n" + ("2 447\n" * len(k447_queries))
    suite.add("05_adversarial", "k447_shuffled", format_single_case(894, k447_edges, k447_queries), expected=k447_expected)

    rng2 = random.Random(102)
    perm2 = list(range(1, 100001))
    rng2.shuffle(perm2)
    hubs = perm2[:447]
    mids = perm2[447:]
    pairs = [(hubs[i], hubs[j]) for i in range(447) for j in range(i + 1, 447)][:len(mids)]
    deg2_edges = []
    for idx, (u, v) in enumerate(pairs):
        mid = mids[idx]
        deg2_edges.append((u, mid))
        deg2_edges.append((v, mid))
    deg2_expected = "Case #1:\n" + ("2 1\n" * len(pairs))
    suite.add("05_adversarial", "deg2_scattered_100k", format_single_case(100000, deg2_edges, pairs), expected=deg2_expected)

    rng3 = random.Random(103)
    hub_count = 447
    perm3 = list(range(1, 100001))
    rng3.shuffle(perm3)
    ring_hubs = perm3[:hub_count]
    ring_mids = perm3[hub_count:hub_count + hub_count]
    half = 223
    ring_edges = []
    for start in range(hub_count):
        mid = ring_mids[start]
        for offset in range(half):
            ring_edges.append((ring_hubs[(start + offset) % hub_count], mid))
    ring_queries = []
    ring_out = ["Case #1:"]
    for i in range(hub_count):
        for j in range(i + 1, hub_count):
            ring_queries.append((ring_hubs[i], ring_hubs[j]))
            d_circ = min(j - i, hub_count - (j - i))
            common = max(0, half - d_circ) + max(0, half - (hub_count - d_circ))
            ring_out.append(f"2 {common}" if common > 0 else FAR_LINE)
    small_h, small_k = 9, 4
    small_edges = [(1 + ((s + o) % small_h), small_h + 1 + s) for s in range(small_h) for o in range(small_k)]
    small_queries = [(1 + i, 1 + j) for i in range(small_h) for j in range(i + 1, small_h)]
    small_got = oracle(format_single_case(2 * small_h, small_edges, small_queries)).splitlines()[1:]
    small_check = []
    for i in range(small_h):
        for j in range(i + 1, small_h):
            d_circ = min(j - i, small_h - (j - i))
            common = max(0, small_k - d_circ) + max(0, small_k - (small_h - d_circ))
            small_check.append(f"2 {common}" if common > 0 else FAR_LINE)
    assert small_got == small_check
    suite.add(
        "05_adversarial",
        "deg223_branch_trap",
        format_single_case(100000, ring_edges, ring_queries),
        expected="\n".join(ring_out) + "\n",
    )

    repeat_edges = [(1, 2)] * 100000 + [(2, 3)] * 100000
    repeat_queries = [(1, 3) if i % 2 == 0 else (3, 1) for i in range(100000)]
    repeat_expected = "Case #1:\n" + ("2 10000000000\n" * 100000)
    suite.add(
        "05_adversarial",
        "repeat_heavy_pair",
        format_single_case(3, repeat_edges, repeat_queries),
        expected=repeat_expected,
    )

    hub_edges = [(1, i) for i in range(2, 100001)]
    rng4 = random.Random(104)
    hub_queries = [(rng4.randint(2, 100000), rng4.randint(2, 100000)) for _ in range(100000)]
    hub_expected = ["Case #1:"] + ["0 1" if u == v else "2 1" for u, v in hub_queries]
    suite.add(
        "05_adversarial",
        "hub_star_leaf_queries",
        format_single_case(100000, hub_edges, hub_queries),
        expected="\n".join(hub_expected) + "\n",
    )


def make_random_block(rng, per_seed):
    subcases = []
    remaining = per_seed
    while remaining > 0:
        mode = rng.randint(0, 3) if remaining >= 10 else 0
        if mode == 0:
            city_count = rng.randint(2, 8)
            edge_count = rng.randint(0, min(remaining, 25))
            query_count = rng.randint(1, min(remaining, 25))
        elif mode == 1:
            city_count = rng.randint(10, 40)
            edge_count = rng.randint(10, min(remaining, 60))
            query_count = rng.randint(10, min(remaining, 40))
        elif mode == 2:
            city_count = rng.randint(50, 200)
            edge_count = rng.randint(0, min(remaining, 80))
            query_count = rng.randint(5, min(remaining, 40))
        else:
            city_count = rng.randint(3, 6)
            edge_count = rng.randint(5, min(remaining, 30))
            query_count = rng.randint(5, min(remaining, 30))
        edges = []
        for _ in range(edge_count):
            u = rng.randint(1, city_count)
            v = rng.randint(1, city_count)
            edges.append((u, v))
        queries = []
        for _ in range(query_count):
            if queries and rng.random() < 0.2:
                prev_u, prev_v = queries[rng.randrange(len(queries))]
                queries.append((prev_v, prev_u) if rng.random() < 0.5 else (prev_u, prev_v))
            else:
                queries.append((rng.randint(1, city_count), rng.randint(1, city_count)))
        subcases.append((city_count, edges, queries))
        remaining -= max(1, (edge_count + query_count) // 2)
    return format_cases(subcases)


def build_exhaustive(suite):
    all_pairs_4 = [(i, j) for i in range(1, 5) for j in range(i + 1, 5)]
    queries_4 = [(i, j) for i in range(1, 5) for j in range(1, 5)]
    cases_4 = []
    for mask in range(1 << len(all_pairs_4)):
        edges = [all_pairs_4[bit] for bit in range(len(all_pairs_4)) if (mask >> bit) & 1]
        cases_4.append((4, edges, queries_4))
    suite.add("07_exhaustive", "all_simple_n4", format_cases(cases_4))

    pairs_3 = [(1, 2), (1, 3), (2, 3)]
    queries_3 = [(i, j) for i in range(1, 4) for j in range(1, 4)]
    cases_3 = []
    for m0 in range(3):
        for m1 in range(3):
            for m2 in range(3):
                edges = [pairs_3[0]] * m0 + [pairs_3[1]] * m1 + [pairs_3[2]] * m2
                cases_3.append((3, edges, queries_3))
    suite.add("07_exhaustive", "all_multi_n3_cap2", format_cases(cases_3))


def build_max_cases(suite):
    queries_max_in = [(100000, 50000 + (i % 50000)) for i in range(100000)]
    edges_max_in_big = [(100000, 50000 + (i % 50000)) for i in range(200000)]
    lines = ["1", "100000 200000"]
    lines.extend(f"{u} {v}" for u, v in edges_max_in_big)
    lines.append("100000")
    lines.extend(f"{u} {v}" for u, v in queries_max_in)
    text_max_in = "\n".join(lines) + "\n"
    expected_max_in = oracle(text_max_in)
    suite.add("08_max_input", "max_n_m_q_6digit", text_max_in, expected=expected_max_in)

    out_queries = [(1, 2)] * 100000
    expected_max_out = "Case #1:\n" + ((FAR_LINE + "\n") * 100000)
    suite.add("09_max_output", "max_far_output", format_single_case(100000, [], out_queries), expected=expected_max_out)


def build_format_and_state(suite):
    fmt_text = (
        "3\n"
        "\n"
        "  4   4  \n"
        "1  2\n"
        "2\t3\n"
        "1   2\n"
        " 3 4 \n"
        "3\n"
        "1 3\n"
        " 1   2 \n"
        "4 1\n"
        "\n\n"
        "3 0\n"
        "2\n"
        "1 1\n"
        "2 3\n"
        "\n"
        "5 3\n"
        "5 4\n"
        "4 3\n"
        "3 5\n"
        "3\n"
        "5 3\n"
        "4 5\n"
        "1 2\n"
    )
    suite.add("10_format", "extra_blanks_and_spaces", fmt_text)

    state_cases = [
        (5, [(1, 2), (2, 3), (3, 4), (4, 5), (1, 2)], [(1, 3), (1, 2), (1, 4), (2, 2)]),
        (5, [(1, 2), (2, 3), (3, 4), (4, 5), (1, 2)], [(1, 3), (1, 2), (1, 4), (2, 2)]),
        (5, [], [(1, 2), (1, 3), (1, 4), (2, 2)]),
        (2, [(1, 2), (2, 1), (1, 2)], [(1, 2), (2, 1), (1, 1)]),
        (50, [(i, i + 1) for i in range(1, 50)], [(1, 3), (1, 50), (25, 26)]),
        (3, [(1, 2), (2, 3)], [(1, 3), (1, 2)]),
        (50, [], [(1, 3), (25, 26), (50, 50)]),
    ]
    suite.add("11_state", "mixed_shrinking_growing", format_cases(state_cases))


def build_numeric(suite):
    cases = [
        (3, [(1, 2)] * 46341 + [(2, 3)] * 46341, [(1, 3), (3, 1), (1, 2)]),
        (3, [(1, 2)] * 65536 + [(2, 3)] * 65536, [(1, 3), (3, 1)]),
        (4, [(1, 2)] * 50000 + [(2, 4)] * 50000 + [(1, 3)] * 50000 + [(3, 4)] * 50000, [(1, 4), (4, 1), (2, 3)]),
        (3, [(1, 2)] * 1 + [(2, 3)] * 199999, [(1, 3), (3, 1), (2, 3), (1, 2)]),
    ]
    expected = (
        "Case #1:\n2 2147488281\n2 2147488281\n1 46341\n"
        "Case #2:\n2 4294967296\n2 4294967296\n"
        "Case #3:\n2 5000000000\n2 5000000000\n2 5000000000\n"
        "Case #4:\n2 199999\n2 199999\n1 199999\n1 1\n"
    )
    suite.add("12_numeric", "int32_uint32_crossings", format_cases(cases), expected=expected)


def build_extended(suite):
    rng = random.Random(2026)
    long_cases = []
    for _ in range(5):
        n = 10000
        edges = [(1, i) for i in range(2, n + 1)]
        edges.extend((rng.randint(2, n), rng.randint(2, n)) for _ in range(20000))
        queries = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(20000)]
        long_cases.append((n, edges, queries))
    long_text = format_cases(long_cases)
    suite.add("13_long_run", "five_large_mixed_cases", long_text, expected=oracle(long_text))

    tiny_many = [(3, [(1, 2), (2, 3)], [(1, 3), (1, 1)]) for _ in range(5000)]
    tiny_many_expected = []
    for idx in range(1, 5001):
        tiny_many_expected.append(f"Case #{idx}:\n2 1\n0 1")
    suite.add("13_long_run", "five_thousand_tiny_cases", format_cases(tiny_many), expected="\n".join(tiny_many_expected) + "\n")

    ext_edges = [(99999, 1)] * 100000 + [(1, 100000)] * 100000
    ext_queries = [(99999, 100000), (100000, 99999), (1, 1)] + [(2 + (i % 90000), 3 + ((i + 1000) % 90000)) for i in range(99997)]
    ext_expected = [
        "Case #1:",
        "2 10000000000",
        "2 10000000000",
        "0 1",
    ] + [FAR_LINE] * 99997
    suite.add(
        "14_extreme",
        "combined_max_n_m_q_count_out",
        format_single_case(100000, ext_edges, ext_queries),
        expected="\n".join(ext_expected) + "\n",
    )

    env_crlf = SAMPLE_INPUT.replace("\n", "\r\n")
    suite.add("15_envelope", "crlf_line_endings", env_crlf, expected=SAMPLE_EXPECTED, raw=True)
    env_no_nl = "1\n4 4\n1 2\n2 3\n3 4\n1 2\n3\n1 3\n1 2\n1 4"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected="Case #1:\n2 2\n1 2\n" + FAR_LINE + "\n", raw=True)
    env_zeros_tabs = "0001\r\n00005\t00005\r\n001\t002\r\n002\t003\r\n001\t002\r\n003\t003\r\n004\t005\r\n   \r\n0004\r\n001\t003\r\n001\t002\r\n001\t005\r\n003\t003\r\n"
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        env_zeros_tabs,
        expected="Case #1:\n2 2\n1 2\n" + FAR_LINE + "\n0 1\n",
        raw=True,
    )

    mem_edges = [(i, (i % 100000) + 1) for i in range(1, 100001)]
    mem_edges.extend((i, ((i + 1) % 100000) + 1) for i in range(1, 100001))
    mem_queries = [(i, ((i + 2) % 100000) + 1) for i in range(1, 100001)]
    mem_expected = ["Case #1:"] + ["2 2"] * 100000
    suite.add("17_memory", "all_100k_nodes_active_200k_edges", format_single_case(100000, mem_edges, mem_queries), expected="\n".join(mem_expected) + "\n")

    suite.skip(
        "16_recursion",
        "DIST2 only checks paths of length at most two, so the solver is fully iterative with zero recursion depth.",
    )
    suite.skip(
        "18_precision",
        "DIST2 specifies exact integer distances in {0, 1, 2} and exact integer route counts with no floating-point values.",
    )
    suite.skip(
        "19_collision",
        "DIST2 uses direct array indexing and counting sort with zero hash tables or hash maps that could collide.",
    )
    suite.skip(
        "20_heuristic_trap",
        "DIST2 asks for exact shortest paths of length at most two via exact counting rather than a greedy heuristic.",
    )


def main():
    run_oracle_asserts()
    suite = Suite(
        "DIST2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)
    build_tiny(suite)
    build_boundary(suite)
    build_structured(suite)
    build_adversarial(suite)
    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    build_exhaustive(suite)
    build_max_cases(suite)
    build_format_and_state(suite)
    build_numeric(suite)
    build_extended(suite)
    report = suite.write()
    print(f"wrote {report['case_count']} cases, in={report['total_input_bytes']}B, out={report['total_output_bytes']}B")


if __name__ == "__main__":
    main()
