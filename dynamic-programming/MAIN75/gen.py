#!/usr/bin/env python3
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1000000007
MAX_N = 500
MAX_H = 500
MAX_T = 10


def build_exact_table(max_n: int, max_h: int) -> list[list[int]]:
    eq = [[0] * (max_h + 1) for _ in range(max_n + 1)]
    prefix = [[0] * (max_h + 1) for _ in range(max_n + 1)]
    for h in range(max_h + 1):
        prefix[0][h] = 1
    eq[1][0] = 1
    for h in range(max_h + 1):
        prefix[1][h] = 1

    for h in range(1, max_h + 1):
        eq_prev = [eq[k][h - 1] for k in range(max_n + 1)]
        if h >= 2:
            le_prev2 = [prefix[k][h - 2] for k in range(max_n + 1)]
        else:
            le_prev2 = [1] + [0] * max_n

        upper = min(max_n, (1 << (h + 1)) - 1) if h <= 8 else max_n
        prev_upper = min(max_n, (1 << h) - 1) if h <= 9 else max_n

        for n in range(1, max_n + 1):
            if n <= h or n > upper:
                val = 0
            else:
                cross = 0
                low_left = max(h, n - 1 - prev_upper)
                high_left = min(n - 1, prev_upper)
                for left_size in range(low_left, high_left + 1):
                    cross += eq_prev[left_size] * le_prev2[n - 1 - left_size]
                both = 0
                if n >= 2 * h + 1:
                    low_both = max(h, n - 1 - prev_upper)
                    high_both = min(n - 1 - h, prev_upper)
                    for left_size in range(low_both, high_both + 1):
                        both += eq_prev[left_size] * eq_prev[n - 1 - left_size]
                val = (2 * cross + both) % MOD
            eq[n][h] = val
            prefix[n][h] = (prefix[n][h - 1] + val) % MOD
    return eq


def brute_counts(n: int) -> list[int]:
    counts = [0] * n
    seen = set()
    for perm in itertools.permutations(range(1, n + 1)):
        parent = [0] * (n + 1)
        left = [0] * (n + 1)
        right = [0] * (n + 1)
        depth = [0] * (n + 1)
        root = perm[0]
        max_depth = 0
        for value in perm[1:]:
            node = root
            while True:
                if value < node:
                    if left[node] == 0:
                        left[node] = value
                        parent[value] = node
                        depth[value] = depth[node] + 1
                        if depth[value] > max_depth:
                            max_depth = depth[value]
                        break
                    node = left[node]
                else:
                    if right[node] == 0:
                        right[node] = value
                        parent[value] = node
                        depth[value] = depth[node] + 1
                        if depth[value] > max_depth:
                            max_depth = depth[value]
                        break
                    node = right[node]
        key = tuple(parent[1:])
        if key not in seen:
            seen.add(key)
            counts[max_depth] += 1
    return counts


EQ_TABLE = build_exact_table(MAX_N, MAX_H)

for small_n in range(1, 7):
    assert brute_counts(small_n) == EQ_TABLE[small_n][:small_n]
assert EQ_TABLE[2][1] == 2
for spine_n in (1, 2, 5, 30, 64, 500):
    assert EQ_TABLE[spine_n][spine_n - 1] == pow(2, spine_n - 1, MOD)
for tree_h in range(0, 8):
    perfect_n = (1 << (tree_h + 1)) - 1
    assert EQ_TABLE[perfect_n][tree_h] == 1
    assert EQ_TABLE[perfect_n + 1][tree_h] == 0
