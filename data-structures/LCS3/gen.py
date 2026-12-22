#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_VALUE = 10000
MAX_INPUT_BYTES = len("1000000\n") + 1000000 * 6 + len("5000\n") + 5000 * len("5 10000 10000 10000 10000 10000\n")
MAX_OUTPUT_BYTES = 5000 * len("5 10000 10000 10000 10000 10000\n")

LOW_MASK = (1, 3, 15, 255, 65535)
SHIFT_BY_POS = (1, 2, 4, 8, 16)
MASK_BITS = [tuple(idx for idx in range(5) if mask & (1 << idx)) for mask in range(32)]
MASK_LEN = [len(bits) for bits in MASK_BITS]


def oracle(text):
    tokens = text.split()
    cursor = 0
    main_len = int(tokens[cursor])
    cursor += 1
    main_seq = [int(tok) for tok in tokens[cursor:cursor + main_len]]
    cursor += main_len
    query_count = int(tokens[cursor])
    cursor += 1

    queries = []
    query_lens = []
    active = {}
    in_active = []
    reachable = [1] * query_count

    for query_idx in range(query_count):
        query_len = int(tokens[cursor])
        cursor += 1
        query_vals = [int(tok) for tok in tokens[cursor:cursor + query_len]]
        cursor += query_len
        queries.append(query_vals)
        query_lens.append(query_len)
        flags = [True] * query_len
        for pos_idx in range(query_len):
            active.setdefault(query_vals[pos_idx], []).append((query_idx, pos_idx))
        in_active.append(flags)

    for value in main_seq:
        pending = active.pop(value, None)
        if not pending:
            continue
        by_query = {}
        for query_idx, pos_idx in pending:
            in_active[query_idx][pos_idx] = False
            by_query.setdefault(query_idx, []).append(pos_idx)
        for query_idx, pos_list in by_query.items():
            pos_list.sort(reverse=True)
            state = reachable[query_idx]
            min_changed = 99
            for pos_idx in pos_list:
                updated = state | ((state & LOW_MASK[pos_idx]) << SHIFT_BY_POS[pos_idx])
                if updated != state:
                    state = updated
                    if pos_idx < min_changed:
                        min_changed = pos_idx
            if min_changed < 99:
                reachable[query_idx] = state
                query_vals = queries[query_idx]
                flags = in_active[query_idx]
                for next_idx in range(min_changed + 1, query_lens[query_idx]):
                    if not flags[next_idx]:
                        flags[next_idx] = True
                        active.setdefault(query_vals[next_idx], []).append((query_idx, next_idx))

    out_lines = []
    for query_idx in range(query_count):
        state = reachable[query_idx]
        query_vals = queries[query_idx]
        best_len = 0
        best_seq = ()
        limit = 1 << query_lens[query_idx]
        for mask in range(1, limit):
            if state & (1 << mask):
                sub_len = MASK_LEN[mask]
                if sub_len >= best_len:
                    cand = tuple(query_vals[idx] for idx in MASK_BITS[mask])
                    if sub_len > best_len or cand < best_seq:
                        best_len = sub_len
                        best_seq = cand
        if best_len == 0:
            out_lines.append("0")
        else:
            out_lines.append(str(best_len) + " " + " ".join(str(val) for val in best_seq))
    return "\n".join(out_lines) + "\n"


def dp_reference(main_seq, query_seq):
    main_len = len(main_seq)
    query_len = len(query_seq)
    best = [[() for _ in range(query_len + 1)] for _ in range(main_len + 1)]
    for main_idx in range(1, main_len + 1):
        for query_idx in range(1, query_len + 1):
            if main_seq[main_idx - 1] == query_seq[query_idx - 1]:
                cand = best[main_idx - 1][query_idx - 1] + (main_seq[main_idx - 1],)
            else:
                left = best[main_idx - 1][query_idx]
                up = best[main_idx][query_idx - 1]
                if len(left) > len(up):
                    cand = left
                elif len(up) > len(left):
                    cand = up
                else:
                    cand = left if left < up else up
            best[main_idx][query_idx] = cand
    return best[main_len][query_len]


