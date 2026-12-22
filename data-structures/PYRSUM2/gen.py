#!/usr/bin/env python3
from collections import Counter
from itertools import accumulate
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parent.parent / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

MAX_COLUMN = 1000000
MAX_OPS = 200000
MAX_INPUT_TARGET = 4000007
MAX_OUTPUT_TARGET = 3332000


def parse_ops(text):
    tokens = text.split()
    if not tokens:
        return []
    op_count = int(tokens[0])
    ops = []
    pos = 1
    for _ in range(op_count):
        if pos + 2 >= len(tokens):
            break
        kind = tokens[pos][0].lower()
        first_arg = int(tokens[pos + 1])
        second_arg = int(tokens[pos + 2])
        ops.append((kind, first_arg, second_arg))
        pos += 3
    return ops


def oracle_cells(text, max_col=200):
    columns = [0] * (max_col + 2)
    answers = []
    for kind, first_arg, second_arg in parse_ops(text):
        if kind == "b":
            if second_arg <= 0:
                continue
            height = (second_arg + 1) // 2
            left_edge = first_arg - height + 1
            right_edge = first_arg + height - 1
            start_col = max(1, left_edge)
            end_col = min(max_col, right_edge)
            for col in range(start_col, end_col + 1):
                if col <= first_arg:
                    columns[col] += col - left_edge + 1
                else:
                    columns[col] += right_edge - col + 1
        else:
            left_col = max(1, first_arg)
            right_col = min(max_col, second_arg)
            if left_col > right_col:
                answers.append("0")
            else:
                answers.append(str(sum(columns[left_col:right_col + 1])))
    return "\n".join(answers) + ("\n" if answers else "")


def trapezoid_sum(seg_start, seg_end, q_left, q_right, start_height, step):
    lo = seg_start if seg_start > q_left else q_left
    hi = seg_end if seg_end < q_right else q_right
    if lo > hi:
        return 0
    first_val = start_height + (lo - seg_start) * step
    last_val = start_height + (hi - seg_start) * step
    return (hi - lo + 1) * (first_val + last_val) // 2


def oracle_analytical(text):
    pyramids = Counter()
    answers = []
    for kind, first_arg, second_arg in parse_ops(text):
        if kind == "b":
            if second_arg <= 0:
                continue
            height = (second_arg + 1) // 2
            left_edge = first_arg - height + 1
            right_edge = first_arg + height - 1
            if right_edge >= 1 and left_edge <= MAX_COLUMN:
                pyramids[(left_edge, first_arg, right_edge)] += 1
        else:
            q_left = 1 if first_arg < 1 else first_arg
            q_right = MAX_COLUMN if second_arg > MAX_COLUMN else second_arg
            if q_left > q_right:
                answers.append("0")
                continue
            total = 0
            for (left_edge, center_col, right_edge), count in pyramids.items():
                part = trapezoid_sum(left_edge, center_col, q_left, q_right, 1, 1)
                if center_col + 1 <= right_edge:
                    part += trapezoid_sum(
                        center_col + 1, right_edge, q_left, q_right, right_edge - center_col, -1
                    )
                total += part * count
            answers.append(str(total))
    return "\n".join(answers) + ("\n" if answers else "")


def oracle_batch_prefix(text):
    diff2 = [0] * (MAX_COLUMN + 3)
    prefix = None
    dirty = False
    answers = []
    for kind, first_arg, second_arg in parse_ops(text):
        if kind == "b":
            if second_arg <= 0:
                continue
            height = (second_arg + 1) // 2
            left_edge = first_arg - height + 1
            right_edge = first_arg + height - 1
            if right_edge < 1 or left_edge > MAX_COLUMN:
                continue
            if left_edge >= 1:
                diff2[left_edge] += 1
                if first_arg + 1 <= MAX_COLUMN:
                    diff2[first_arg + 1] -= 2
                if right_edge + 2 <= MAX_COLUMN:
                    diff2[right_edge + 2] += 1
            elif first_arg >= 1:
                diff2[1] += 2 - left_edge
                if MAX_COLUMN >= 2:
                    diff2[2] += left_edge - 1
                if first_arg + 1 <= MAX_COLUMN:
                    diff2[first_arg + 1] -= 2
                if right_edge + 2 <= MAX_COLUMN:
                    diff2[right_edge + 2] += 1
            else:
                diff2[1] += right_edge
                if MAX_COLUMN >= 2:
                    diff2[2] += -right_edge - 1
                if right_edge + 2 <= MAX_COLUMN:
                    diff2[right_edge + 2] += 1
            dirty = True
        else:
            if dirty or prefix is None:
                diff1 = list(accumulate(diff2[1:MAX_COLUMN + 1]))
                heights = list(accumulate(diff1))
                prefix = [0] + list(accumulate(heights))
                dirty = False
            q_left = 1 if first_arg < 1 else first_arg
            q_right = MAX_COLUMN if second_arg > MAX_COLUMN else second_arg
            if q_left > q_right:
                answers.append("0")
            else:
                answers.append(str(prefix[q_right] - prefix[q_left - 1]))
    return "\n".join(answers) + ("\n" if answers else "")


