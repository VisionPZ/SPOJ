#!/usr/bin/env python3
from bisect import bisect_right
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


MAX_VALUE = 10**15
MAX_CASES = 200
MAX_TOTAL_ITEMS = 17
MAX_INPUT_BYTES = 62200
MAX_OUTPUT_BYTES = 8800


def solve_single_oracle(borrow_amounts, lend_amounts, span_length):
    outcomes = [0]
    for amount in borrow_amounts:
        outcomes.extend([current + amount for current in outcomes])
    for amount in lend_amounts:
        outcomes.extend([current - amount for current in outcomes])
    outcomes.sort()
    max_diff = span_length - 1
    best_count = 0
    best_start = outcomes[0]
    prev_val = None
    for index, start_val in enumerate(outcomes):
        if start_val == prev_val:
            continue
        prev_val = start_val
        right_pos = bisect_right(outcomes, start_val + max_diff)
        count = right_pos - index
        if count > best_count:
            best_count = count
            best_start = start_val
    return best_start, best_start + max_diff, best_count


def oracle(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    lines = []
    while pos < total:
        n_count = int(tokens[pos])
        m_count = int(tokens[pos + 1])
        pos += 2
        borrow_amounts = [int(tokens[pos + i]) for i in range(n_count)]
        pos += n_count
        lend_amounts = [int(tokens[pos + i]) for i in range(m_count)]
        pos += m_count
        span_length = int(tokens[pos])
        pos += 1
        start_val, end_val, ways = solve_single_oracle(borrow_amounts, lend_amounts, span_length)
        lines.append(f"{start_val} {end_val} {ways}")
    return "\n".join(lines) + ("\n" if lines else "")


def fmt_case(borrow_amounts, lend_amounts, span_length, sep="\n"):
    parts = [f"{len(borrow_amounts)} {len(lend_amounts)}"]
    if borrow_amounts:
        parts.append(" ".join(str(v) for v in borrow_amounts))
    if lend_amounts:
        parts.append(" ".join(str(v) for v in lend_amounts))
    parts.append(str(span_length))
    return sep.join(parts)


def run_asserts():
    assert solve_single_oracle([1, 2], [], 1) == (0, 0, 1)
    assert solve_single_oracle([5, 6, 9, 9], [2], 5) == (11, 15, 9)
    assert solve_single_oracle([], [7], 5) == (-7, -3, 1)
    assert solve_single_oracle([0, 0], [0], 1) == (0, 0, 8)
    assert solve_single_oracle([5], [5], 1) == (0, 0, 2)


def make_random_block(rng, per_seed):
    cases = []
    case_count = 14
    for idx in range(case_count):
        if idx < 4:
            total = rng.randint(0, 12)
            value_cap = rng.choice([10, 100, 10000, MAX_VALUE])
        elif idx < 11:
            total = rng.randint(10, 15)
            value_cap = rng.choice([5, 50, 10**6, 10**12, MAX_VALUE])
        else:
            total = rng.randint(15, 17)
            value_cap = rng.choice([1, 1000, 10**9, MAX_VALUE])
        n_count = rng.randint(0, total)
        m_count = total - n_count
        borrow_amounts = [rng.randint(0, value_cap) for _ in range(n_count)]
        lend_amounts = [rng.randint(0, value_cap) for _ in range(m_count)]
        span_choice = rng.randint(0, 3)
        if span_choice == 0:
            span = 1
        elif span_choice == 1:
            span = rng.randint(1, max(1, value_cap // 2))
        elif span_choice == 2:
            span = rng.randint(1, max(1, value_cap * 3))
            if span > MAX_VALUE:
                span = MAX_VALUE
        else:
            span = rng.randint(1, MAX_VALUE)
        cases.append(fmt_case(borrow_amounts, lend_amounts, span))
    return "\n".join(cases)


def make_exhaustive_blocks():
    chunk = []
    chunks = []
    for total in range(0, 4):
        for n_count in range(0, total + 1):
            m_count = total - n_count
            def rec_borrow(pos, acc_b):
                if pos == n_count:
                    def rec_lend(lpos, acc_l):
                        if lpos == m_count:
                            for span in (1, 2, 3):
                                chunk.append(fmt_case(acc_b, acc_l, span))
                                if len(chunk) == 150:
                                    chunks.append((f"e{len(chunks):02d}", "\n".join(chunk)))
                                    chunk.clear()
                            return
                        for val in (0, 1, 2):
                            rec_lend(lpos + 1, acc_l + [val])
                    rec_lend(0, [])
                    return
                for val in (0, 1, 2):
                    rec_borrow(pos + 1, acc_b + [val])
            rec_borrow(0, [])
    if chunk:
        chunks.append((f"e{len(chunks):02d}", "\n".join(chunk)))
    return chunks


def build_suite():
    run_asserts()
    suite = Suite(
        "DCD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2 0\n1 2\n1\n4 1\n5 6 9 9\n2\n5")

    suite.add("02_tiny", "zero_empty_d1", fmt_case([], [], 1))
    suite.add("02_tiny", "zero_empty_d5", fmt_case([], [], 5))
    suite.add("02_tiny", "single_borrow_zero", fmt_case([0], [], 1))
    suite.add("02_tiny", "single_lend_zero", fmt_case([], [0], 3))
    suite.add("02_tiny", "single_borrow_pos", fmt_case([7], [], 1))
    suite.add("02_tiny", "single_lend_d1", fmt_case([], [7], 1))
    suite.add("02_tiny", "single_lend_d5", fmt_case([], [7], 5))
    suite.add("02_tiny", "cancel_pair", fmt_case([5], [5], 1))

    suite.add("03_boundary", "single_borrow_max", fmt_case([MAX_VALUE], [], 1))
    suite.add("03_boundary", "single_lend_max", fmt_case([], [MAX_VALUE], MAX_VALUE))
    suite.add("03_boundary", "all_zeros_borrow_17", fmt_case([0] * 17, [], 1))
    suite.add("03_boundary", "all_zeros_lend_17", fmt_case([], [0] * 17, MAX_VALUE))
    suite.add("03_boundary", "all_max_borrow_d1", fmt_case([MAX_VALUE] * 17, [], 1))
    suite.add("03_boundary", "all_max_borrow_dmax", fmt_case([MAX_VALUE] * 17, [], MAX_VALUE))
    suite.add("03_boundary", "all_max_lend_d1", fmt_case([], [MAX_VALUE] * 17, 1))
    suite.add("03_boundary", "all_max_lend_dmax", fmt_case([], [MAX_VALUE] * 17, MAX_VALUE))
    suite.add("03_boundary", "split_max_d1", fmt_case([MAX_VALUE] * 9, [MAX_VALUE] * 8, 1))
    suite.add("03_boundary", "span_off_by_one", "\n".join([
        fmt_case([10, 20, 40], [], 10),
        fmt_case([10, 20, 40], [], 11),
        fmt_case([10, 20, 40], [], 9),
        fmt_case([MAX_VALUE, MAX_VALUE - 1], [], MAX_VALUE),
        fmt_case([MAX_VALUE, MAX_VALUE - 1], [], MAX_VALUE - 1),
    ]))

    suite.add("04_structured", "ascending_borrow_17", fmt_case(list(range(1, 18)), [], 10))
    suite.add("04_structured", "descending_borrow_17", fmt_case(list(range(17, 0, -1)), [], 10))
    suite.add("04_structured", "ascending_mixed", fmt_case(list(range(1, 10)), list(range(10, 18)), 15))
    suite.add("04_structured", "powers_of_two", fmt_case([1 << i for i in range(17)], [], 1000))
    suite.add("04_structured", "all_equal_small", "\n".join([
        fmt_case([5] * 17, [], 1),
        fmt_case([5] * 17, [], 5),
        fmt_case([5] * 17, [], 6),
        fmt_case([5] * 17, [], 10),
    ]))
    suite.add("04_structured", "alternating_zero_max", fmt_case(
        [0 if i % 2 == 0 else MAX_VALUE for i in range(9)],
        [0 if i % 2 == 1 else MAX_VALUE for i in range(8)],
        MAX_VALUE,
    ))
    suite.add("04_structured", "symmetric_pow2", fmt_case([1 << i for i in range(8)], [1 << i for i in range(8)], 32))

    suite.add("05_adversarial", "tie_break_earlier_start", "\n".join([
        fmt_case([1, 2, 4, 8], [], 2),
        fmt_case([10, 20, 30], [10, 20, 30], 1),
        fmt_case([5, 5, 5, 5], [5, 5], 1),
    ]))
    suite.add("05_adversarial", "duplicate_left_edge", "\n".join([
        fmt_case([3, 3, 3, 10, 11], [], 2),
        fmt_case([0, 0, 1, 2, 2, 100], [1, 2], 3),
    ]))
    suite.add("05_adversarial", "exact_endpoint_diff", "\n".join([
        fmt_case([1, 4, 5, 9, 10], [], 5),
        fmt_case([1, 4, 5, 9, 10], [], 4),
        fmt_case([10**14, 2 * 10**14, 5 * 10**14], [10**14], 10**14),
        fmt_case([10**14, 2 * 10**14, 5 * 10**14], [10**14], 10**14 + 1),
    ]))
    suite.add("05_adversarial", "negative_tie_break", "\n".join([
        fmt_case([], [1, 2, 4, 8], 1),
        fmt_case([5], [10, 20], 5),
        fmt_case([3, 3], [6, 6], 1),
    ]))
    suite.add("05_adversarial", "near_equal_interleave", fmt_case(
        [MAX_VALUE - i for i in range(9)],
        [MAX_VALUE - 9 - i for i in range(8)],
        MAX_VALUE // 2,
    ))
    suite.add("05_adversarial", "dense_cluster_gaps", fmt_case(
        [1, 2, 3, 10**12, 10**12 + 1, 10**12 + 2, 10**12 + 3, 10**14],
        [1, 2, 3, 10**12, 10**12 + 1, 10**12 + 2],
        10,
    ))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_blocks)

    max_in_cases = []
    for idx in range(MAX_CASES):
        if idx % 2 == 0:
            max_in_cases.append(fmt_case([MAX_VALUE] * 17, [], MAX_VALUE))
        else:
            max_in_cases.append(fmt_case([], [MAX_VALUE] * 17, MAX_VALUE))
    suite.add("08_max_input", "max_200_cases", "\n".join(max_in_cases))

    max_out_cases = []
    for idx in range(MAX_CASES):
        vals = [MAX_VALUE - (idx % 10)] * 17
        max_out_cases.append(fmt_case([], vals, MAX_VALUE - (idx % 7)))
    suite.add("09_max_output", "max_200_outputs", "\n".join(max_out_cases))

    suite.add("10_format", "one_per_line", "4 2\n5\n6\n9\n9\n2\n3\n5\n")
    suite.add("10_format", "blank_lines_spaces", "\n  2   0  \n\n  1\t2\n\n  1  \n\n  4 1 \n 5  6\n 9  9 \n 2 \n 5 \n")
    suite.add("10_format", "mixed_wrapping", "3 3\n1 2\n3\n4\n5 6\n7\n")

    state_block_a = fmt_case([MAX_VALUE] * 17, [], MAX_VALUE)
    state_block_b = fmt_case([], [], 1)
    state_block_c = fmt_case([], [MAX_VALUE] * 17, 1)
    state_block_d = fmt_case([0] * 17, [], 5)
    state_block_e = fmt_case([5, 6, 9, 9], [2], 5)
    suite.add("11_state", "mixed_extremes_repeat", "\n".join(
        [state_block_a, state_block_b, state_block_c, state_block_d, state_block_e] * 4
    ))
    suite.add("11_state", "identical_repeat_20", "\n".join([fmt_case([5, 6, 9, 9], [2], 5)] * 20))

    suite.add("12_numeric", "max_pos_and_neg_sums", "\n".join([
        fmt_case([MAX_VALUE] * 17, [], 1),
        fmt_case([MAX_VALUE] * 17, [], MAX_VALUE),
        fmt_case([], [MAX_VALUE] * 17, 1),
        fmt_case([], [MAX_VALUE] * 17, MAX_VALUE),
    ]))
    suite.add("12_numeric", "above_int32_edges", "\n".join([
        fmt_case([2**31 - 1, 2**31, 2**32], [2**31 - 1, 2**31], 2**31),
        fmt_case([10**12, 10**13, 10**14, 10**15], [10**12, 10**13], 10**15),
    ]))
    suite.add("12_numeric", "near_1e15_minus_1", "\n".join([
        fmt_case([MAX_VALUE - 1] * 17, [], MAX_VALUE - 1),
        fmt_case([], [MAX_VALUE - 1] * 17, MAX_VALUE),
    ]))

    import random
    long_rng = random.Random(20269991)
    long_cases = []
    for _ in range(MAX_CASES):
        n_count = long_rng.randint(6, 11)
        m_count = MAX_TOTAL_ITEMS - n_count
        borrow_amounts = [long_rng.randint(1, MAX_VALUE) for _ in range(n_count)]
        lend_amounts = [long_rng.randint(1, MAX_VALUE) for _ in range(m_count)]
        span = long_rng.randint(MAX_VALUE // 4, MAX_VALUE)
        long_cases.append(fmt_case(borrow_amounts, lend_amounts, span))
    suite.add("13_long_run", "random_max17_x200", "\n".join(long_cases))

    extreme_rng = random.Random(20269997)
    extreme_cases = []
    for idx in range(MAX_CASES):
        n_count = 8 if idx % 2 == 0 else 0
        m_count = MAX_TOTAL_ITEMS - n_count
        borrow_amounts = [MAX_VALUE - extreme_rng.randint(0, 500000) for _ in range(n_count)]
        lend_amounts = [MAX_VALUE - extreme_rng.randint(0, 500000) for _ in range(m_count)]
        span = MAX_VALUE - extreme_rng.randint(0, 1000)
        extreme_cases.append(fmt_case(borrow_amounts, lend_amounts, span))
    suite.add("14_extreme", "combined_max_interleave_x200", "\n".join(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "2 0\n1 2\n1\n4 1\n5 6 9 9\n2\n5", expected="0 0 1\n11 15 9\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "002 000\n00001 00002\n00001\n00004 00001\n005 006 009 009\n0002\n0005\n")
    suite.add("15_envelope", "crlf_and_tabs", "2\t0\r\n1\t2\r\n1\r\n4\t1\r\n5\t6\t9\t9\r\n2\r\n5\r\n", expected="0 0 1\n11 15 9\n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n   \n\t\n2 0\n   \n1 2\n\t\n1\n   \n\n")

    suite.skip(
        "16_recursion",
        "Statement bounds N+M<=17 and input lists are flat sets of integers with no recursive graph or tree structure, so iterative doubling merge uses zero recursion.",
    )

    mem_rng = random.Random(20265555)
    suite.add("17_memory", "full_131072_distinct", fmt_case(
        [mem_rng.randint(1, MAX_VALUE) for _ in range(9)],
        [mem_rng.randint(1, MAX_VALUE) for _ in range(8)],
        mem_rng.randint(1, MAX_VALUE // 2),
    ))

    suite.skip(
        "18_precision",
        "Statement specifies integer coin amounts, integer interval length D, and integer counts with zero floating-point values, division, or rounding.",
    )

    suite.add("19_collision", "heavy_sum_collisions", "\n".join([
        fmt_case([1, 1, 2, 2, 3, 3, 4, 4, 5], [1, 1, 2, 2, 3, 3, 4, 4], 3),
        fmt_case([10, 10, 10, 10, 20, 20, 20, 20, 30], [10, 10, 10, 20, 20, 30, 30, 30], 1),
    ]))
    suite.add("19_collision", "all_zero_plus_collisions", "\n".join([
        fmt_case([0, 0, 0, 1, 1, 1, 2, 2], [0, 0, 1, 1, 2, 2], 2),
        fmt_case([7] * 8, [7] * 9, 1),
    ]))

    suite.add("20_heuristic_trap", "mode_not_optimal_window", fmt_case([10, 10, 1, 2, 3, 4, 5], [], 4))
    suite.add("20_heuristic_trap", "median_misses_cluster", fmt_case([1, 1, 1, 1, 1000, 1001, 1002], [], 5))
    suite.add("20_heuristic_trap", "non_solution_start_tie", fmt_case([2, 10, 20], [], 6))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['total_input_bytes']}B in, {report['total_output_bytes']}B out")


if __name__ == "__main__":
    build_suite()