def self_check():
    sample_in = (
        "10\n"
        "5 1 4 3 2 6 5 5 0 7\n"
        "5\n"
        "1 5\n"
        "1 10\n"
        "4 5 0 4 7\n"
        "5 4 1 2 3 5\n"
        "5 2 6 5 0 7\n"
    )
    sample_out = (
        "1 5\n"
        "0\n"
        "3 5 0 7\n"
        "3 1 2 5\n"
        "5 2 6 5 0 7\n"
    )
    assert oracle(sample_in) == sample_out
    assert dp_reference([2, 10], [10, 2]) == (2,)
    assert oracle("2\n2 10\n1\n2 10 2\n") == "1 2\n"
    assert oracle("5\n1 1 1 1 1\n1\n5 1 1 1 1 1\n") == "5 1 1 1 1 1\n"
    assert oracle("4\n2 3 4 1\n1\n4 1 2 3 4\n") == "3 2 3 4\n"


def format_case(main_seq, queries):
    lines = [str(len(main_seq)), " ".join(str(val) for val in main_seq), str(len(queries))]
    for query in queries:
        if query:
            lines.append(str(len(query)) + " " + " ".join(str(val) for val in query))
        else:
            lines.append("0")
    return "\n".join(lines) + "\n"


def make_random_block(rng, per_seed):
    mode = rng.randrange(4)
    if mode == 0:
        alphabet = rng.randint(2, 5)
        main_len = rng.randint(1, 250)
    elif mode == 1:
        alphabet = rng.randint(6, 25)
        main_len = rng.randint(20, 600)
    elif mode == 2:
        alphabet = rng.randint(26, 200)
        main_len = rng.randint(50, 1000)
    else:
        alphabet = MAX_VALUE + 1
        main_len = rng.randint(50, 1500)
    main_seq = [rng.randrange(alphabet) for _ in range(main_len)]
    queries = []
    for _ in range(per_seed):
        query_len = rng.randint(0, 5)
        query = [rng.randrange(alphabet) for _ in range(query_len)]
        queries.append(query)
    return format_case(main_seq, queries)


def make_exhaustive_cases():
    out = []
    queries_3 = [[]]
    for length in range(1, 4):
        total = 3 ** length
        for code in range(total):
            seq = []
            cur = code
            for _ in range(length):
                seq.append(cur % 3)
                cur //= 3
            queries_3.append(seq)
    for idx, main_seq in enumerate(([0, 1, 2, 1, 0], [2, 1, 0, 2, 1], [0, 0, 1, 1, 2], [1, 0, 2])):
        out.append((f"tri{idx}", format_case(main_seq, queries_3)))

    queries_2 = [[]]
    for length in range(1, 4):
        for code in range(1 << length):
            queries_2.append([(code >> bit) & 1 for bit in range(length)])
    for code in range(16):
        main_seq = [(code >> bit) & 1 for bit in range(4)]
        out.append((f"bin{code:02d}", format_case(main_seq, queries_2)))
    return out