def format_ops(ops):
    lines = [str(len(ops))]
    for kind, first_arg, second_arg in ops:
        if kind == "b":
            lines.append(f"build {first_arg} {second_arg}")
        else:
            lines.append(f"count {first_arg} {second_arg}")
    return "\n".join(lines) + "\n"


def random_pyramid(rng, max_col=MAX_COLUMN, max_half=None):
    limit_half = (max_col + 1) // 2
    if max_half is None:
        mode = rng.randrange(4)
        if mode == 0:
            half = rng.randint(1, min(5, limit_half))
        elif mode == 1:
            half = rng.randint(1, min(500, limit_half))
        elif mode == 2:
            half = rng.randint(1, min(50000, limit_half))
        else:
            half = rng.randint(1, limit_half)
    else:
        half = rng.randint(1, min(max_half, limit_half))
    center = rng.randint(half, max_col - half + 1)
    width = half * 2 - 1
    return ("b", center, width)


def random_query(rng, max_col=MAX_COLUMN):
    mode = rng.randrange(4)
    if mode == 0:
        col = rng.randint(1, max_col)
        return ("c", col, col)
    if mode == 1:
        left_col = rng.randint(1, max_col)
        span = rng.randint(0, min(100, max_col - left_col))
        return ("c", left_col, left_col + span)
    left_col = rng.randint(1, max_col)
    right_col = rng.randint(1, max_col)
    if left_col > right_col:
        left_col, right_col = right_col, left_col
    return ("c", left_col, right_col)


def build_random_case(rng, op_count):
    ops = []
    max_col = MAX_COLUMN if rng.randrange(5) != 0 else 200
    for _ in range(op_count):
        if rng.random() < 0.52:
            ops.append(random_pyramid(rng, max_col=max_col))
        else:
            ops.append(random_query(rng, max_col=max_col))
    if not any(op[0] == "c" for op in ops):
        ops[-1] = ("c", 1, max_col)
    return format_ops(ops)


def build_phased_case(seed, phases, builds_per_phase, counts_per_phase, wide_bias=False):
    rng = random.Random(seed)
    ops = []
    for _ in range(phases):
        for _ in range(builds_per_phase):
            if wide_bias:
                half = rng.randint(100000, 500000)
                center = rng.randint(half, MAX_COLUMN - half + 1)
                ops.append(("b", center, half * 2 - 1))
            else:
                ops.append(random_pyramid(rng, max_col=MAX_COLUMN))
        for _ in range(counts_per_phase):
            if wide_bias:
                left_col = rng.randint(1, 200000)
                right_col = rng.randint(800000, MAX_COLUMN)
                ops.append(("c", left_col, right_col))
            else:
                ops.append(random_query(rng, max_col=MAX_COLUMN))
    return format_ops(ops)


def self_check():
    rng = random.Random(987654321)
    for _ in range(10):
        ops = []
        for _ in range(40):
            if rng.random() < 0.55:
                ops.append(random_pyramid(rng, max_col=120))
            else:
                ops.append(random_query(rng, max_col=120))
        text = format_ops(ops)
        ans_cells = oracle_cells(text, max_col=120)
        ans_analytical = oracle_analytical(text)
        ans_batch = oracle_batch_prefix(text)
        assert ans_cells == ans_analytical, "cells vs analytical mismatch"
        assert ans_cells == ans_batch, "cells vs batch mismatch"

    clipped_text = format_ops([
        ("b", 2, 5),
        ("b", 0, 5),
        ("b", 1, 5),
        ("b", 10, 7),
        ("c", 1, 15),
        ("c", 1, 3),
        ("c", 2, 2),
        ("c", 1, 1),
    ])
    assert oracle_cells(clipped_text, max_col=20) == oracle_analytical(clipped_text)
    assert oracle_cells(clipped_text, max_col=20) == oracle_batch_prefix(clipped_text)


