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

MAX_T = 10
MAX_N = 100000
MAX_POS = 1000000000
INF = 1 << 62

MAX_CASE_INPUT_BYTES = len(f"{MAX_N}\n") + len(f"{MAX_POS}") + (MAX_N - 1) * (1 + len(f"{MAX_POS - 1}")) + 1
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * MAX_CASE_INPUT_BYTES
MAX_ANSWER = (MAX_N * MAX_N - 1) + (MAX_POS * MAX_POS - 1)
MAX_OUTPUT_BYTES = MAX_T * (len(str(MAX_ANSWER)) + 1)

SAMPLE_INPUT = """1
2
4 3
"""


def brute_max_distance(positions: list[int]) -> int:
    count = len(positions)
    squared_pos = [value * value for value in positions]
    best = 0
    for left in range(count):
        left_idx_sq = (left + 1) * (left + 1)
        left_pos_sq = squared_pos[left]
        for right in range(left + 1, count):
            right_idx_sq = (right + 1) * (right + 1)
            right_pos_sq = squared_pos[right]
            idx_gap = right_idx_sq - left_idx_sq
            pos_gap = right_pos_sq - left_pos_sq
            if pos_gap < 0:
                pos_gap = -pos_gap
            dist = idx_gap + pos_gap
            if dist > best:
                best = dist
    return best


def bit_sweep_max_distance(positions: list[int]) -> int:
    count = len(positions)
    if count <= 1:
        return 0
    order = sorted(range(count), key=positions.__getitem__)
    prefix_bit = [INF] * (count + 1)
    suffix_bit = [INF] * (count + 1)
    best = 0
    for zero_idx in order:
        idx = zero_idx + 1
        idx_sq = idx * idx
        pos = positions[zero_idx]
        pos_sq = pos * pos

        min_left = INF
        cursor = idx
        while cursor > 0:
            candidate = prefix_bit[cursor]
            if candidate < min_left:
                min_left = candidate
            cursor -= cursor & -cursor
        if min_left < INF:
            cand_dist = (idx_sq + pos_sq) - min_left
            if cand_dist > best:
                best = cand_dist

        min_right = INF
        rev = count - idx + 1
        cursor = rev
        while cursor > 0:
            candidate = suffix_bit[cursor]
            if candidate < min_right:
                min_right = candidate
            cursor -= cursor & -cursor
        if min_right < INF:
            cand_dist = (pos_sq - idx_sq) - min_right
            if cand_dist > best:
                best = cand_dist

        left_val = idx_sq + pos_sq
        cursor = idx
        while cursor <= count:
            if left_val < prefix_bit[cursor]:
                prefix_bit[cursor] = left_val
            cursor += cursor & -cursor

        right_val = pos_sq - idx_sq
        cursor = rev
        while cursor <= count:
            if right_val < suffix_bit[cursor]:
                suffix_bit[cursor] = right_val
            cursor += cursor & -cursor
    return best


def oracle_case(positions: list[int]) -> int:
    if len(positions) <= 200:
        return brute_max_distance(positions)
    return bit_sweep_max_distance(positions)


def oracle(text: str) -> str:
    tokens = text.split()
    test_count = int(tokens[0])
    cursor = 1
    lines: list[str] = []
    for _ in range(test_count):
        galaxy_count = int(tokens[cursor])
        cursor += 1
        positions = [int(token) for token in tokens[cursor:cursor + galaxy_count]]
        cursor += galaxy_count
        lines.append(str(oracle_case(positions)))
    return "\n".join(lines) + "\n"


def format_cases(cases: list[list[int]]) -> str:
    parts = [str(len(cases))]
    for positions in cases:
        parts.append(str(len(positions)))
        parts.append(" ".join(str(value) for value in positions))
    return "\n".join(parts) + "\n"


def verify_oracle_invariants() -> None:
    assert brute_max_distance([4, 3]) == 10
    assert bit_sweep_max_distance([4, 3]) == 10
    assert brute_max_distance([1, 2, 3]) == 16
    assert bit_sweep_max_distance([1, 2, 3]) == 16
    assert oracle_case([1, MAX_POS]) == 1000000000000000002
    assert bit_sweep_max_distance([1, MAX_POS]) == 1000000000000000002
    assert bit_sweep_max_distance([MAX_POS, MAX_POS - 1]) == 2000000002
    rng = random.Random(12345)
    for size in (2, 3, 5, 12, 30):
        vals = rng.sample(range(1, 500), size)
        assert brute_max_distance(vals) == bit_sweep_max_distance(vals)


def unique_values(rng: random.Random, count: int, low: int, high: int) -> list[int]:
    return rng.sample(range(low, high + 1), count)


