#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 200000
MAX_TIME = 399999
MAX_INPUT_BYTES = 7 + MAX_N * 14
MAX_OUTPUT_BYTES = 1344452

SAMPLE_1 = "3\n0 5\n1 4\n2 6\n"
SAMPLE_2 = "3\n0 1\n2 3\n4 5\n"


def parse_intervals(text):
    tokens = text.split()
    if not tokens:
        return []
    count = int(tokens[0])
    intervals = []
    pos = 1
    for _ in range(count):
        intervals.append((int(tokens[pos]), int(tokens[pos + 1])))
        pos += 2
    return intervals


def left_to_right_min_count(intervals):
    by_end = sorted(intervals, key=lambda pair: (pair[1], pair[0]))
    last_point = -1
    count = 0
    for start_sec, end_sec in by_end:
        if start_sec > last_point:
            last_point = end_sec
            count += 1
    return count


def oracle_breaks(intervals):
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda pair: (pair[0], -pair[1]))
    pruned = []
    for start_sec, end_sec in ordered:
        while pruned and pruned[-1][1] >= end_sec:
            pruned.pop()
        if pruned and pruned[-1][0] == start_sec:
            continue
        pruned.append((start_sec, end_sec))

    total = len(pruned)
    starts = [pair[0] for pair in pruned]
    ends = [pair[1] for pair in pruned]

    jump_from_end = [total] * total
    right_ptr = 0
    for left_ptr in range(total):
        while right_ptr < total and starts[right_ptr] <= ends[left_ptr]:
            right_ptr += 1
        jump_from_end[left_ptr] = right_ptr

    suffix_min = [0] * (total + 1)
    for idx in range(total - 1, -1, -1):
        suffix_min[idx] = 1 + suffix_min[jump_from_end[idx]]

    needed = suffix_min[0]
    chosen = []
    first_uncovered = 0
    remaining = needed
    while first_uncovered < total:
        pick_idx = first_uncovered
        while suffix_min[pick_idx + 1] > remaining - 1:
            pick_idx += 1
        chosen.append(starts[pick_idx])
        remaining -= 1
        first_uncovered = pick_idx + 1
    return chosen


def brute_force_breaks(intervals):
    if not intervals:
        return []
    min_t = min(pair[0] for pair in intervals)
    max_t = max(pair[1] for pair in intervals)
    universe = range(min_t, max_t + 1)
    for size in range(1, len(intervals) + 1):
        for combo in itertools.combinations(universe, size):
            if all(any(start_sec <= point <= end_sec for point in combo) for start_sec, end_sec in intervals):
                return list(combo)
    raise AssertionError("no valid break set found")


def oracle(text):
    intervals = parse_intervals(text)
    breaks = oracle_breaks(intervals)
    lines = [str(len(breaks))]
    for point in breaks:
        lines.append(str(point))
    return "\n".join(lines) + "\n"


def format_intervals(intervals, sep="\n", pair_sep=" "):
    lines = [str(len(intervals))]
    for start_sec, end_sec in intervals:
        lines.append(f"{start_sec}{pair_sep}{end_sec}")
    return sep.join(lines) + sep


def verify_oracle():
    assert oracle(SAMPLE_1) == "1\n2\n"
    assert oracle(SAMPLE_2) == "3\n0\n2\n4\n"
    traps = [
        [(0, 4), (3, 5), (4, 8)],
        [(0, 3), (2, 5), (4, 7)],
        [(0, 10), (1, 5), (4, 6), (7, 9)],
        [(0, 2), (1, 5), (4, 10), (9, 12)],
        [(0, 1), (0, 2), (1, 3), (2, 4)],
        [(0, 5), (0, 2), (3, 6), (4, 7), (6, 8)],
    ]
    for sample in traps:
        got = oracle_breaks(sample)
        expected = brute_force_breaks(sample)
        assert got == expected, f"{sample}: got {got}, expected {expected}"
        assert len(got) == left_to_right_min_count(sample)