def main():
    self_check()
    suite = Suite(
        "PYRSUM2",
        oracle_analytical,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample("3\nbuild 5 3\nbuild 6 5\ncount 4 7\n")

    suite.add("02_tiny", "single_build", format_ops([("b", 1, 1)]))
    suite.add("02_tiny", "single_count_empty", format_ops([("c", 1, 10)]))
    suite.add("02_tiny", "one_block_query", format_ops([("b", 1, 1), ("c", 1, 1)]))
    suite.add("02_tiny", "two_blocks_disjoint", format_ops([
        ("b", 1, 1),
        ("b", 3, 1),
        ("c", 1, 1),
        ("c", 2, 2),
        ("c", 3, 3),
        ("c", 1, 3),
    ]))

    suite.add("03_boundary", "edges_and_full", format_ops([
        ("b", 1, 1),
        ("b", 2, 3),
        ("b", MAX_COLUMN, 1),
        ("b", MAX_COLUMN - 1, 3),
        ("b", 500000, 999999),
        ("b", 500001, 999999),
        ("c", 1, 1),
        ("c", 2, 2),
        ("c", 3, 3),
        ("c", 4, 4),
        ("c", 499999, 500002),
        ("c", MAX_COLUMN - 2, MAX_COLUMN),
        ("c", MAX_COLUMN - 1, MAX_COLUMN - 1),
        ("c", MAX_COLUMN, MAX_COLUMN),
        ("c", 1, MAX_COLUMN),
    ]))
    suite.add("03_boundary", "single_column_walk", format_ops(
        [("b", 100, 9)] + [("c", col, col) for col in range(94, 107)]
    ))
    suite.add("03_boundary", "power_of_two_indices", format_ops(
        [("b", 1 << k, 1) for k in range(20)] +
        [("b", (1 << k) - 1, 3) for k in range(2, 19)] +
        [("c", 1, (1 << k)) for k in range(20)] +
        [("c", (1 << k) - 1, (1 << k) + 1) for k in range(2, 19)]
    ))

    suite.add("04_structured", "identical_stack", format_ops(
        [("b", 500, 99)] * 50 + [("c", 450, 550), ("c", 500, 500), ("c", 1, 1000)]
    ))
    suite.add("04_structured", "disjoint_chain", format_ops(
        [("b", 10 + i * 20, 9) for i in range(40)] +
        [("c", 1 + i * 20, 19 + i * 20) for i in range(40)] +
        [("c", 1, 1000)]
    ))
    suite.add("04_structured", "concentric_nested", format_ops(
        [("b", 50000, k * 2 - 1) for k in range(1, 200)] +
        [("c", 50000 - d, 50000 + d) for d in (0, 1, 10, 100, 198, 250)]
    ))
    suite.add("04_structured", "alternating_left_right", format_ops(
        [("b", 1000 + i if i % 2 == 0 else MAX_COLUMN - 1000 - i, 199) for i in range(120)] +
        [("c", 1, 5000), ("c", MAX_COLUMN - 5000, MAX_COLUMN), ("c", 1, MAX_COLUMN)]
    ))

    adv_rng = random.Random(20261222)
    adv_ops = []
    for i in range(150):
        half = 1 + (i * 3333) % 400000
        center = adv_rng.randint(half, MAX_COLUMN - half + 1)
        adv_ops.append(("b", center, half * 2 - 1))
        left_col = adv_rng.randint(1, MAX_COLUMN)
        right_col = adv_rng.randint(left_col, MAX_COLUMN)
        adv_ops.append(("c", left_col, right_col))
    suite.add("05_adversarial", "interleaved_wide", format_ops(adv_ops))

    peak_ops = []
    for i in range(1, 101):
        peak_ops.append(("b", 500000, 2 * i - 1))
        peak_ops.append(("b", 500000 + i, 2 * i - 1))
    for col in (499900, 499999, 500000, 500001, 500100, 500200):
        peak_ops.append(("c", col, col))
        peak_ops.append(("c", 499800, col))
    suite.add("05_adversarial", "peak_alignment", format_ops(peak_ops))

    suite.random_cases(build_random_case, seeds=32, per_seed=60)

    ex_ops_all = []
    for center in range(1, 6):
        max_h = min(center, 6 - center)
        for half in range(1, max_h + 1):
            ex_ops_all.append(("b", center, half * 2 - 1))
            for q_left in range(1, 6):
                for q_right in range(q_left, 6):
                    ex_ops_all.append(("c", q_left, q_right))
    suite.add("07_exhaustive", "all_small_n5", format_ops(ex_ops_all))

    ex_ops_pairs = []
    for c1 in range(1, 4):
        for h1 in range(1, min(c1, 4 - c1) + 1):
            for c2 in range(1, 4):
                for h2 in range(1, min(c2, 4 - c2) + 1):
                    ops = [("b", c1, h1 * 2 - 1), ("b", c2, h2 * 2 - 1)]
                    for q_left in range(1, 4):
                        for q_right in range(q_left, 4):
                            ops.append(("c", q_left, q_right))
                    ex_ops_pairs.append((f"pair_{c1}_{h1}_{c2}_{h2}", format_ops(ops)))
    for label, text in ex_ops_pairs[:4]:
        suite.add("07_exhaustive", label, text)

    max_in_ops = [("b", 500000 + (i % 2), 999999) for i in range(MAX_OPS)]
    max_in_text = format_ops(max_in_ops)
    suite.add("08_max_input", "all_max_builds", max_in_text, expected="")

    max_out_ops = [("b", 500000, 999999)] * 4000 + [("c", 1, MAX_COLUMN)] * (MAX_OPS - 4000)
    suite.add("09_max_output", "max_16digit_stream", format_ops(max_out_ops))

    suite.add(
        "10_format",
        "extra_spaces_blank_lines",
        "  4  \n\n  build    5   3  \n\n\nbuild   6    5\n  count   4   7  \n\ncount 1   10\n\n",
    )

    state_ops = []
    for round_idx in range(10):
        state_ops.append(("c", 1, 50))
        state_ops.append(("b", 10 + round_idx * 3, 5))
        state_ops.append(("c", 10 + round_idx * 3 - 2, 10 + round_idx * 3 + 2))
        state_ops.append(("c", 1, 50))
    suite.add("11_state", "cumulative_isolation", format_ops(state_ops))

    suite.add("12_numeric", "single_max_pyramid_gt_32bit", format_ops([
        ("b", 500000, 999999),
        ("c", 1, MAX_COLUMN),
        ("c", 500000, 500000),
        ("c", 1, 500000),
        ("c", 500001, MAX_COLUMN),
    ]))
    suite.add("12_numeric", "max_sum_5e16", format_ops(
        [("b", 500000, 999999)] * 199999 + [("c", 1, MAX_COLUMN)]
    ))
    suite.add("12_numeric", "extreme_diff_moments", format_ops(
        [("b", 500001, 999999)] * 99999 +
        [("b", 500000, 999999)] * 99999 +
        [("c", 1, 500001), ("c", 1, MAX_COLUMN)]
    ))

    long_run_text = build_phased_case(
        seed=20260113, phases=20, builds_per_phase=5000, counts_per_phase=5000, wide_bias=False
    )
    suite.add("13_long_run", "phased_200k_full_domain", long_run_text, expected=oracle_batch_prefix(long_run_text))

    extreme_text = build_phased_case(
        seed=20260114, phases=10, builds_per_phase=10000, counts_per_phase=10000, wide_bias=True
    )
    suite.add("14_extreme", "wide_200k_high_sum", extreme_text, expected=oracle_batch_prefix(extreme_text))

    env_text = "3\r\n\tbuild\t0005\t003\r\nbuild  00006\t005  \r\ncount\t0004\t00007"
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", env_text, expected=oracle_analytical(env_text), raw=True)

    mem_rng = random.Random(20260117)
    mem_ops = []
    for phase in range(10):
        mem_ops.append(("b", 1, 1))
        mem_ops.append(("b", MAX_COLUMN, 1))
        for _ in range(9998):
            mem_ops.append(random_pyramid(mem_rng, max_col=MAX_COLUMN))
        for _ in range(10000):
            mem_ops.append(random_query(mem_rng, max_col=MAX_COLUMN))
    mem_text = format_ops(mem_ops)
    suite.add("17_memory", "full_1m_bit_200k", mem_text, expected=oracle_batch_prefix(mem_text))

    prec_ops = []
    for offset in range(1, 200):
        prec_ops.append(("b", MAX_COLUMN - offset * 2, offset * 2 - 1))
    for query_end in (MAX_COLUMN - 1, MAX_COLUMN, MAX_COLUMN - 2, MAX_COLUMN - 399):
        for query_start in (1, 2, MAX_COLUMN - 401, query_end - 1, query_end):
            if query_start <= query_end:
                prec_ops.append(("c", query_start, query_end))
    suite.add("18_precision", "exact_halving_parity", format_ops(prec_ops))

    suite.skip(
        "16_recursion",
        "Operations are flat linear build and count commands with no tree, graph, or recursive nesting in the statement.",
    )
    suite.skip(
        "19_collision",
        "Column labels are fixed integers from 1 to 1000000 indexed directly with no hash table or string key lookup.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every count query asks for an exact cumulative block sum with no greedy choice, scheduling, or heuristic decision.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"{report['unique_inputs']} unique, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}"
    )


if __name__ == "__main__":
    main()
