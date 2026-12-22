#!/usr/bin/env python3
"""Test generator and independent oracle for SPOJ PAML."""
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


def oracle_greedy_passes(strengths):
    ordered = sorted(strengths)
    total = len(ordered)
    used = [False] * total
    remaining = total
    stacks = 0
    max_height = 0
    while remaining > 0:
        height = 0
        for idx in range(total):
            if not used[idx] and ordered[idx] >= height:
                used[idx] = True
                height += 1
                remaining -= 1
        stacks += 1
        if height > max_height:
            max_height = height
    return stacks, max_height


def oracle_tallest_fit(strengths):
    ordered = sorted(strengths)
    heights = []
    for cap in ordered:
        for idx in range(len(heights)):
            if heights[idx] <= cap:
                heights[idx] += 1
                break
        else:
            heights.append(1)
    return len(heights), max(heights)


def oracle_brute(strengths):
    ordered = sorted(strengths)
    total = len(ordered)
    best_stacks = total + 1
    best_height = 0
    heights = []

    def dfs(pos):
        nonlocal best_stacks, best_height
        if len(heights) > best_stacks:
            return
        if pos == total:
            cur_stacks = len(heights)
            cur_height = max(heights)
            if cur_stacks < best_stacks or (cur_stacks == best_stacks and cur_height > best_height):
                best_stacks = cur_stacks
                best_height = cur_height
            return
        cap = ordered[pos]
        seen = set()
        for idx in range(len(heights)):
            cur = heights[idx]
            if cur <= cap and cur not in seen:
                seen.add(cur)
                heights[idx] = cur + 1
                dfs(pos + 1)
                heights[idx] = cur
        heights.append(1)
        dfs(pos + 1)
        heights.pop()

    dfs(0)
    return best_stacks, best_height


def verify_oracles():
    assert oracle_greedy_passes([0, 1, 2, 3, 4]) == (1, 5)
    assert oracle_tallest_fit([0, 1, 2, 3, 4]) == (1, 5)
    assert oracle_brute([0, 1, 2, 3, 4]) == (1, 5)
    assert oracle_greedy_passes([0, 1, 0, 2, 0, 1, 1, 2, 10]) == (3, 4)
    assert oracle_tallest_fit([0, 1, 0, 2, 0, 1, 1, 2, 10]) == (3, 4)
    assert oracle_greedy_passes([1, 1, 1]) == (2, 2)
    assert oracle_brute([1, 1, 1]) == (2, 2)
    assert oracle_greedy_passes([0, 0, 1, 2, 10]) == (2, 4)
    assert oracle_brute([0, 0, 1, 2, 10]) == (2, 4)
    rng = random.Random(17)
    for _ in range(60):
        count = rng.randint(1, 8)
        values = [rng.randint(0, 6) for _ in range(count)]
        gp = oracle_greedy_passes(values)
        tf = oracle_tallest_fit(values)
        br = oracle_brute(values)
        assert gp == tf == br