for cat_n in range(1, 21):
    catalan = (math.comb(2 * cat_n, cat_n) // (cat_n + 1)) % MOD
    assert sum(EQ_TABLE[cat_n][:cat_n]) % MOD == catalan


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        n = int(tokens[pos])
        h = int(tokens[pos + 1])
        pos += 2
        if h >= n:
            out_lines.append("0")
        else:
            out_lines.append(str(EQ_TABLE[n][h]))
    return "\n".join(out_lines) + "\n"


def fmt_cases(pairs: list[tuple[int, int]]) -> str:
    return f"{len(pairs)}\n" + "".join(f"{n} {h}\n" for n, h in pairs)


def main() -> None:
    max_input_bytes = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_N} {MAX_H}\n")
    max_output_bytes = MAX_T * (len(str(MOD - 1)) + 1)

    suite = Suite(
        "MAIN75",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("1\n2 1\n")

    suite.add("02_tiny", "n1_h0", fmt_cases([(1, 0)]))
    suite.add("02_tiny", "n1_h1", fmt_cases([(1, 1)]))
    suite.add("02_tiny", "n2_all", fmt_cases([(2, 0), (2, 1), (2, 2)]))
    suite.add("02_tiny", "n3_all", fmt_cases([(3, 0), (3, 1), (3, 2), (3, 3)]))

    suite.add("03_boundary", "min_and_max", fmt_cases([
        (1, 0), (1, 500), (500, 0), (500, 1), (500, 499),
        (500, 500), (2, 500), (499, 499), (500, 2), (1, 2),
    ]))
    suite.add("03_boundary", "height_thresholds", fmt_cases([
        (255, 6), (255, 7), (256, 7), (256, 8), (500, 7),
        (500, 8), (500, 9), (127, 6), (128, 6), (31, 4),
    ]))
    suite.add("03_boundary", "perfect_trees", fmt_cases([
        (1, 0), (3, 1), (7, 2), (15, 3), (31, 4),
        (63, 5), (127, 6), (255, 7), (4, 1), (8, 2),
    ]))

    suite.add("04_structured", "all_equal_heavy", fmt_cases([(500, 499)] * 10))
    suite.add("04_structured", "increasing_diag", fmt_cases([
        (50 * i, 50 * i - 1) for i in range(1, 11)
    ]))
    suite.add("04_structured", "decreasing_diag", fmt_cases([
        (50 * i, 50 * i - 1) for i in range(10, 0, -1)
    ]))
    suite.add("04_structured", "fixed_n500_sweep", fmt_cases([
        (500, h) for h in (0, 8, 15, 30, 60, 120, 250, 400, 498, 499)
    ]))
    suite.add("04_structured", "fixed_h10_sweep", fmt_cases([
        (n, 10) for n in (10, 11, 12, 20, 50, 100, 200, 300, 400, 500)
    ]))
    suite.add("04_structured", "alternating_zero_pos", fmt_cases([
        (500, 7), (500, 8), (100, 100), (100, 99), (50, 0),
        (1, 0), (200, 201), (200, 199), (300, 5), (300, 299),
    ]))

    suite.add("05_adversarial", "max_height_single", fmt_cases([(500, 499)]))
    suite.add("05_adversarial", "mid_height_band", fmt_cases([
        (500, h) for h in range(245, 255)
    ]))
    suite.add("05_adversarial", "invalid_plus_max", fmt_cases([
        (500, 500), (500, 499), (499, 500), (499, 498), (498, 500),
        (498, 497), (500, 498), (499, 497), (498, 496), (497, 496),
    ]))
    suite.add("05_adversarial", "small_valid_then_500", fmt_cases([
        (1, 0), (2, 1), (3, 1), (4, 2), (5, 2),
        (6, 3), (7, 2), (8, 3), (9, 3), (500, 499),
    ]))

    def make_random(rng, count):
        pairs = []
        mode = rng.randrange(4)
        for _ in range(count):
            if mode == 0:
                n = rng.randint(1, MAX_N)
                h = rng.randint(0, MAX_H)
            elif mode == 1:
                n = rng.randint(1, 40)
                h = rng.randint(0, min(MAX_H, n + 5))
            elif mode == 2:
                n = rng.randint(250, MAX_N)
                h = rng.randint(max(0, n - 30), MAX_H)
            else:
                n = rng.randint(1, MAX_N)
                h = rng.randint(0, min(MAX_H, n - 1))
            pairs.append((n, h))
        return fmt_cases(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=10)

    exhaustive_pairs = [(n, h) for n in range(1, 6) for h in range(0, 6)]
    for batch_idx in range(0, len(exhaustive_pairs), MAX_T):
        batch = exhaustive_pairs[batch_idx : batch_idx + MAX_T]
        suite.add("07_exhaustive", f"small_b{batch_idx // MAX_T}", fmt_cases(batch))

    suite.add("08_max_input", "all_3digit_83b", fmt_cases([
        (500, 500), (500, 499), (499, 498), (498, 497), (497, 496),
        (496, 495), (495, 494), (494, 493), (493, 492), (492, 491),
    ]))

    nine_digit = sorted(
        ((EQ_TABLE[n][h], n, h) for n in range(1, MAX_N + 1) for h in range(n) if EQ_TABLE[n][h] >= 100000000),
        reverse=True,
    )
    top_ten = [(n, h) for _, n, h in nine_digit[:10]]
    suite.add("09_max_output", "top_10_nine_digit", fmt_cases(top_ten))
    next_ten = [(n, h) for _, n, h in nine_digit[10:20]]
    suite.add("09_max_output", "next_10_nine_digit", fmt_cases(next_ten))

    suite.add(
        "10_format",
        "blank_lines",
        "5\n\n1 0\n\n2 1\n\n10 5\n\n50 12\n\n500 499\n",
        raw=True,
        expected=oracle("5 1 0 2 1 10 5 50 12 500 499"),
    )
    suite.add(
        "10_format",
        "padded_spaces",
        "  4   \n   3   2  \n  50   25\n   500\t498 \n 1 0 \n",
        raw=True,
        expected=oracle("4 3 2 50 25 500 498 1 0"),
    )

    suite.add("11_state", "mixed_reset", fmt_cases([
        (500, 499), (1, 0), (500, 499), (500, 500), (2, 1),
        (255, 7), (256, 7), (500, 499), (1, 1), (500, 8),
    ]))
    suite.add("11_state", "repeated_small", fmt_cases([
        (4, 2), (4, 2), (4, 3), (4, 3), (4, 1),
        (4, 1), (4, 0), (4, 0), (4, 4), (4, 4),
    ]))

    smallest_nonzero = sorted(
        ((EQ_TABLE[n][h], n, h) for n in range(1, MAX_N + 1) for h in range(n) if EQ_TABLE[n][h] > 0)
    )
    suite.add("12_numeric", "power_two_edges", fmt_cases([
        (30, 29), (31, 30), (32, 31), (33, 32), (62, 61),
        (63, 62), (64, 63), (65, 64), (499, 498), (500, 499),
    ]))
    suite.add("12_numeric", "residue_extremes", fmt_cases([
        (nine_digit[0][1], nine_digit[0][2]),
        (nine_digit[1][1], nine_digit[1][2]),
        (smallest_nonzero[0][1], smallest_nonzero[0][2]),
        (smallest_nonzero[-1][1], smallest_nonzero[-1][2]),
        (500, 498), (499, 497), (498, 496), (497, 495), (496, 494), (495, 493),
    ]))

    suite.add("13_long_run", "heavy_490_499", fmt_cases([
        (500, h) for h in range(490, 500)
    ]))
    suite.add("13_long_run", "heavy_480_489", fmt_cases([
        (500, h) for h in range(480, 490)
    ]))

    suite.add("14_extreme", "combined_maxima", fmt_cases([
        (500, 500), (500, 499), (500, 498), (500, 497), (500, 250),
        (500, 249), (500, 100), (top_ten[0][0], top_ten[0][1]),
        (top_ten[1][0], top_ten[1][1]), (top_ten[2][0], top_ten[2][1]),
    ]))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n1 0\n2 1\n500 499",
        raw=True,
        expected=oracle("3 1 0 2 1 500 499"),
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "003\n001 000\n002 001\n00500 00499\n",
        raw=True,
        expected=oracle("3 1 0 2 1 500 499"),
    )
    suite.add(
        "15_envelope",
        "crlf_and_tabs",
        "4\r\n500\t499 \r\n\t\r\n255\t7\r\n 1\t0\t\r\n499  498\r\n",
        raw=True,
        expected=oracle("4 500 499 255 7 1 0 499 498"),
    )

    suite.add("16_recursion", "deep_heights_a", fmt_cases([
        (500 - i, 499 - i) for i in range(10)
    ]))
    suite.add("16_recursion", "deep_heights_b", fmt_cases([
        (500 - i, 498 - i) for i in range(10)
    ]))

    suite.add("17_memory", "full_table_low_h", fmt_cases([
        (500, 200 + i) for i in range(10)
    ]))
    suite.add("17_memory", "full_table_high_h", fmt_cases([
        (500, 400 + i) for i in range(10)
    ]))

    suite.skip(
        "18_precision",
        "The statement asks for exact integer counts modulo 1000000007 with no floating-point or rounding operations.",
    )
    suite.skip(
        "19_collision",
        "The input contains only bounded integer pairs N and H up to 500, using a direct table rather than hash containers.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem counts exact labeled binary search trees modulo 1000000007 and has no greedy or heuristic objective.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"level={report['suite_level']}, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    main()