def build_suite():
    verify_oracle()
    suite = Suite(
        "SELLINGA",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.add("01_sample", "sample", SAMPLE_1)
    suite.add("01_sample", "sample2", SAMPLE_2)

    suite.add("02_tiny", "single_low", format_intervals([(0, 1)]))
    suite.add("02_tiny", "single_high", format_intervals([(MAX_TIME - 1, MAX_TIME)]))
    suite.add("02_tiny", "single_full", format_intervals([(0, MAX_TIME)]))
    suite.add("02_tiny", "two_disjoint", format_intervals([(0, 1), (2, 3)]))
    suite.add("02_tiny", "two_touching", format_intervals([(0, 1), (1, 2)]))
    suite.add("02_tiny", "two_nested", format_intervals([(0, 10), (3, 4)]))
    suite.add("02_tiny", "two_equal", format_intervals([(5, 9), (5, 9)]))

    suite.add("03_boundary", "all_start_zero", format_intervals([(0, 1), (0, 2), (0, MAX_TIME)]))
    suite.add("03_boundary", "all_end_max", format_intervals([(0, MAX_TIME), (1, MAX_TIME), (MAX_TIME - 1, MAX_TIME)]))
    suite.add("03_boundary", "touch_extremes", format_intervals([(0, 1), (1, MAX_TIME - 1), (MAX_TIME - 1, MAX_TIME)]))
    suite.add("03_boundary", "disjoint_extremes", format_intervals([(0, 1), (2, 3), (MAX_TIME - 3, MAX_TIME - 2), (MAX_TIME - 1, MAX_TIME)]))
    suite.add("03_boundary", "gap_at_end", format_intervals([(0, MAX_TIME - 2), (MAX_TIME - 1, MAX_TIME)]))
    suite.add("03_boundary", "same_start_order", format_intervals([(0, MAX_TIME), (0, 1), (1, 2)]))
    suite.add("03_boundary", "touch_then_gap", format_intervals([(0, 100), (100, 200), (201, 300)]))

    suite.add("04_structured", "sorted_disjoint", format_intervals([(2 * i, 2 * i + 1) for i in range(1000)]))
    suite.add("04_structured", "reverse_disjoint", format_intervals([(2 * i, 2 * i + 1) for i in range(999, -1, -1)]))
    suite.add("04_structured", "sorted_touching", format_intervals([(i, i + 1) for i in range(1000)]))
    suite.add("04_structured", "reverse_nested", format_intervals([(i, 10000 - i) for i in range(1000)]))
    suite.add("04_structured", "all_equal", format_intervals([(12345, 67890) for _ in range(1000)]))
    suite.add("04_structured", "same_start_varied_end", format_intervals([(500, 501 + i) for i in range(1000)]))
    suite.add("04_structured", "same_end_varied_start", format_intervals([(i, 1000) for i in range(1000)]))
    alt = []
    for i in range(500):
        alt.append((2 * i, 2 * i + 1))
        alt.append((MAX_TIME - 2 * i - 1, MAX_TIME - 2 * i))
    suite.add("04_structured", "alternating_ends", format_intervals(alt))

    adv_nested = []
    for i in range(50000):
        adv_nested.append((i, MAX_TIME))
        adv_nested.append((i, i + 1))
    suite.add("05_adversarial", "nested_every_start", format_intervals(adv_nested))
    adv_rev = []
    for i in range(50000):
        adv_rev.append((i, i + 1))
        adv_rev.append((i, MAX_TIME))
    suite.add("05_adversarial", "tight_before_wide", format_intervals(adv_rev))
    suite.add("05_adversarial", "staircase_touching", format_intervals([(2 * i, 2 * i + 2) for i in range(100000)]))
    blocker = [(i, MAX_TIME) for i in range(MAX_N - 1)] + [(MAX_TIME - 1, MAX_TIME)]
    suite.add("05_adversarial", "blocker_at_end", format_intervals(blocker))
    saw = []
    for i in range(100000):
        saw.append((0, MAX_TIME))
        saw.append((2 * i, 2 * i + 1))
    suite.add("05_adversarial", "sawtooth_200k", format_intervals(saw))

    def make_random(rng, per_seed):
        mode = rng.randrange(4)
        intervals = []
        if mode == 0:
            cap = 35
            for _ in range(per_seed):
                first = rng.randint(0, cap - 1)
                second = rng.randint(first + 1, cap)
                intervals.append((first, second))
        elif mode == 1:
            cap = 200
            for _ in range(per_seed):
                first = rng.randint(0, cap - 1)
                span = rng.randint(1, 25)
                second = min(cap, first + span)
                intervals.append((first, second))
        elif mode == 2:
            for _ in range(per_seed):
                first = rng.randint(0, MAX_TIME - 1)
                span = rng.randint(1, 5000)
                second = min(MAX_TIME, first + span)
                intervals.append((first, second))
        else:
            for _ in range(per_seed):
                first = rng.randint(0, MAX_TIME - 1)
                second = rng.randint(first + 1, MAX_TIME)
                intervals.append((first, second))
        return format_intervals(intervals)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        all_pairs = [(s, f) for s in range(1, 5) for f in range(s + 1, 5)]
        items = []
        for mask in range(1, 1 << len(all_pairs)):
            chosen = [all_pairs[bit] for bit in range(len(all_pairs)) if (mask >> bit) & 1]
            items.append((f"m{mask:02d}", format_intervals(chosen)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_pairs = [(100000 + (i % 299999), MAX_TIME) for i in range(MAX_N)]
    suite.add("08_max_input", "all_six_digit", format_intervals(max_in_pairs))

    disjoint_200k = [(2 * i, 2 * i + 1) for i in range(MAX_N)]
    suite.add("09_max_output", "disjoint_200k", format_intervals(disjoint_200k))

    suite.add(
        "10_format",
        "crlf_and_spaces",
        "  3  \r\n\r\n  0   5 \r\n 1\t4\r\n\r\n2 6  \r\n",
        raw=True,
        expected="1\n2\n",
    )
    suite.add(
        "10_format",
        "blank_lines",
        "\n\n3\n\n0 1\n\n2 3\n\n4 5\n\n",
        expected="3\n0\n2\n4\n",
    )

    state_pairs = []
    for i in range(50000):
        state_pairs.append((i, i + 10))
        state_pairs.append((i, i + 1))
        state_pairs.append((i, i + 20))
    suite.add("11_state", "overwrite_min_end", format_intervals(state_pairs))
    suite.add("11_state", "sparse_then_dense", format_intervals([(0, 100000), (200000, 300000)] + [(350000 + i, 350001 + i) for i in range(1000)]))

    digit_edges = [
        (0, 1),
        (9, 10),
        (99, 100),
        (999, 1000),
        (9999, 10000),
        (99999, 100000),
        (399998, 399999),
    ]
    suite.add("12_numeric", "digit_boundaries", format_intervals(digit_edges))
    digit_wide = [(0, 9), (10, 99), (100, 999), (1000, 9999), (10000, 99999), (100000, 399999)]
    suite.add("12_numeric", "range_widths", format_intervals(digit_wide))

    shuffled_200k = list(disjoint_200k)
    random.Random(1337).shuffle(shuffled_200k)
    suite.add("13_long_run", "shuffled_disjoint_200k", format_intervals(shuffled_200k))
    interleaved_200k = [(2 * i, MAX_TIME) if i % 2 == 0 else (2 * i, 2 * i + 1) for i in range(MAX_N - 1, -1, -1)]
    suite.add("13_long_run", "reverse_interleaved_200k", format_intervals(interleaved_200k))

    rev_disjoint_crlf = format_intervals(list(reversed(disjoint_200k)), sep="\r\n", pair_sep=" ")
    suite.add("14_extreme", "rev_disjoint_200k_crlf", rev_disjoint_crlf, raw=True, expected=oracle(rev_disjoint_crlf))

    suite.add("15_envelope", "no_trailing_nl", "3\n0 5\n1 4\n2 6", raw=True, expected="1\n2\n")
    suite.add("15_envelope", "leading_zeros", "000003\n000000 000005\n000001 000004\n000002 000006\n", expected="1\n2\n")
    suite.add("15_envelope", "tabs_no_final_nl", "\t3\t\n\t0\t\t1\n2\t3\n\n4   5", raw=True, expected="3\n0\n2\n4\n")
    suite.add("15_envelope", "crlf_no_final_nl", "3\r\n0 1\r\n2 3\r\n4 5", raw=True, expected="3\n0\n2\n4\n")
    suite.add("15_envelope", "long_leading_zeros", "0" * 500 + "3\n" + "0" * 500 + "0 " + "0" * 500 + "5\n1 4\n2 6\n", expected="1\n2\n")

    suite.skip(
        "16_recursion",
        "The algorithm uses flat iterative loops over arrays with zero recursion or DFS calls on the input interval list.",
    )

    mem_pairs = [(2 * i, 2 * i + 1) for i in range(MAX_N - 1)] + [(MAX_TIME - 2, MAX_TIME)]
    suite.add("17_memory", "full_table_span", format_intervals(mem_pairs))

    suite.skip(
        "18_precision",
        "All input times and output break timestamps are exact integers in 0..399999 with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "Direct array indexing by exact integer timestamp 0..399999 replaces all hash containers so hash collisions cannot occur.",
    )

    suite.add("20_heuristic_trap", "shortest_first_fails", format_intervals([(0, 4), (3, 5), (4, 8)]))
    suite.add("20_heuristic_trap", "min_start_greedy_fails", format_intervals([(0, 5), (2, 4), (3, 6), (6, 7)]))
    suite.add("20_heuristic_trap", "left_end_too_late", format_intervals([(0, 3), (2, 5), (4, 7), (6, 9)]))
    suite.add("20_heuristic_trap", "wide_then_tight_chain", format_intervals([(0, 10), (1, 5), (4, 6), (7, 9)]))
    suite.add("20_heuristic_trap", "nested_left_right_trap", format_intervals([(0, 2), (1, 5), (4, 10), (9, 12)]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