def build_suite():
    self_check()
    suite = Suite(
        "LCS3",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_in = (
        "10\n"
        "5 1 4 3 2 6 5 5 0 7\n"
        "5\n"
        "1 5\n"
        "1 10\n"
        "4 5 0 4 7\n"
        "5 4 1 2 3 5\n"
        "5 2 6 5 0 7\n"
    )
    suite.sample(sample_in)

    suite.add("02_tiny", "min_empty_query", format_case([0], [[]]))
    suite.add("02_tiny", "min_match", format_case([0], [[0]]))
    suite.add("02_tiny", "min_miss", format_case([0], [[1]]))
    suite.add("02_tiny", "single_main_all_lens", format_case(
        [10000],
        [[], [10000], [10000, 10000], [9999, 10000, 9999], [10000] * 4, [10000] * 5],
    ))

    suite.add("03_boundary", "endpoints", format_case(
        [0, 10000, 1, 9999, 0, 10000],
        [[], [0], [10000], [0, 10000], [10000, 0], [0, 0, 10000, 10000], [1, 9999, 10000, 0, 1]],
    ))
    suite.add("03_boundary", "numeric_order", format_case(
        [2, 10, 100, 1000, 9, 99, 999, 10000],
        [[10, 2], [100, 9], [1000, 99, 2], [10000, 999, 100, 10, 2], [9, 10, 2, 1000, 100]],
    ))
    suite.add("03_boundary", "first_last_positions", format_case(
        [7] + [3] * 100 + [8],
        [[7, 8], [8, 7], [7, 7], [8, 8], [7, 3, 3, 3, 8], [7, 3, 8, 7, 8]],
    ))
    suite.add("03_boundary", "max_value_only", format_case(
        [10000] * 25,
        [[10000] * k for k in range(6)],
    ))

    suite.add("04_structured", "all_equal", format_case(
        [42] * 200,
        [[42] * k for k in range(6)] + [[41, 42, 43, 42, 41], [0, 10000, 42, 42, 42]],
    ))
    suite.add("04_structured", "sorted_asc", format_case(
        list(range(500)),
        [[499, 0, 1, 2, 3], [10, 20, 30, 40, 50], [50, 40, 30, 20, 10], [495, 496, 497, 498, 499]],
    ))
    suite.add("04_structured", "sorted_desc", format_case(
        list(range(499, -1, -1)),
        [[0, 1, 2, 3, 4], [499, 498, 497, 496, 495], [50, 40, 30, 20, 10], [10, 20, 30, 40, 50]],
    ))
    suite.add("04_structured", "alternating", format_case(
        [idx & 1 for idx in range(1000)],
        [[0, 1, 0, 1, 0], [1, 0, 1, 0, 1], [0, 0, 0, 0, 0], [1, 1, 1, 1, 1], [1, 0, 0, 1, 1]],
    ))
    suite.add("04_structured", "clustered", format_case(
        [5] * 200 + [2] * 200 + [8] * 200 + [1] * 200 + [9] * 200,
        [[5, 2, 8, 1, 9], [9, 1, 8, 2, 5], [5, 5, 2, 2, 8], [2, 1, 9, 5, 8], [1, 2, 5, 8, 9]],
    ))
    shuffled_distinct = list(range(MAX_VALUE + 1))
    random.Random(20261222).shuffle(shuffled_distinct)
    suite.add("04_structured", "all_distinct_shuffled", format_case(
        shuffled_distinct,
        [shuffled_distinct[:5], shuffled_distinct[-5:], [0, 1, 2, 3, 4], [10000, 9999, 9998, 9997, 9996]],
    ))

    suite.add("05_adversarial", "clustered_reverse_queries", format_case(
        [0] * 100000 + [1] * 100000 + [2] * 100000 + [3] * 100000 + [4] * 100000,
        [[4, 3, 2, 1, 0]] * 2500 + [[3, 2, 1, 0, 4]] * 2500,
    ))
    suite.add("05_adversarial", "tie_heavy", format_case(
        [1, 2, 3, 4, 5] * 2000,
        [[5, 4, 3, 2, 1], [4, 3, 2, 1, 5], [3, 5, 2, 4, 1], [5, 1, 4, 2, 3]] * 200,
    ))
    suite.add("05_adversarial", "all_same_val_full_queries", format_case(
        [10000] * 200000,
        [[10000] * 5] * 5000,
    ))
    suite.add("05_adversarial", "duplicate_shortage", format_case(
        [5, 5, 5, 1, 2, 3, 5],
        [[5] * 5, [5, 5, 5, 5, 1], [1, 5, 2, 5, 3], [5, 1, 5, 2, 5], [5, 5, 5, 5, 2]],
    ))
    suite.add("05_adversarial", "absent_values", format_case(
        [100] * 50000,
        [[idx, idx + 1, idx + 2, idx + 3, idx + 4] for idx in range(200, 5200)],
    ))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_text = format_case([10000] * 1000000, [[10000] * 5] * 5000)
    assert len(max_in_text.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "exact_max_bytes", max_in_text)

    max_out_text = format_case([10000] * 5, [[10000] * 5] * 5000)
    suite.add("09_max_output", "exact_max_output", max_out_text)

    suite.add("10_format", "multiline_main", (
        "5\n5\n\n1\n\n4\n3\n2\n3\n\n1 5\n\n3 4 3 2\n\n0\n"
    ), raw=True)
    suite.add("10_format", "crlf_extra_spaces", (
        "6\r\n  10   2   100   0   10000   7  \r\n"
        "4\r\n"
        "  2   10   2  \r\n"
        "  0  \r\n"
        "  3   0   10000   7  \r\n"
        "  5   10000   100   10   2   0  \r\n"
    ), raw=True)
    suite.add("10_format", "ragged_main_lines", (
        "10\n5\n1 4 3\n2 6\n5 5 0 7\n3\n4 5 0 4 7\n0\n5 2 6 5 0 7\n"
    ), raw=True)

    suite.add("11_state", "repeated_mixed", format_case(
        [0, 5, 1, 4, 2, 3, 10000, 9999, 5, 0],
        [
            [5, 4, 3, 2, 1],
            [],
            [10000],
            [0, 5, 1, 4, 2],
            [],
            [8888, 7777, 6666],
            [5, 4, 3, 2, 1],
            [9999, 0],
            [0, 0],
            [0, 0, 0],
        ] * 50,
    ))

    suite.add("12_numeric", "zero_and_max", format_case(
        [0, 10000, 0, 10000, 0],
        [[0], [0, 0], [0, 0, 0], [0, 0, 0, 0], [10000, 0, 10000, 0], [0, 10000, 0, 10000, 0]],
    ))
    suite.add("12_numeric", "digit_width_lex", format_case(
        [0, 1, 2, 9, 10, 11, 99, 100, 999, 1000, 9999, 10000],
        [
            [10000, 9999, 1000, 999, 100],
            [11, 10, 9, 2, 1],
            [100, 10, 2, 9, 0],
            [999, 99, 9, 1, 0],
        ],
    ))
    suite.add("12_numeric", "sentinel_edge_100k", format_case(
        [1] * 99999 + [10000],
        [[10000], [1, 10000], [10000, 1], [1, 1, 1, 1, 10000], [1, 1, 1, 10000, 1]],
    ))

    long_run_main = [0] * 200000 + [1] * 200000 + [2] * 200000 + [3] * 200000 + [4] * 200000
    long_run_queries = [[4, 3, 2, 1, 0], [4, 2, 3, 1, 0], [3, 4, 1, 2, 0], [2, 4, 0, 3, 1], [4, 1, 3, 0, 2]] * 1000
    suite.add("13_long_run", "clustered_million_max_queries", format_case(long_run_main, long_run_queries))

    extreme_main = [10000] * 999995 + [9999, 10000, 9999, 10000, 10000]
    extreme_queries = [[10000] * 5] * 5000
    suite.add("14_extreme", "combined_maxima", format_case(extreme_main, extreme_queries))

    suite.add("15_envelope", "no_trailing_newline", (
        "5\n5 1 4 3 2\n2\n3 4 3 2\n1 9"
    ), raw=True)
    suite.add("15_envelope", "leading_zeros_tabs_crlf", (
        "\r\n00006\r\n"
        "\t0005\t00000\t10000\t0002\t0009\t00010\t  \r\n"
        "0003\r\n"
        "  0002\t00010\t00002  \r\n"
        "  00000  \r\n"
        "  0004\t00005\t00000\t10000\t00001  \r\n"
    ), raw=True)
    suite.add("15_envelope", "blank_separators_only", (
        "\n\n4\n\n10 20 30 40\n\n2\n\n2 20 40\n\n1 99\n\n"
    ), raw=True)

    suite.skip(
        "16_recursion",
        "The problem specifies flat sequences with query length M <= 5 and no trees or recursive graph structure, so iterative bitmask DP needs zero recursion.",
    )

    mem_main = [idx % (MAX_VALUE + 1) for idx in range(1000000)]
    mem_queries = [[(idx * 37 + k * 101) % (MAX_VALUE + 1) for k in range(5)] for idx in range(5000)]
    suite.add("17_memory", "max_main_all_buckets", format_case(mem_main, mem_queries))

    suite.skip(
        "18_precision",
        "The statement defines only non-negative integers in 0..10000 with exact subsequence equality and no floating-point values, ratios, or rounding.",
    )
    suite.skip(
        "19_collision",
        "Values lie in the dense integer range 0..10000 and are indexed directly by flat array offset without any hash table or hash container.",
    )

    suite.add("20_heuristic_trap", "greedy_earliest_fails", format_case(
        [2, 3, 4, 1],
        [[1, 2, 3, 4], [4, 1, 2, 3], [1, 4, 2, 3]],
    ))
    suite.add("20_heuristic_trap", "greedy_smallest_fails", format_case(
        [1, 9, 8, 7, 6],
        [[9, 8, 7, 6, 1], [6, 9, 8, 7, 1]],
    ))
    suite.add("20_heuristic_trap", "greedy_earlier_query_fails", format_case(
        [5, 1, 4, 3, 2],
        [[5, 1, 4, 2, 3], [4, 5, 1, 2, 3], [5, 4, 1, 3, 2]],
    ))

    report = suite.write()
    print(
        f"LCS3 generated level={report['suite_level']} cases={report['case_count']} "
        f"unique={report['unique_inputs']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']} "
        f"total_bytes={report['total_input_bytes'] + report['total_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