def solve_stream(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    pos = 1
    out_lines = []
    for case_idx in range(1, case_count + 1):
        clone_count = int(tokens[pos])
        pos += 1
        strengths = [int(tokens[pos + offset]) for offset in range(clone_count)]
        pos += clone_count
        min_stacks, max_height = oracle_greedy_passes(strengths)
        out_lines.append(f"Case #{case_idx}: {min_stacks} {max_height}")
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def fmt_cases(cases):
    lines = [str(len(cases))]
    for values in cases:
        lines.append(str(len(values)))
        lines.append(" ".join(str(val) for val in values))
    return "\n".join(lines) + "\n"


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        bucket = idx % 10
        if bucket == 0:
            count = 1
            values = [rng.randint(0, 100)]
        elif bucket in (1, 2):
            count = rng.randint(2, 12)
            values = [rng.randint(0, 5) for _ in range(count)]
        elif bucket in (3, 4):
            count = rng.randint(10, 40)
            values = [rng.randint(0, 20) for _ in range(count)]
        elif bucket in (5, 6):
            count = rng.randint(30, 100)
            values = [rng.randint(0, 100) for _ in range(count)]
        elif bucket == 7:
            count = rng.randint(20, 100)
            values = [rng.choice([0, 1, 2, 3, 5, 10, 50, 100]) for _ in range(count)]
        elif bucket == 8:
            count = rng.randint(5, 60)
            high = rng.randint(0, 8)
            values = [rng.randint(0, high) for _ in range(count)]
        else:
            count = 100
            values = [rng.randint(0, 100) for _ in range(count)]
        cases.append(values)
    return fmt_cases(cases)


def main():
    verify_oracles()
    suite = Suite(
        "PAML",
        solve_stream,
        ROOT,
        level=2,
        max_input_bytes=404_000,
        max_output_bytes=16_893,
    )

    suite.sample("2\n5\n0 1 2 3 4\n9\n0 1 0 2 0 1 1 2 10\n")

    suite.add("02_tiny", "n1_singletons", fmt_cases([[0], [1], [2], [50], [100]]))
    suite.add("02_tiny", "n2_pairs", fmt_cases([[0, 0], [0, 1], [1, 0], [1, 1], [0, 100], [100, 100]]))
    suite.add("02_tiny", "n3_triples", fmt_cases([[0, 0, 0], [0, 0, 1], [0, 1, 1], [1, 1, 1], [0, 1, 2], [2, 2, 2]]))

    suite.add("03_boundary", "all_min_strength_100", fmt_cases([[0] * 100]))
    suite.add("03_boundary", "all_max_strength_100", fmt_cases([[100] * 100]))
    suite.add("03_boundary", "ramp_0_to_99", fmt_cases([list(range(100)), list(range(99, -1, -1))]))
    suite.add("03_boundary", "ramp_1_to_100", fmt_cases([list(range(1, 101)), list(range(100, 0, -1))]))
    suite.add("03_boundary", "off_by_one_caps", fmt_cases([
        [0] * 99 + [100],
        [0] * 98 + [1, 100],
        [99] * 100,
        [1] * 100,
        [98] * 99 + [99],
        [0] * 50 + [1] * 50,
    ]))

    suite.add("04_structured", "sorted_and_reversed", fmt_cases([
        [idx // 5 for idx in range(100)],
        [idx // 5 for idx in range(99, -1, -1)],
        [idx % 10 for idx in range(100)],
    ]))
    suite.add("04_structured", "all_equal_levels", fmt_cases([[val] * 100 for val in (0, 1, 2, 3, 4, 9, 10, 24, 25, 49, 50, 99, 100)]))
    suite.add("04_structured", "alternating_extremes", fmt_cases([
        [0 if idx % 2 == 0 else 100 for idx in range(100)],
        [100 if idx % 2 == 0 else 0 for idx in range(100)],
        [0, 1, 0, 2, 0, 3] * 16 + [0, 1, 2, 3],
    ]))
    suite.add("04_structured", "clustered_steps", fmt_cases([
        [0] * 10 + [9] * 10 + [19] * 10 + [99] * 70,
        [0] * 33 + [33] * 33 + [66] * 34,
        [2] * 25 + [5] * 25 + [10] * 25 + [100] * 25,
    ]))

    suite.add("05_adversarial", "late_bottleneck", fmt_cases([
        [0] * 10 + [1] * 10 + [2] * 79 + [100],
        [1] * 50 + [2] * 49 + [100],
        [0] + [1] * 98 + [100],
        [0, 1] + [2] * 97 + [3],
    ]))
    suite.add("05_adversarial", "exact_divisibility_edges", fmt_cases([
        [cap] * ((cap + 1) * k) for cap, k in [(0, 10), (1, 10), (2, 10), (3, 10), (4, 10), (9, 10)]
    ] + [
        [cap] * ((cap + 1) * k + 1) for cap, k in [(0, 10), (1, 10), (2, 10), (3, 10), (4, 10), (9, 9)]
    ]))
    suite.add("05_adversarial", "single_gap_blocks_height", fmt_cases([
        [0, 1, 2, 3, 4, 4, 4, 4, 4, 4],
        [0, 0, 1, 1, 2, 2, 3, 3, 3, 100],
        [5] * 6 + [10] * 10 + [100] * 84,
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        binary_cases = []
        for length in range(1, 9):
            for combo in itertools.product((0, 1), repeat=length):
                binary_cases.append(list(combo))
        yield "all_binary_n1_to_8", fmt_cases(binary_cases)

        sorted_small = []
        for length in range(1, 6):
            for combo in itertools.combinations_with_replacement((0, 1, 2, 3), length):
                sorted_small.append(list(combo))
        yield "all_sorted_n1_to_5_s0_to_3", fmt_cases(sorted_small)

        yield "all_perms_n4", fmt_cases([list(p) for p in itertools.permutations((0, 1, 2, 3))])

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = [[100] * 100 for _ in range(1000)]
    suite.add("08_max_input", "t1000_n100_all_100", fmt_cases(max_in_cases))

    max_out_cases = [[idx // 10 for idx in range(100)] for _ in range(1000)]
    suite.add("09_max_output", "t1000_10_by_10", fmt_cases(max_out_cases))

    suite.add(
        "10_format",
        "extra_spaces_and_blanks",
        "\n\n  3  \n\n  5 \n  0   1   2\n  3   4  \n\n"
        "  9\n0  1  0\n2  0  1\n1  2  10\n\n"
        "1\n  0  \n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "one_strength_per_line",
        "2\n5\n0\n1\n2\n3\n4\n4\n0\n0\n1\n2\n",
    )

    suite.add("11_state", "alternating_large_and_tiny", fmt_cases(
        [[0] * 100, [100], [100] * 100, [0], [0, 1, 2, 3, 4], [0] * 50 + [1] * 50] * 40
    ))
    suite.add("11_state", "decreasing_then_increasing_sizes", fmt_cases(
        [[idx % 10 for idx in range(n)] for n in range(100, 0, -1)]
        + [[0] * n for n in range(1, 101)]
    ))

    suite.add("12_numeric", "max_counts_and_caps", fmt_cases([
        [0] * 100,
        [1] * 100,
        [99] * 100,
        [100] * 100,
        [0] * 99 + [100],
        list(range(100)),
        [100 - idx for idx in range(100)],
        [50] * 50 + [51] * 50,
    ]))

    lr_rng = random.Random(20261313)
    suite.add("13_long_run", "t1000_n100_ramps_and_zeros", fmt_cases(
        [list(range(100)) if idx % 3 == 0 else ([0] * 100 if idx % 3 == 1 else [lr_rng.randint(0, 100) for _ in range(100)]) for idx in range(1000)]
    ))
    suite.add("13_long_run", "t1000_n100_shuffled_dense", fmt_cases(
        [[lr_rng.randint(0, 20) for _ in range(100)] for _ in range(1000)]
    ))

    ext_rng = random.Random(20261414)
    extreme_cases = []
    for idx in range(1000):
        if idx % 4 == 0:
            extreme_cases.append([0] * 100)
        elif idx % 4 == 1:
            extreme_cases.append([100] * 100)
        elif idx % 4 == 2:
            extreme_cases.append([idx_val % 10 for idx_val in range(100)])
        else:
            vals = [ext_rng.randint(0, 100) for _ in range(100)]
            vals[0] = 0
            vals[-1] = 100
            extreme_cases.append(vals)
    suite.add("14_extreme", "t1000_n100_combined_max", fmt_cases(extreme_cases))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        "0003\r\n"
        "005\r\n000\t001   002\t003\t004  \r\n\r\n"
        "009\r\n00\t01\t00\t02\t00\t01\t01\t02\t010\r\n"
        "001\r\n0100",
        expected="Case #1: 1 5\nCase #2: 3 4\nCase #3: 1 1\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_case_count_and_spaces",
        "  0002  \n  0001  \n  0000  \n  0004  \n  0000  0000  0001  0001  \n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "PAML operates on flat strength multisets solved iteratively with a fixed counting array and zero recursion.",
    )

    mem_cases = [[(idx + offset) % 101 for offset in range(100)] for idx in range(1000)]
    suite.add("17_memory", "multi_chunk_buffer_t1000_n100", fmt_cases(mem_cases))

    suite.skip(
        "18_precision",
        "PAML uses only exact integer strengths, clone counts, stack counts, and heights in 0..100 with no floating point.",
    )

    suite.add("19_collision", "all_equal_and_two_bucket_clusters", fmt_cases([
        [0] * 100,
        [1] * 100,
        [50] * 100,
        [100] * 100,
        [0] * 50 + [100] * 50,
        [1] * 50 + [99] * 50,
        [49] * 50 + [50] * 50,
    ]))

    suite.add("20_heuristic_trap", "shortest_fit_and_zero_count_traps", fmt_cases([
        [0, 1, 0, 2, 0, 1, 1, 2, 10],
        [0, 0, 1, 2, 2, 3],
        [0, 0, 1, 2, 10],
        [1, 1, 1],
        [0, 1, 1, 1],
        [0, 2, 2, 2, 2],
        [0, 0, 1, 1, 1],
        [10, 4, 3, 2, 1, 0],
        [100, 0, 0, 1, 1, 2, 2, 3],
        [0, 0, 0, 1, 1, 1, 1, 1],
    ]))

    suite.write()


if __name__ == "__main__":
    main()