def make_random_block(rng: random.Random, per_seed: int) -> str:
    mode = rng.randrange(4)
    cases: list[list[int]] = []
    remaining = per_seed
    test_count = rng.randint(1, MAX_T)
    for idx in range(test_count):
        slots_left = test_count - idx
        min_need = 2
        if slots_left == 1:
            size = max(2, remaining)
        else:
            upper = max(2, remaining - 2 * (slots_left - 1))
            if upper <= 2:
                size = 2
            else:
                size = rng.randint(min_need, min(upper, max(2, remaining // slots_left + 15)))
        remaining -= size
        if mode == 0:
            low, high = 1, max(size + 5, size * 2)
        elif mode == 1:
            low, high = 1, MAX_POS
        elif mode == 2:
            base = rng.randint(1, MAX_POS - max(1000, size * 3))
            low, high = base, base + max(1000, size * 3)
        else:
            low, high = (1, 5000) if idx % 2 == 0 else (MAX_POS - 50000, MAX_POS)
        cases.append(unique_values(rng, size, low, high))
    return format_cases(cases)


def make_exhaustive_cases() -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    for perm in itertools.permutations([1, 2, 3]):
        label = "p3_" + "".join(str(val) for val in perm)
        items.append((label, format_cases([list(perm)])))
    for pair in itertools.permutations([1, 2, 3], 2):
        label = "p2_" + "".join(str(val) for val in pair)
        items.append((label, format_cases([list(pair)])))
    return items


def build_suite() -> Suite:
    verify_oracle_invariants()
    suite = Suite(
        "WPC5E",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_inc", format_cases([[1, 10]]))
    suite.add("02_tiny", "min_dec", format_cases([[10, 1]]))
    suite.add("02_tiny", "min_extreme_inc", format_cases([[1, MAX_POS]]))
    suite.add("02_tiny", "min_extreme_dec", format_cases([[MAX_POS, 1]]))
    suite.add("02_tiny", "n3_inc", format_cases([[1, 2, 4]]))
    suite.add("02_tiny", "n3_mid_min", format_cases([[4, 1, 2]]))
    suite.add("02_tiny", "n3_wide", format_cases([[5, 1, 100]]))

    suite.add(
        "03_boundary",
        "pair_edges",
        format_cases([
            [1, 2],
            [2, 1],
            [1, MAX_POS],
            [MAX_POS, 1],
            [MAX_POS - 1, MAX_POS],
            [MAX_POS, MAX_POS - 1],
            [46340, 46341],
            [46341, 46342],
            [100000, 100001],
            [1, 100000],
        ]),
    )
    suite.add("03_boundary", "max_n_asc_small", format_cases([list(range(1, MAX_N + 1))]))
    suite.add("03_boundary", "max_n_desc_small", format_cases([list(range(MAX_N, 0, -1))]))
    suite.add(
        "03_boundary",
        "max_n_asc_high",
        format_cases([list(range(MAX_POS - MAX_N + 1, MAX_POS + 1))]),
    )
    suite.add(
        "03_boundary",
        "max_n_desc_high",
        format_cases([list(range(MAX_POS, MAX_POS - MAX_N, -1))]),
    )

    alternating = []
    for idx in range(500):
        alternating.append(1 + idx if idx % 2 == 0 else MAX_POS - idx)
    v_shape = list(range(1000, 500, -1)) + list(range(1, 501))
    mountain = list(range(1, 501)) + list(range(1000, 500, -1))
    suite.add("04_structured", "alternating", format_cases([alternating]))
    suite.add("04_structured", "v_shape", format_cases([v_shape]))
    suite.add("04_structured", "mountain", format_cases([mountain]))
    suite.add(
        "04_structured",
        "shifted_cluster",
        format_cases([list(range(500000000, 500001000))]),
    )
    suite.add(
        "04_structured",
        "multi_order",
        format_cases([
            list(range(1, 201)),
            list(range(200, 0, -1)),
            [1 + 2 * i for i in range(100)] + [2 + 2 * i for i in range(100)],
        ]),
    )

    adv_sum = list(range(1, MAX_N + 1))
    adv_sum[0] = 1
    adv_sum[-1] = MAX_POS
    adv_diff = list(range(1, MAX_N + 1))
    adv_diff[0] = MAX_POS
    adv_diff[-1] = 1
    adv_interior = list(range(500000000, 500000000 + MAX_N))
    adv_interior[1] = 1
    adv_interior[-2] = MAX_POS
    suite.add("05_adversarial", "sum_span_wins", format_cases([adv_sum]))
    suite.add("05_adversarial", "diff_span_wins", format_cases([adv_diff]))
    suite.add("05_adversarial", "interior_max_pair", format_cases([adv_interior]))
    suite.add(
        "05_adversarial",
        "equal_scale_reverse",
        format_cases([[MAX_N + 100 - i for i in range(MAX_N)]]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_case = list(range(MAX_POS, MAX_POS - MAX_N, -1))
    suite.add("08_max_input", "full_ten_cases", format_cases([max_in_case for _ in range(MAX_T)]))

    max_out_case = [1] + list(range(2, MAX_N)) + [MAX_POS]
    suite.add("09_max_output", "ten_max_answers", format_cases([max_out_case for _ in range(MAX_T)]))

    formatted_text = (
        "\n  3  \n\n"
        "  2 \n   4   3  \n\n"
        "4\n  10   1   50   2 \n\n"
        "3\n   1000000000   500   1   \n\n"
    )
    suite.add("10_format", "blank_and_spaces", formatted_text, raw=True)

    suite.add(
        "11_state",
        "mixed_extremes_reset",
        format_cases([
            [1, MAX_POS],
            [1, 2],
            [MAX_POS, 1],
            [3, 1],
            [MAX_POS - 1, MAX_POS],
            [2, 5, 4, 3],
            [1, 10, 2, MAX_POS],
            [4, 3],
            [100000000, 100000001],
            [MAX_POS, MAX_POS - 2, 1],
        ]),
    )

    suite.add(
        "12_numeric",
        "int64_boundaries",
        format_cases([
            [MAX_POS, MAX_POS - 1],
            [1, MAX_POS],
            [46340, 46341],
            [65535, 65536],
            [100000000, 100000001],
            list(range(1, 46342)),
        ]),
    )

    rng_long = random.Random(20269991)
    long_cases: list[list[int]] = []
    for case_idx in range(MAX_T):
        if case_idx % 2 == 0:
            vals = rng_long.sample(range(MAX_POS - 200000, MAX_POS + 1), MAX_N)
        else:
            vals = rng_long.sample(range(MAX_POS - 500000, MAX_POS - 200000), MAX_N)
        long_cases.append(vals)
    suite.add("13_long_run", "ten_max_shuffled", format_cases(long_cases))

    rng_ext = random.Random(20268887)
    ext_cases: list[list[int]] = []
    interior_pool = list(range(MAX_POS - 1, MAX_POS - MAX_N + 1, -1))
    for _ in range(MAX_T):
        rng_ext.shuffle(interior_pool)
        ext_cases.append([MAX_POS] + interior_pool + [1])
    suite.add("14_extreme", "all_maxima_combined", format_cases(ext_cases))

    envelope_text = (
        "0003\r\n"
        "\r\n"
        "\t0002   \r\n"
        "0004\t00003  \r\n"
        "   \r\n"
        "003\r\n"
        "000001\t000002\t000003\r\n"
        "\r\n"
        "0002\r\n"
        "0000000001 01000000000"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", envelope_text, raw=True)

    suite.skip(
        "16_recursion",
        "The statement gives a flat sequence of galaxy positions per test case with no tree, graph, or recursive structure, so execution uses constant call depth.",
    )

    mem_case = [MAX_POS - (idx ^ 1) for idx in range(MAX_N)]
    suite.add("17_memory", "single_max_n_case", format_cases([mem_case]))

    prec_large = list(range(MAX_POS - MAX_N + 1, MAX_POS + 1))
    suite.add(
        "18_precision",
        "above_float64_exact",
        format_cases([
            [MAX_POS - 1, MAX_POS],
            [MAX_POS, MAX_POS - 2, MAX_POS - 1],
            [MAX_POS - 10, MAX_POS - 5, MAX_POS - 3, MAX_POS],
            [100000000, 100000001, 100000002],
            prec_large,
        ]),
    )

    suite.skip(
        "19_collision",
        "The statement asks only for the maximum pairwise distance over positions without key lookup, counting, or grouping, so no hash table is needed.",
    )

    trap_endpoints = [500000000, 1] + list(range(500000002, 500000099)) + [MAX_POS, 500000001]
    trap_minmax_pos = [1, MAX_N + 1] + list(range(2, MAX_N)) + [MAX_N]
    trap_from_first = [500000000, 1, 200000000, 300000000, 400000000, MAX_POS]
    trap_diff_only = [1, 400000000, 500000000, 600000000, MAX_POS]
    trap_sum_only = [MAX_POS, 600000000, 500000000, 400000000, 1]
    suite.add("20_heuristic_trap", "endpoints_not_best", format_cases([trap_endpoints]))
    suite.add("20_heuristic_trap", "minmax_pos_not_best", format_cases([trap_minmax_pos]))
    suite.add("20_heuristic_trap", "anchor_first_fails", format_cases([trap_from_first]))
    suite.add("20_heuristic_trap", "sum_vs_diff_pair", format_cases([trap_diff_only, trap_sum_only]))

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    print(
        f"generated {report['code']} level={report['suite_level']} "
        f"cases={report['case_count']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']} "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    main()
