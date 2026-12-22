#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_TEST_CASES = 20
MAX_ROWS = 100_000_000
MAX_WINDOW = 100_000_000
MAX_QUERIES = 50_000

MAX_INPUT_BYTES = len(f"{MAX_TEST_CASES}\n") + MAX_TEST_CASES * (
    len(f"{MAX_ROWS} 1 {MAX_QUERIES}\n") + MAX_QUERIES * len(f"{MAX_ROWS}\n")
)
MAX_OUTPUT_BYTES = MAX_TEST_CASES * len(f"{MAX_QUERIES} {MAX_QUERIES * (MAX_ROWS - 1)}\n")


def exact_state_dp(row_count, window_size, target_rows):
    max_top = max(1, row_count - window_size + 1)
    states = {1: (0, 0)}
    for target_row in target_rows:
        range_left = max(1, target_row - window_size + 1)
        range_right = min(target_row, max_top)
        next_states = {}
        best_scrolls = min(pair[0] for pair in states.values())
        for pos in range(range_left, range_right + 1):
            best = states.get(pos, (10**9, 10**18))
            for prev_pos, (scrolls, length) in states.items():
                if scrolls <= best_scrolls + 1:
                    candidate = (scrolls + 1, length + abs(pos - prev_pos))
                    if candidate < best:
                        best = candidate
            next_states[pos] = best
        states = next_states
    return min(states.values())


def oracle_case(row_count, window_size, target_rows):
    max_top = max(1, row_count - window_size + 1)
    groups = [(1, 1)]
    index = 0
    total = len(target_rows)
    while index < total and target_rows[index] <= window_size:
        index += 1
    while index < total:
        min_row = target_rows[index]
        max_row = target_rows[index]
        index += 1
        while index < total:
            cand_min = target_rows[index] if target_rows[index] < min_row else min_row
            cand_max = target_rows[index] if target_rows[index] > max_row else max_row
            if cand_max - cand_min < window_size:
                min_row = cand_min
                max_row = cand_max
                index += 1
            else:
                break
        win_left = max(1, max_row - window_size + 1)
        win_right = min(min_row, max_top)
        groups.append((win_left, win_right))
    last_left, last_right = groups[-1]
    dp = {last_left: 0, last_right: 0}
    for group_index in range(len(groups) - 2, -1, -1):
        cur_left, cur_right = groups[group_index]
        next_dp = {}
        for pos in (cur_left, cur_right):
            if pos not in next_dp:
                next_dp[pos] = min(cost + abs(pos - nxt) for nxt, cost in dp.items())
        dp = next_dp
    return len(groups) - 1, dp[1]


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    lines = []
    for _ in range(case_count):
        row_count = int(tokens[cursor])
        window_size = int(tokens[cursor + 1])
        query_count = int(tokens[cursor + 2])
        cursor += 3
        target_rows = [int(tokens[cursor + idx]) for idx in range(query_count)]
        cursor += query_count
        scrolls, length = oracle_case(row_count, window_size, target_rows)
        lines.append(f"{scrolls} {length}\n")
    return "".join(lines)


def format_cases(cases):
    chunks = [f"{len(cases)}\n"]
    for row_count, window_size, target_rows in cases:
        chunks.append(f"{row_count} {window_size} {len(target_rows)}\n")
        if target_rows:
            chunks.append("\n".join(str(row) for row in target_rows) + "\n")
    return "".join(chunks)


def format_single(row_count, window_size, target_rows):
    return format_cases([(row_count, window_size, target_rows)])


assert oracle_case(20, 10, [10, 20]) == (1, 10)
assert oracle_case(20, 10, [10, 7]) == (0, 0)
assert oracle_case(12, 4, [5, 8, 6, 12, 3, 1, 9, 4]) == exact_state_dp(12, 4, [5, 8, 6, 12, 3, 1, 9, 4])
assert oracle_case(5, 10, [1, 5, 3, 2]) == exact_state_dp(5, 10, [1, 5, 3, 2])


