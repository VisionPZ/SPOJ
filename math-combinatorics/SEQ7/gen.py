#!/usr/bin/env python3
import bisect
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 10**13
MAX_INPUT_TARGET = 1_500_000
MAX_OUTPUT_TARGET = 1_000_000


def build_golomb_recurrence_blocks(limit_n):
    terms = [0, 1, 2]
    group_pos = [0]
    group_val = [0]
    pos = 0
    val_base = 0
    run_len = 1
    while pos < limit_n:
        if run_len >= len(terms):
            prev_term = terms[run_len - 1]
            terms.append(1 + terms[run_len - terms[prev_term]])
        count = terms[run_len]
        pos += run_len * count
        val_base += count
        group_pos.append(pos)
        group_val.append(val_base)
        run_len += 1
    return group_pos, group_val, terms


def simulate_direct(limit_n):
    seq = [0, 1, 2, 2]
    val = 3
    while len(seq) <= limit_n:
        seq.extend([val] * seq[val])
        val += 1
    return seq[: limit_n + 1]


GROUP_POS, GROUP_VAL, RECURRENCE_TERMS = build_golomb_recurrence_blocks(MAX_N)
BLOCK_COUNT = len(GROUP_POS) - 1


def oracle_single(query_n):
    assert 1 <= query_n <= MAX_N, f"query out of range: {query_n}"
    idx = bisect.bisect_left(GROUP_POS, query_n)
    return GROUP_VAL[idx - 1] + (query_n - GROUP_POS[idx - 1] - 1) // idx + 1


