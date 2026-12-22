#!/usr/bin/env python3
from __future__ import annotations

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

SAMPLE_INPUT = "5 6\n1 2 1 1 5\n1 2 3 4 5 6\n"
SAMPLE_OUTPUT = "5 5 2 1 1 0\n"
MAX_INPUT_BYTES = 11_000_561
MAX_OUTPUT_BYTES = 400


def parse_input(text: str):
    tokens = text.split()
    pile_count = int(tokens[0])
    query_count = int(tokens[1])
    heights = [int(tokens[2 + index]) for index in range(pile_count)]
    thresholds = [int(tokens[2 + pile_count + index]) for index in range(query_count)]
    return pile_count, query_count, heights, thresholds


def brute_solve_one(heights, threshold):
    pile_count = len(heights)
    best_length = 0
    for start in range(pile_count):
        if pile_count - start <= best_length:
            break
        running = 0
        for end in range(start, pile_count):
            running += heights[end] - threshold
            if running >= 0:
                length = end - start + 1
                if length > best_length:
                    best_length = length
    return best_length


def stack_solve_one(heights, base_prefix, min_height, max_height, total_sum, threshold):
    pile_count = len(heights)
    if threshold <= min_height or total_sum >= threshold * pile_count:
        return pile_count
    if threshold > max_height:
        return 0
    best_length = 0
    shifted = list(map(int.__sub__, base_prefix, range(0, (pile_count + 1) * threshold, threshold))) if threshold else list(base_prefix)
    min_so_far = 0
    stack_pos = [0]
    stack_val = [0]
    for index in range(1, pile_count + 1):
        val = shifted[index]
        if val < min_so_far:
            min_so_far = val
            stack_pos.append(index)
            stack_val.append(val)
    ptr = len(stack_pos) - 1
    right_index = pile_count
    while right_index > best_length and ptr >= 0:
        right_val = shifted[right_index]
        while ptr >= 0 and right_val >= stack_val[ptr]:
            cand = right_index - stack_pos[ptr]
            if cand > best_length:
                best_length = cand
            ptr -= 1
        right_index -= 1
    return best_length


def oracle(text: str) -> str:
    pile_count, _, heights, thresholds = parse_input(text)
    if pile_count <= 250:
        answers = [str(brute_solve_one(heights, threshold)) for threshold in thresholds]
        return " ".join(answers) + "\n"
    min_height = min(heights)
    max_height = max(heights)
    base_prefix = [0]
    base_prefix.extend(itertools.accumulate(heights))
    total_sum = base_prefix[-1]
    cache = {}
    answers = []
    for threshold in thresholds:
        if threshold not in cache:
            cache[threshold] = stack_solve_one(
                heights, base_prefix, min_height, max_height, total_sum, threshold
            )
        answers.append(str(cache[threshold]))
    return " ".join(answers) + "\n"


def format_case(heights, thresholds) -> str:
    return (
        f"{len(heights)} {len(thresholds)}\n"
        + " ".join(map(str, heights))
        + "\n"
        + " ".join(map(str, thresholds))
        + "\n"
    )


def verify_oracle():
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert brute_solve_one([2, 1, 5], 3) == 2
    assert brute_solve_one([1, 1, 4], 2) == 3
    assert brute_solve_one([5], 5) == 1
    assert brute_solve_one([5], 6) == 0
    rng = random.Random(20261222)
    for _ in range(15):
        size = rng.randint(1, 60)
        heights = [rng.randint(1, 20) for _ in range(size)]
        base_prefix = [0]
        base_prefix.extend(itertools.accumulate(heights))
        min_h = min(heights)
        max_h = max(heights)
        total = base_prefix[-1]
        for threshold in range(1, 22):
            assert brute_solve_one(heights, threshold) == stack_solve_one(
                heights, base_prefix, min_h, max_h, total, threshold
            )


def make_random_case(rng: random.Random, per_seed: int) -> str:
    mode = rng.randrange(5)
    pile_count = per_seed
    query_count = rng.randint(10, 50)
    if mode == 0:
        heights = [rng.randint(1, 10**9) for _ in range(pile_count)]
        avg = sum(heights) // pile_count
        thresholds = [max(1, min(10**9, avg + rng.randint(-50_000_000, 150_000_000))) for _ in range(query_count)]
    elif mode == 1:
        heights = [rng.randint(1, 10) for _ in range(pile_count)]
        thresholds = [rng.randint(1, 11) for _ in range(query_count)]
    elif mode == 2:
        base = rng.randint(100_000, 900_000_000)
        heights = [max(1, min(10**9, base + rng.randint(-5000, 5000))) for _ in range(pile_count)]
        thresholds = [max(1, min(10**9, base + rng.randint(-2000, 6000))) for _ in range(query_count)]
    elif mode == 3:
        heights = [1 if rng.randrange(2) == 0 else 10**9 for _ in range(pile_count)]
        avg = sum(heights) // pile_count
        thresholds = [max(1, min(10**9, avg + rng.randint(-100_000_000, 200_000_000))) for _ in range(query_count)]
    else:
        heights = [max(1, min(10**9, 500_000_000 - index * 1000 + rng.randint(-5000, 5000))) for index in range(pile_count)]
        thresholds = [max(1, min(10**9, 499_800_000 + rng.randint(0, 300_000))) for _ in range(query_count)]
    return format_case(heights, thresholds)