def build_suite():
    suite = Suite(
        "SCROLL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = "2\n20 10 2\n10\n20\n20 10 2\n10\n7\n"
    suite.sample(sample)

    suite.add("02_tiny", "zero_queries", format_single(1, 1, []))
    suite.add("02_tiny", "one_by_one_single", format_single(1, 1, [1]))
    suite.add("02_tiny", "one_by_one_repeat", format_single(1, 1, [1, 1, 1]))
    suite.add("02_tiny", "two_rows_unit_window", format_single(2, 1, [2, 1]))
    suite.add("02_tiny", "two_rows_full_window", format_single(2, 2, [2, 1, 2]))
    suite.add("02_tiny", "window_exceeds_rows", format_single(5, 10, [5, 1, 4, 2]))

    suite.add("03_boundary", "window_one_endpoints", format_single(MAX_ROWS, 1, [1, MAX_ROWS, 1]))
    suite.add("03_boundary", "window_equals_rows", format_single(MAX_ROWS, MAX_ROWS, [1, MAX_ROWS, 50_000_000]))
    suite.add("03_boundary", "window_one_less_than_rows", format_single(MAX_ROWS, MAX_ROWS - 1, [MAX_ROWS, 1, MAX_ROWS]))
    suite.add("03_boundary", "exact_initial_edge", format_single(20, 10, [1, 10, 11, 10, 1]))
    suite.add("03_boundary", "bottom_edge_clamp", format_single(20, 10, [20, 19, 11, 10]))
    suite.add("03_boundary", "single_row_at_max", format_single(MAX_ROWS, 1, [MAX_ROWS]))
    suite.add("03_boundary", "single_row_at_min", format_single(MAX_ROWS, 1, [1]))
    suite.add("03_boundary", "window_exceeds_max_rows", format_single(MAX_ROWS - 1, MAX_WINDOW, [1, MAX_ROWS - 1, 42]))
    suite.add("03_boundary", "window_step_exact_k", format_single(100, 10, [10, 20, 30, 40, 50, 1]))

    suite.add("04_structured", "sorted_asc", format_single(1000, 25, list(range(1, 1001, 7))))
    suite.add("04_structured", "sorted_desc", format_single(1000, 25, list(range(1000, 0, -7))))
    suite.add("04_structured", "all_equal_visible", format_single(1000, 25, [25] * 200))
    suite.add("04_structured", "all_equal_far", format_single(1000, 25, [999] * 200))
    suite.add("04_structured", "alternating_edge", format_single(1000, 25, [25, 26] * 150))
    suite.add("04_structured", "zigzag_overlap", format_single(100, 10, [11, 19, 12, 20, 15, 6, 14, 5, 13, 4] * 10))
    suite.add("04_structured", "sawtooth", format_single(500, 15, [((idx * 17) % 500) + 1 for idx in range(250)]))

    suite.add(
        "05_adversarial",
        "max_span_oscillation",
        format_single(MAX_ROWS, 1, [MAX_ROWS if idx % 2 == 0 else 1 for idx in range(20_000)]),
    )
    suite.add(
        "05_adversarial",
        "boundary_wobble",
        format_single(1000, 10, [11, 1, 12, 2, 13, 3, 14, 4, 15, 5] * 50),
    )
    suite.add(
        "05_adversarial",
        "near_miss_span",
        format_single(1000, 10, [100, 109, 110, 109, 100, 99, 108, 109, 118, 109] * 40),
    )
    suite.add(
        "05_adversarial",
        "long_visible_then_jump",
        format_single(MAX_ROWS, 500, [((idx * 37) % 500) + 1 for idx in range(10_000)] + [MAX_ROWS, 1, MAX_ROWS]),
    )

    def make_random_block(rng, per_seed):
        case_count = 10
        per_case = per_seed // case_count
        cases = []
        for idx in range(case_count):
            mode = idx % 5
            if mode == 0:
                row_count = rng.randint(1, 20)
                window_size = rng.randint(1, row_count + 3)
            elif mode == 1:
                row_count = rng.randint(10, 500)
                window_size = rng.randint(1, 40)
            elif mode == 2:
                row_count = rng.randint(1000, 100_000)
                window_size = rng.randint(1, 5000)
            elif mode == 3:
                row_count = MAX_ROWS
                window_size = rng.choice([1, 2, 10, 1000, 50_000_000, MAX_ROWS - 1, MAX_ROWS])
            else:
                row_count = rng.randint(20, 200)
                window_size = rng.randint(2, 15)
            rows = []
            cur = rng.randint(1, row_count)
            for _ in range(per_case):
                if mode == 4 and rng.random() < 0.7:
                    cur = max(1, min(row_count, cur + rng.randint(-window_size - 2, window_size + 2)))
                else:
                    cur = rng.randint(1, row_count)
                rows.append(cur)
            cases.append((row_count, window_size, rows))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    all_len3 = [(4, 2, list(seq)) for seq in itertools.product(range(1, 5), repeat=3)]
    for part in range(4):
        chunk = all_len3[part * 16:(part + 1) * 16]
        suite.add("07_exhaustive", f"n4_k2_m3_p{part}", format_cases(chunk))

    all_len2 = [(5, 3, list(seq)) for seq in itertools.product(range(1, 6), repeat=2)]
    suite.add("07_exhaustive", "n5_k3_m2_p0", format_cases(all_len2[:13]))
    suite.add("07_exhaustive", "n5_k3_m2_p1", format_cases(all_len2[13:]))

    max_input_rows = [MAX_ROWS if idx % 2 == 0 else MAX_ROWS - 1 for idx in range(MAX_QUERIES)]
    max_input_text = format_cases([(MAX_ROWS, 1, max_input_rows)] * MAX_TEST_CASES)
    suite.add("08_max_input", "full_20x50000_9digit", max_input_text)

    max_out_rows = [MAX_ROWS if idx % 2 == 0 else 1 for idx in range(MAX_QUERIES)]
    max_out_text = format_cases([(MAX_ROWS, 1, max_out_rows)] * MAX_TEST_CASES)
    suite.add("09_max_output", "full_20x50000_max_dist", max_out_text)

    suite.add("10_format", "blank_lines", "\n2\n\n20 10 2\n\n10\n\n20\n\n20 10 2\n10\n7\n\n")
    suite.add("10_format", "spare_spaces", "  2  \n  20   10    2  \n   10 \n  20   \n 20\t10\t2\n\t10\n7\t\n")
    suite.add("10_format", "crlf_lines", sample.replace("\n", "\r\n"), expected=oracle(sample), raw=True)
    suite.add("10_format", "rows_on_one_line", "2\n20 10 2 10 20\n20 10 2 10 7\n")

    mixed_state_cases = []
    for idx in range(MAX_TEST_CASES):
        if idx % 4 == 0:
            mixed_state_cases.append((MAX_ROWS, 1, [MAX_ROWS, 1, MAX_ROWS, 1]))
        elif idx % 4 == 1:
            mixed_state_cases.append((5, 5, [5, 1]))
        elif idx % 4 == 2:
            mixed_state_cases.append((100, 10, []))
        else:
            mixed_state_cases.append((30, 5, [15, 19, 20, 16, 1]))
    suite.add("11_state", "mixed_20_cases", format_cases(mixed_state_cases))

    suite.add("12_numeric", "overflow_32bit", format_single(MAX_ROWS, 1, [MAX_ROWS if idx % 2 == 0 else 1 for idx in range(60)]))
    suite.add("12_numeric", "overflow_uint32", format_single(MAX_ROWS, 1, [MAX_ROWS if idx % 2 == 0 else 1 for idx in range(100)]))
    suite.add("12_numeric", "window_two_extremes", format_single(MAX_ROWS, 2, [MAX_ROWS if idx % 2 == 0 else 1 for idx in range(500)]))
    suite.add("12_numeric", "max_n_minus_k_offset", format_single(MAX_ROWS, MAX_ROWS - 2, [MAX_ROWS, 1, MAX_ROWS - 1, 2]))

    long_run_rows = [1 + ((idx * 3) % 100) + ((idx // 4) % 2) * 50_000_000 for idx in range(MAX_QUERIES)]
    suite.add("13_long_run", "twenty_max_m_jumps", format_cases([(MAX_ROWS, 5, long_run_rows)] * MAX_TEST_CASES))

    alt_case = [MAX_ROWS - 1 if idx % 2 == 0 else 1 for idx in range(MAX_QUERIES)]
    extreme_cases = [(MAX_ROWS, 1, alt_case)] + [(MAX_ROWS, 1, max_out_rows)] * (MAX_TEST_CASES - 1)
    suite.add("14_extreme", "combined_max_all", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", sample.rstrip("\n"), expected=oracle(sample), raw=True)
    suite.add("15_envelope", "leading_zeros", "0002\n00020 00010 00002\n00010\n00020\n00020 00010 00002\n00010\n00007\n")
    suite.add("15_envelope", "tabs_crlf_trailing", "2 \t\r\n\r\n020\t010\t002  \r\n10 \r\n20\t\r\n20 10 2\r\n10\r\n7  ", expected=oracle(sample), raw=True)
    suite.add("15_envelope", "blank_separators_eof", "\n\n1\n\n\n100000000 100000000 1\n\n00100000000   ", expected="0 0\n", raw=True)

    suite.skip("16_recursion", "Pure iterative single-pass greedy scan over row numbers; no graph, tree, or recursion appears in the statement.")
    suite.skip("17_memory", "Algorithm uses constant O(1) memory beyond fixed I/O chunk buffers; the statement needs no array storing all rows.")
    suite.skip("18_precision", "All inputs, window indices, scroll counts, and scroll lengths are exact integers; no floating point or rounding occurs.")
    suite.skip("19_collision", "Sequential streaming interval intersection uses no hash table, set, or key lookup container that can suffer collisions.")

    suite.add(
        "20_heuristic_trap",
        "put_row_at_top_fails",
        format_cases([
            (100, 10, [15, 11, 20, 15]),
            (100, 10, [20, 11, 15, 6, 10]),
            (100, 10, [15, 24, 16, 25, 1]),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "sorting_rows_fails",
        format_cases([
            (50, 10, [50, 1, 50, 1, 50]),
            (50, 10, [11, 21, 11, 21, 11]),
            (50, 10, [40, 2, 35, 5, 45]),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "left_vs_right_clamp",
        format_cases([
            (100, 10, [15, 24, 1, 10, 11]),
            (100, 10, [50, 41, 45, 54, 46, 37]),
            (20, 10, [19, 10, 19, 10, 19]),
        ]),
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