def oracle_text(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    queries = [int(tok) for tok in tokens[1 : 1 + case_count]]
    out_lines = []
    for query_n in queries:
        out_lines.append(str(oracle_single(query_n)))
    if not out_lines:
        return ""
    return "\n".join(out_lines) + "\n"


def verify_oracle_invariants():
    direct = simulate_direct(20000)
    for pos in range(1, 20001):
        got = oracle_single(pos)
        assert got == direct[pos], f"direct mismatch at {pos}: {got} != {direct[pos]}"
    known = {
        1: 1,
        2: 2,
        3: 2,
        4: 3,
        5: 3,
        6: 4,
        12: 6,
        100: 21,
        1000: 86,
        10**6: 6137,
        10**9: 438744,
        10**12: 31347587,
        10**13: 130080604,
    }
    for pos, expected in known.items():
        got = oracle_single(pos)
        assert got == expected, f"known mismatch at {pos}: {got} != {expected}"
    assert BLOCK_COUNT == 124389
    assert GROUP_POS[-1] == 10000023976079


def format_case(queries):
    lines = [str(len(queries))]
    lines.extend(str(q) for q in queries)
    return "\n".join(lines) + "\n"


def main():
    verify_oracle_invariants()
    suite = Suite(
        "SEQ7",
        oracle_text,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample("2\n5\n12\n")

    suite.add("02_tiny", "zero_cases", "0\n", expected="", raw=True)
    suite.add("02_tiny", "n_1", format_case([1]))
    suite.add("02_tiny", "n_2", format_case([2]))
    suite.add("02_tiny", "n_3", format_case([3]))
    suite.add("02_tiny", "n_4", format_case([4]))
    suite.add("02_tiny", "n_5", format_case([5]))
    suite.add("02_tiny", "first_20", format_case(list(range(1, 21))))

    boundary_queries = [1, 2, 3, 4, 5, 6, MAX_N - 2, MAX_N - 1, MAX_N]
    for exp in range(1, 14):
        power = 10**exp
        for delta in (-1, 0, 1):
            val = power + delta
            if 1 <= val <= MAX_N:
                boundary_queries.append(val)
    for j in (1, 2, 3, 4, 5, 10, 50, 100, 1000, 10000, 50000, 100000, BLOCK_COUNT - 1):
        base = GROUP_POS[j]
        for delta in (-2, -1, 0, 1, 2, j, j + 1, j + 2):
            val = base + delta
            if 1 <= val <= MAX_N:
                boundary_queries.append(val)
    suite.add("03_boundary", "powers_and_groups", format_case(boundary_queries))

    last_group_start = GROUP_POS[BLOCK_COUNT - 1]
    last_block_edges = []
    for k in range(0, 100):
        pos = last_group_start + k * BLOCK_COUNT + 1
        for delta in (-1, 0, 1):
            if 1 <= pos + delta <= MAX_N:
                last_block_edges.append(pos + delta)
    suite.add("03_boundary", "final_group_edges", format_case(last_block_edges))

    suite.add("04_structured", "ascending", format_case([i * 10**9 for i in range(1, 501)]))
    suite.add("04_structured", "descending", format_case([MAX_N - i * 10**9 for i in range(500)]))
    suite.add("04_structured", "all_min", format_case([1] * 300))
    suite.add("04_structured", "all_max", format_case([MAX_N] * 300))
    suite.add("04_structured", "alternating", format_case([1 if i % 2 == 0 else MAX_N for i in range(400)]))
    mid_base = GROUP_POS[62194]
    suite.add("04_structured", "clustered", format_case([mid_base + (i - 150) for i in range(301)]))

    adv_tree = []
    def collect_worst(lo, hi, depth):
        if depth <= 0 or lo > hi:
            return
        mid = (lo + hi) // 2
        if GROUP_POS[mid] <= MAX_N:
            adv_tree.append(GROUP_POS[mid])
            if GROUP_POS[mid] > 1:
                adv_tree.append(GROUP_POS[mid] - 1)
            if GROUP_POS[mid] < MAX_N:
                adv_tree.append(GROUP_POS[mid] + 1)
        collect_worst(lo, mid - 1, depth - 1)
        collect_worst(mid + 1, hi, depth - 1)
    collect_worst(1, BLOCK_COUNT, 10)
    suite.add("05_adversarial", "bsearch_branches", format_case(adv_tree))

    stride_queries = []
    for i in range(1, BLOCK_COUNT, 13):
        pos = GROUP_POS[i]
        if pos <= MAX_N:
            stride_queries.append(pos)
    suite.add("05_adversarial", "cache_stride", format_case(stride_queries))

    def make_random_block(rng, per_seed):
        queries = []
        for idx in range(per_seed):
            bucket = idx % 4
            if bucket == 0:
                queries.append(rng.randint(1, MAX_N))
            elif bucket == 1:
                queries.append(rng.randint(1, 1000))
            elif bucket == 2:
                queries.append(rng.randint(10**5, 10**9))
            else:
                j = rng.randint(1, BLOCK_COUNT - 1)
                pos = GROUP_POS[j] + rng.randint(-2, 2)
                queries.append(max(1, min(MAX_N, pos)))
        return format_case(queries)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(
        lambda: [
            ("range_1_2500", format_case(list(range(1, 2501)))),
            ("range_2501_5000", format_case(list(range(2501, 5001)))),
        ]
    )

    max_in_queries = [MAX_N - (i % 10000) for i in range(100000)]
    suite.add("08_max_input", "max_100k_1e13", format_case(max_in_queries))

    max_out_queries = [MAX_N - i * 37 for i in range(100000)]
    suite.add("09_max_output", "max_100k_9digits", format_case(max_out_queries))

    fmt_text = (
        "\n  3  \n\n"
        "  5  \r\n"
        "\r\n12\t \n\n"
        "   10000000000000  \n\n"
    )
    suite.add("10_format", "spaces_blanks_crlf", fmt_text, expected=oracle_text(fmt_text), raw=True)

    state_seq = [1, 2, 5, 12, MAX_N, 1, 10**9, 12, 5, MAX_N, 2, 1] * 25
    suite.add("11_state", "repeated_mixed", format_case(state_seq))

    numeric_queries = [
        1,
        (1 << 31) - 1,
        1 << 31,
        (1 << 31) + 1,
        (1 << 32) - 1,
        1 << 32,
        (1 << 32) + 1,
        GROUP_POS[65535],
        GROUP_POS[65536] - 1,
        GROUP_POS[65536],
        GROUP_POS[65536] + 1,
        GROUP_POS[65537],
        10**12 - 1,
        10**12,
        10**12 + 1,
        MAX_N - 10,
        MAX_N - 1,
        MAX_N,
    ]
    suite.add("12_numeric", "int32_and_group_edges", format_case(numeric_queries))

    long_rng = random.Random(20269991)
    long_queries = [long_rng.randint(1, MAX_N) for _ in range(100000)]
    suite.add("13_long_run", "random_100k_full", format_case(long_queries))

    extreme_rng = random.Random(20269992)
    extreme_queries = [
        MAX_N if i % 5 == 0 else MAX_N - extreme_rng.randint(0, 10**12)
        for i in range(100000)
    ]
    suite.add("14_extreme", "max_t_and_max_n", format_case(extreme_queries))

    env_no_nl = "4\n1\n5\n12\n10000000000000"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle_text(env_no_nl), raw=True)

    env_zeros_crlf = "0003\r\n\t0000000000005  \r\n  " + ("0" * 180) + "12\r\n\t00010000000000000"
    suite.add("15_envelope", "leading_zeros_tabs_crlf", env_zeros_crlf, expected=oracle_text(env_zeros_crlf), raw=True)

    env_blanks = "\n\n\t \r\n0002\n   \t\n5\n\n\r\n12   \t"
    suite.add("15_envelope", "blank_separators_eof", env_blanks, expected=oracle_text(env_blanks), raw=True)

    suite.skip(
        "16_recursion",
        "SEQ7 takes only independent scalar queries n up to 1e13 and uses an iterative table build and binary search with no recursive calls or graph depth.",
    )

    memory_queries = [GROUP_POS[j] for j in range(1, BLOCK_COUNT)]
    memory_queries.append(MAX_N)
    suite.add("17_memory", "touch_all_124389_groups", format_case(memory_queries))

    suite.skip(
        "18_precision",
        "SEQ7 defines Golomb's integer self-describing sequence strictly over positive integers with exact integer division and no floating-point rounding.",
    )
    suite.skip(
        "19_collision",
        "SEQ7 stores precomputed prefix sums in contiguous integer arrays indexed by position and performs binary search with no hash table or map container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "SEQ7 has a unique exact integer term A[n] determined by the monotonic sequence definition and involves no greedy choice or approximation heuristic.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases ({report['unique_inputs']} unique), "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