def make_exhaustive_cases():
    cases = []
    for mask in range(32):
        heights = [3 if (mask >> bit) & 1 else 1 for bit in range(5)]
        cases.append((f"bin5_{mask:02d}", format_case(heights, [1, 2, 3, 4])))
    return cases


def main():
    verify_oracle()
    suite = Suite(
        "KVALTWR",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_equal", format_case([5], [5]))
    suite.add("02_tiny", "single_below_above", format_case([5], [1, 4, 5, 6, 10**9]))
    suite.add("02_tiny", "pair_mixed", format_case([1, 5], [1, 2, 3, 4, 5, 6]))
    suite.add("02_tiny", "triple_flow", format_case([1, 1, 4], [1, 2, 3, 4, 5]))

    suite.add("03_boundary", "all_min_values", format_case([1, 1, 1, 1], [1, 2, 10**9]))
    suite.add("03_boundary", "all_max_values", format_case([10**9, 10**9, 10**9], [1, 10**9 - 1, 10**9]))
    suite.add("03_boundary", "block_127", format_case([1 if i % 2 == 0 else 9 for i in range(127)], [1, 4, 5, 6, 9, 10]))
    suite.add("03_boundary", "block_128", format_case([1 if i % 2 == 0 else 9 for i in range(128)], [1, 4, 5, 6, 9, 10]))
    suite.add("03_boundary", "block_129", format_case([1 if i % 2 == 0 else 9 for i in range(129)], [1, 4, 5, 6, 9, 10]))
    suite.add("03_boundary", "block_256_257", format_case([100 + (i % 7) * 50 for i in range(257)], [100, 200, 250, 251, 300, 400, 401]))

    suite.add("04_structured", "increasing", format_case(list(range(1, 201)), [1, 50, 100, 101, 150, 199, 200, 201]))
    suite.add("04_structured", "decreasing", format_case(list(range(200, 0, -1)), [1, 50, 100, 101, 150, 199, 200, 201]))
    suite.add("04_structured", "all_equal_mid", format_case([500_000_000] * 300, [1, 499_999_999, 500_000_000, 500_000_001, 10**9]))
    suite.add("04_structured", "alternating_extremes", format_case([1 if i % 2 == 0 else 10**9 for i in range(300)], [1, 499_999_999, 500_000_000, 500_000_001, 10**9]))
    suite.add("04_structured", "single_spike_center", format_case([1] * 150 + [10**9] + [1] * 149, [1, 1000, 3_333_334, 5_000_000, 10**9]))
    suite.add("04_structured", "two_clusters", format_case([10] * 100 + [1] * 100 + [10] * 100, [5, 6, 7, 8, 9, 10, 11]))

    suite.add(
        "05_adversarial",
        "wave_128_small",
        format_case(
            [500_000_000 + (10_000 if (i % 128) < 64 else -10_000) for i in range(4096)],
            [500_000_000 + i for i in range(1, 51)],
        ),
    )
    suite.add(
        "05_adversarial",
        "wave_128_shifted",
        format_case(
            [500_000_000 + (-10_000 if ((i + 1) % 128) < 64 else 10_000) for i in range(4096)],
            [500_000_000 + i for i in range(1, 51)],
        ),
    )
    suite.add(
        "05_adversarial",
        "staircase_bumps",
        format_case(
            [500_000_000 - (i // 200) * 1000 + (500 if (i % 64) == 0 else 0) for i in range(4096)],
            [499_980_000 + i * 500 for i in range(50)],
        ),
    )
    suite.add(
        "05_adversarial",
        "block_boundary_ties",
        format_case(
            [500 if (i % 128) in (0, 63, 64, 127) else 498 if i % 2 == 0 else 502 for i in range(1024)],
            [498, 499, 500, 501, 502, 503],
        ),
    )
    rng_adv = random.Random(777)
    xs_adv = [rng_adv.randint(1, 10**9) for _ in range(5000)]
    avg_adv = sum(xs_adv) // len(xs_adv)
    suite.add(
        "05_adversarial",
        "block_interval_overlap",
        format_case(xs_adv, [avg_adv + i * 1_000_000 for i in range(1, 51)]),
    )

    suite.random_cases(make_random_case, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_n = 1_000_000
    max_m = 50
    suite.add(
        "08_max_input",
        "max_bytes",
        f"{max_n} {max_m}\n"
        + " ".join(["1000000000"] * max_n)
        + "\n"
        + " ".join(str(1_000_000_000 - i) for i in range(max_m))
        + "\n",
        expected=" ".join(["1000000"] * max_m) + "\n",
    )

    suite.add(
        "09_max_output",
        "max_output_400b",
        f"{max_n} {max_m}\n"
        + " ".join(["1"] * max_n)
        + "\n"
        + " ".join(["1"] * max_m)
        + "\n",
        expected=" ".join(["1000000"] * max_m) + "\n",
    )

    suite.add(
        "10_format",
        "extra_spaces_and_blanks",
        "  5   6 \n\n  1  2   1 1   5  \n\n  1 2   3  4 5   6  \n\n",
        raw=True,
        expected=SAMPLE_OUTPUT,
    )

    suite.add(
        "11_state",
        "repeated_unsorted_queries",
        format_case(
            [1, 10, 2, 2, 8, 3, 1, 9, 4, 2, 7, 1, 1, 12, 3],
            [6, 1, 12, 6, 4, 13, 4, 1, 5, 5, 3, 10, 3, 2, 6, 12, 13, 1],
        ),
    )

    suite.add(
        "12_numeric",
        "int64_prefix_sums",
        format_case(
            [10**9 if i % 2 == 0 else 1 for i in range(50_000)],
            [1, 499_999_999, 500_000_000, 500_000_001, 500_000_002, 999_999_999, 10**9],
        ),
    )
    suite.add(
        "12_numeric",
        "cross_product_extreme",
        format_case(
            [10**9] * 127 + [1] + [10**9] * 128,
            [999_999_998, 999_999_999, 10**9],
        ),
    )

    wave_heights = [500_000_000 + (10_000 if (i % 128) < 64 else -10_000) for i in range(max_n)]
    wave_queries = [500_000_000 + i for i in range(1, max_m + 1)]
    suite.add(
        "13_long_run",
        "wave_1m_50q",
        format_case(wave_heights, wave_queries),
    )

    extreme_heights = [999_999_000 + ((i * 73) % 1001) for i in range(max_n)]
    extreme_queries = [999_999_495 + i for i in range(max_m)]
    suite.add(
        "14_extreme",
        "combined_max_near_1e9",
        format_case(extreme_heights, extreme_queries),
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "5 6\n1 2 1 1 5\n1 2 3 4 5 6",
        raw=True,
        expected=SAMPLE_OUTPUT,
    )
    suite.add(
        "15_envelope",
        "crlf_endings",
        "5 6\r\n1 2 1 1 5\r\n1 2 3 4 5 6\r\n",
        raw=True,
        expected=SAMPLE_OUTPUT,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "005 006\n01 002 01 1 0005\n01 02 03 04 05 06\n",
        raw=True,
        expected=SAMPLE_OUTPUT,
    )
    suite.add(
        "15_envelope",
        "tabs_and_trailing_spaces",
        "\t5\t6  \n1\t2\t1 1\t5 \n1\t2  3\t4 5\t6\t\n",
        raw=True,
        expected=SAMPLE_OUTPUT,
    )

    suite.skip(
        "16_recursion",
        "The problem describes a flat linear array of pile heights with no tree, graph, or recursive structure; the iterative algorithm uses zero recursion.",
    )

    mem_rng = random.Random(314159)
    mem_heights = [mem_rng.randint(1, 10**9) for _ in range(max_n)]
    mem_avg = sum(mem_heights) // max_n
    mem_queries = [mem_avg + i * 200_000 for i in range(1, max_m + 1)]
    suite.add(
        "17_memory",
        "max_1m_random_hulls",
        format_case(mem_heights, mem_queries),
    )

    suite.skip(
        "18_precision",
        "All pile heights, query thresholds, sums, and output lengths are exact integers with no floating-point arithmetic, division, or rounding tolerances.",
    )
    suite.skip(
        "19_collision",
        "The problem uses sequential indexed arrays and direct integer comparisons with no hash table, dictionary, or string key lookups.",
    )

    suite.add("20_heuristic_trap", "non_hull_left_endpoint", format_case([2, 1, 5], [3]))
    suite.add("20_heuristic_trap", "surplus_bridge_across_exact_k", format_case([1, 2, 1, 2, 1, 5], [2]))
    suite.add("20_heuristic_trap", "combine_over_deep_gap", format_case([6, 1, 1, 6, 1, 1, 1, 10], [3]))
    suite.add("20_heuristic_trap", "left_vs_right_surplus", format_case([10, 1, 1, 1, 1, 2, 1, 1], [3]))
    suite.add("20_heuristic_trap", "non_greedy_merge_blocks", format_case([1, 1, 100, 1, 1, 1, 100, 1, 1], [10]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"{report['unique_inputs']} unique, "
        f"{report['random_seed_count']} seeds, "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
