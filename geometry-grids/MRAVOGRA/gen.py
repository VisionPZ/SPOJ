#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def count_sum_lt(r1, r2, c1, c2, threshold):
    width = c2 - c1 + 1
    u_lo = threshold - c1 - r2
    u_hi = threshold - c1 - r1
    total = 0
    mid_lo = max(1, u_lo)
    mid_hi = min(width - 1, u_hi)
    if mid_lo <= mid_hi:
        total += (mid_lo + mid_hi) * (mid_hi - mid_lo + 1) // 2
    full_lo = max(width, u_lo)
    if full_lo <= u_hi:
        total += width * (u_hi - full_lo + 1)
    return total


def count_sum_eq(r1, r2, c1, c2, threshold):
    lo = max(r1, threshold - c2)
    hi = min(r2, threshold - c1)
    return max(0, hi - lo + 1)


def count_diff_lt(r1, r2, c1, c2, threshold):
    return count_sum_lt(r1, r2, -c2, -c1, threshold)


def count_diff_eq(r1, r2, c1, c2, threshold):
    return count_sum_eq(r1, r2, -c2, -c1, threshold)


def split_intervals(lo, hi, cuts):
    result = []
    cur = lo
    for cut in sorted(set(cuts)):
        if cut < lo or cut > hi:
            continue
        if cur < cut:
            result.append((cur, cut - 1))
        result.append((cut, cut))
        cur = cut + 1
    if cur <= hi:
        result.append((cur, hi))
    return result


def split_by_half_lines(lo, hi, twice_values):
    points = []
    for twice_val in twice_values:
        if twice_val % 2 == 0:
            mid = twice_val // 2
            if lo <= mid <= hi:
                points.append(mid)
                points.append(mid + 1)
        else:
            right = twice_val // 2 + 1
            if lo < right <= hi:
                points.append(right)
    breaks = sorted(set(x for x in points if lo < x <= hi))
    result = []
    cur = lo
    for b in breaks:
        result.append((cur, b - 1))
        cur = b
    result.append((cur, hi))
    return result


def oracle_quadrants(rows, cols, umbrellas):
    if len(umbrellas) <= 1 or rows <= 0 or cols <= 0:
        return 0
    row_cuts = [u[0] for u in umbrellas]
    col_cuts = [u[1] for u in umbrellas]
    r_intervals = split_intervals(1, rows, row_cuts)
    c_intervals = split_intervals(1, cols, col_cuts)
    wet = 0
    for r1, r2 in r_intervals:
        for c1, c2 in c_intervals:
            quads = {}
            for hr, vc in umbrellas:
                if hr <= r1 and vc <= c1:
                    key = (1, 1)
                    offset = -hr - vc
                elif hr <= r1 and vc >= c2:
                    key = (1, -1)
                    offset = -hr + vc
                elif hr >= r2 and vc <= c1:
                    key = (-1, 1)
                    offset = hr - vc
                else:
                    key = (-1, -1)
                    offset = hr + vc
                if key not in quads or offset < quads[key][0]:
                    quads[key] = [offset, 1]
                elif offset == quads[key][0]:
                    quads[key][1] += 1

            r_splits = []
            c_splits = []
            if (1, 1) in quads and (-1, 1) in quads:
                r_splits.append(quads[(-1, 1)][0] - quads[(1, 1)][0])
            if (1, -1) in quads and (-1, -1) in quads:
                r_splits.append(quads[(-1, -1)][0] - quads[(1, -1)][0])
            if (1, 1) in quads and (1, -1) in quads:
                c_splits.append(quads[(1, -1)][0] - quads[(1, 1)][0])
            if (-1, 1) in quads and (-1, -1) in quads:
                c_splits.append(quads[(-1, -1)][0] - quads[(-1, 1)][0])

            for sr1, sr2 in split_by_half_lines(r1, r2, r_splits):
                for sc1, sc2 in split_by_half_lines(c1, c2, c_splits):
                    area = (sr2 - sr1 + 1) * (sc2 - sc1 + 1)
                    items = []
                    for (sr, sc), (off, cnt) in quads.items():
                        items.append([sr, sc, off, cnt])
                    alive = [True] * len(items)
                    for i in range(len(items)):
                        for j in range(i + 1, len(items)):
                            if not alive[i] or not alive[j]:
                                continue
                            sr_i, sc_i, off_i, cnt_i = items[i]
                            sr_j, sc_j, off_j, cnt_j = items[j]
                            if sr_i == sr_j or sc_i == sc_j:
                                di = sr_i * sr1 + sc_i * sc1 + off_i
                                dj = sr_j * sr1 + sc_j * sc1 + off_j
                                if di < dj:
                                    alive[j] = False
                                elif dj < di:
                                    alive[i] = False
                                else:
                                    items[i][3] += cnt_j
                                    alive[j] = False
                    survivors = [items[k] for k in range(len(items)) if alive[k]]
                    if len(survivors) == 1:
                        if survivors[0][3] >= 2:
                            wet += area
                    elif len(survivors) == 2:
                        s0, s1 = survivors[0], survivors[1]
                        sr0, sc0, off0, cnt0 = s0
                        sr1_s, sc1_s, off1, cnt1 = s1
                        if sr0 == -sr1_s and sc0 == -sc1_s:
                            if sr0 == 1 and sc0 == 1:
                                diff = off1 - off0
                                if diff % 2 == 0:
                                    tie_t = diff // 2
                                    lt_t = tie_t
                                    gt_t = tie_t + 1
                                    tie_cnt = count_sum_eq(sr1, sr2, sc1, sc2, tie_t)
                                else:
                                    lt_t = diff // 2 + 1
                                    gt_t = lt_t
                                    tie_cnt = 0
                                lt_cnt = count_sum_lt(sr1, sr2, sc1, sc2, lt_t)
                                gt_cnt = area - count_sum_lt(sr1, sr2, sc1, sc2, gt_t)
                                wet += tie_cnt
                                if cnt0 >= 2:
                                    wet += lt_cnt
                                if cnt1 >= 2:
                                    wet += gt_cnt
                            elif sr0 == -1 and sc0 == -1:
                                diff = off0 - off1
                                if diff % 2 == 0:
                                    tie_t = diff // 2
                                    lt_t = tie_t
                                    gt_t = tie_t + 1
                                    tie_cnt = count_sum_eq(sr1, sr2, sc1, sc2, tie_t)
                                else:
                                    lt_t = diff // 2 + 1
                                    gt_t = lt_t
                                    tie_cnt = 0
                                lt_cnt = count_sum_lt(sr1, sr2, sc1, sc2, lt_t)
                                gt_cnt = area - count_sum_lt(sr1, sr2, sc1, sc2, gt_t)
                                wet += tie_cnt
                                if cnt1 >= 2:
                                    wet += lt_cnt
                                if cnt0 >= 2:
                                    wet += gt_cnt
                            elif sr0 == 1 and sc0 == -1:
                                diff = off1 - off0
                                if diff % 2 == 0:
                                    tie_t = diff // 2
                                    lt_t = tie_t
                                    gt_t = tie_t + 1
                                    tie_cnt = count_diff_eq(sr1, sr2, sc1, sc2, tie_t)
                                else:
                                    lt_t = diff // 2 + 1
                                    gt_t = lt_t
                                    tie_cnt = 0
                                lt_cnt = count_diff_lt(sr1, sr2, sc1, sc2, lt_t)
                                gt_cnt = area - count_diff_lt(sr1, sr2, sc1, sc2, gt_t)
                                wet += tie_cnt
                                if cnt0 >= 2:
                                    wet += lt_cnt
                                if cnt1 >= 2:
                                    wet += gt_cnt
                            else:
                                diff = off0 - off1
                                if diff % 2 == 0:
                                    tie_t = diff // 2
                                    lt_t = tie_t
                                    gt_t = tie_t + 1
                                    tie_cnt = count_diff_eq(sr1, sr2, sc1, sc2, tie_t)
                                else:
                                    lt_t = diff // 2 + 1
                                    gt_t = lt_t
                                    tie_cnt = 0
                                lt_cnt = count_diff_lt(sr1, sr2, sc1, sc2, lt_t)
                                gt_cnt = area - count_diff_lt(sr1, sr2, sc1, sc2, gt_t)
                                wet += tie_cnt
                                if cnt1 >= 2:
                                    wet += lt_cnt
                                if cnt0 >= 2:
                                    wet += gt_cnt
                        else:
                            raise AssertionError(f"unexpected survivors {survivors}")
                    else:
                        raise AssertionError(f"expected <= 2 survivors, got {survivors}")
    return wet


def oracle_bruteforce(rows, cols, umbrellas):
    if len(umbrellas) <= 1 or rows <= 0 or cols <= 0:
        return 0
    wet = 0
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            best = 10**9
            cnt = 0
            for hr, vc in umbrellas:
                d = abs(r - hr) + abs(c - vc)
                if d < best:
                    best = d
                    cnt = 1
                elif d == best:
                    cnt += 1
            if cnt >= 2:
                wet += 1
    return wet


def parse_case(text):
    tokens = text.split()
    rows = int(tokens[0])
    cols = int(tokens[1])
    count = int(tokens[2])
    umbrellas = []
    pos = 3
    for _ in range(count):
        umbrellas.append((int(tokens[pos]), int(tokens[pos + 1])))
        pos += 2
    return rows, cols, umbrellas


def oracle(text):
    rows, cols, umbrellas = parse_case(text)
    ans = oracle_quadrants(rows, cols, umbrellas)
    if rows * cols <= 2000:
        bf = oracle_bruteforce(rows, cols, umbrellas)
        assert ans == bf, f"mismatch {ans} vs {bf} for {rows}x{cols} {umbrellas}"
    return str(ans)


def fmt(rows, cols, umbrellas, sep="\n"):
    lines = [f"{rows} {cols}", str(len(umbrellas))]
    for hr, vc in umbrellas:
        lines.append(f"{hr} {vc}")
    return sep.join(lines) + "\n"


def self_check():
    assert oracle_bruteforce(10, 10, [(4, 4), (4, 6), (6, 4), (9, 9)]) == 19
    assert oracle_quadrants(10, 10, [(4, 4), (4, 6), (6, 4), (9, 9)]) == 19
    assert oracle_quadrants(9, 9, [(2, 2), (5, 5), (8, 8)]) == 36
    assert oracle_quadrants(100, 100, [(50, 50), (50, 51)]) == 0


def unique_points(rng, rows, cols, count):
    chosen = set()
    while len(chosen) < count:
        chosen.add((rng.randint(1, rows), rng.randint(1, cols)))
    return list(chosen)


def main():
    self_check()
    suite = Suite(
        "MRAVOGRA",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=135,
        max_output_bytes=10,
    )

    suite.sample(fmt(10, 10, [(4, 4), (4, 6), (6, 4), (9, 9)]))
    suite.add("01_sample", "sample2", fmt(9, 9, [(2, 2), (5, 5), (8, 8)]))
    suite.add("01_sample", "sample3", fmt(100, 100, [(50, 50), (50, 51)]))

    suite.add("02_tiny", "one_by_one", fmt(1, 1, [(1, 1)]))
    suite.add("02_tiny", "one_by_two", fmt(1, 2, [(1, 1), (1, 2)]))
    suite.add("02_tiny", "one_by_three_ends", fmt(1, 3, [(1, 1), (1, 3)]))
    suite.add("02_tiny", "three_by_one_ends", fmt(3, 1, [(1, 1), (3, 1)]))
    suite.add("02_tiny", "two_by_three_ends", fmt(2, 3, [(1, 1), (2, 3)]))
    suite.add("02_tiny", "one_by_four_mid", fmt(1, 4, [(1, 2), (1, 3)]))
    suite.add("02_tiny", "single_large_grid", fmt(30000, 30000, [(15000, 15000)]))

    suite.add("03_boundary", "corners_4", fmt(30000, 30000, [(1, 1), (1, 30000), (30000, 1), (30000, 30000)]))
    suite.add("03_boundary", "opp_corners_even", fmt(30000, 30000, [(1, 1), (30000, 30000)]))
    suite.add("03_boundary", "opp_corners_odd", fmt(29999, 29999, [(1, 1), (29999, 29999)]))
    suite.add("03_boundary", "thin_row_max", fmt(1, 30000, [(1, 1), (1, 15000), (1, 15001), (1, 30000)]))
    suite.add("03_boundary", "thin_col_max", fmt(30000, 1, [(1, 1), (14999, 1), (15001, 1), (30000, 1)]))
    suite.add("03_boundary", "adjacent_pair_corner", fmt(30000, 30000, [(1, 1), (1, 2)]))
    suite.add("03_boundary", "diag_step_two", fmt(30000, 30000, [(14000, 14000), (14002, 14002)]))
    suite.add("03_boundary", "near_max_border", fmt(30000, 29999, [(1, 2), (2, 1), (29999, 29999), (30000, 29998)]))

    suite.add("04_structured", "same_row_10", fmt(500, 500, [(250, 50 * i) for i in range(1, 11)]))
    suite.add("04_structured", "same_col_10", fmt(500, 500, [(50 * i, 250) for i in range(1, 11)]))
    suite.add("04_structured", "main_diag_10", fmt(200, 200, [(20 * i, 20 * i) for i in range(1, 11)]))
    suite.add("04_structured", "anti_diag_10", fmt(200, 200, [(20 * i, 201 - 20 * i) for i in range(1, 11)]))
    suite.add("04_structured", "plus_shape", fmt(100, 100, [(50, 50), (49, 50), (51, 50), (50, 49), (50, 51)]))
    suite.add("04_structured", "diamond_4", fmt(200, 200, [(100, 80), (100, 120), (80, 100), (120, 100)]))
    suite.add("04_structured", "two_rows_five_cols", fmt(100, 100, [(30, 10 * i) for i in range(1, 6)] + [(70, 10 * i) for i in range(1, 6)]))
    suite.add("04_structured", "reverse_order_cols", fmt(100, 100, [(10 + i, 90 - 7 * i) for i in range(10)]))
    suite.add("04_structured", "tight_cluster_2x5", fmt(1000, 1000, [(500, 500 + i) for i in range(5)] + [(501, 500 + i) for i in range(5)]))

    suite.add("05_adversarial", "shadowed_quad_ties", fmt(1000, 1000, [(100, 100), (100, 900), (900, 100), (900, 900), (500, 500)]))
    suite.add("05_adversarial", "many_same_col_pairs", fmt(30000, 30000, [(1000 + i * 2, 15000) for i in range(10)]))
    suite.add("05_adversarial", "neg_key_diff_row", fmt(30000, 30000, [(1, 1), (30000, 2), (2, 29999), (29999, 30000), (15000, 15000)]))
    suite.add("05_adversarial", "alternating_parity_10", fmt(30000, 30000, [(1000 * i, 1000 * i + (i % 2)) for i in range(1, 11)]))
    suite.add("05_adversarial", "double_column_spread", fmt(30000, 30000, [(1, 10000), (30000, 10000), (1, 10002), (30000, 10002), (1, 20000), (30000, 20000), (1, 20002), (30000, 20002), (15000, 15000), (15000, 15002)]))
    suite.add("05_adversarial", "three_way_center_tie", fmt(2000, 2000, [(1000, 1000), (1000, 1004), (1002, 1002), (998, 1002), (1002, 998), (998, 998), (998, 1006), (1002, 1006), (1004, 1000), (996, 1000)]))

    def make_random(rng, seed_idx):
        if seed_idx < 12:
            rows = rng.randint(1, 30)
            cols = rng.randint(1, 30)
        elif seed_idx < 24:
            rows = rng.randint(30, 500)
            cols = rng.randint(30, 500)
        else:
            rows = rng.randint(5000, 30000)
            cols = rng.randint(5000, 30000)
        count = rng.randint(1, min(10, rows * cols))
        return fmt(rows, cols, unique_points(rng, rows, cols, count))

    for seed in range(36):
        rng = random.Random(20260000 + seed * 7919)
        suite.add("06_random", f"s{seed:02d}", make_random(rng, seed), seed=seed)

    cells_2x2 = [(1, 1), (1, 2), (2, 1), (2, 2)]
    ex_idx = 0
    for size in range(1, 5):
        for subset in itertools.combinations(cells_2x2, size):
            suite.add("07_exhaustive", f"g2x2_{ex_idx:02d}", fmt(2, 2, list(subset)))
            ex_idx += 1

    max_pts = [
        (30000, 30000), (30000, 29999), (30000, 29998), (30000, 29997), (30000, 29996),
        (29999, 30000), (29999, 29999), (29999, 29998), (29999, 29997), (29999, 29996),
    ]
    suite.add("08_max_input", "max_bytes_135", fmt(30000, 30000, max_pts))

    suite.add("09_max_output", "max_wet_9_digits", fmt(30000, 30000, [(15000, 15000), (15002, 15002)]))
    suite.add("09_max_output", "max_wet_two_cols", fmt(30000, 30000, [(1, 1), (1, 3)]))

    suite.add("10_format", "extra_spaces_blank_lines", "10   10\n\n4\n  4   4  \n4\t6\n\n6 4\n9   9\n", raw=True, expected="19\n")
    suite.add("10_format", "crlf_sample1", fmt(10, 10, [(4, 4), (4, 6), (6, 4), (9, 9)]).replace("\n", "\r\n"), raw=True, expected="19\n")

    suite.add("11_state", "repeat_max_grid", fmt(30000, 30000, [(10000, 10000), (20000, 20000), (10000, 20000), (20000, 10000)]))
    suite.add("11_state", "asymmetric_rects", fmt(25000, 15000, [(1, 1), (25000, 15000), (12500, 7500), (12500, 7502)]))

    suite.add("12_numeric", "full_grid_max_area", fmt(30000, 30000, [(14999, 14999), (15001, 15001)]))
    suite.add("12_numeric", "full_grid_odd_parity", fmt(30000, 30000, [(14999, 15000), (15000, 15001)]))
    suite.add("12_numeric", "extreme_left_right_diff", fmt(30000, 30000, [(1, 1), (30000, 1), (1, 30000), (30000, 30000), (15000, 2), (15000, 29999), (2, 15000), (29999, 15000), (15000, 14999), (15000, 15001)]))

    suite.add("13_long_run", "worst_10_spread", fmt(30000, 30000, [(1 + 3333 * i, 1 + 3333 * i) for i in range(10)]))
    suite.add("13_long_run", "worst_10_distinct_cols", fmt(30000, 30000, [(29999 - 2500 * i, 1 + 3300 * i) for i in range(10)]))

    suite.add("14_extreme", "max_all_dimensions", fmt(30000, 30000, [(10000, 10000), (10000, 20000), (20000, 10000), (20000, 20000), (10000, 15000), (20000, 15000), (15000, 10000), (15000, 20000), (15000, 14998), (15000, 15002)]))

    suite.add("15_envelope", "no_trailing_nl", "10 10\n4\n4 4\n4 6\n6 4\n9 9", raw=True, expected="19\n")
    suite.add("15_envelope", "leading_zeros_tabs_crlf", "0010\t0010\r\n04\r\n04 04\r\n04\t06\r\n06 04\r\n09 09", raw=True, expected="19\n")
    suite.add("15_envelope", "trailing_spaces_only", "9 9   \n3\t \n2 2  \n5 5\t\n8 8   \n", raw=True, expected="36\n")

    suite.skip("16_recursion", "Input has at most 10 umbrellas on a flat H by V grid with no tree, graph, or recursive structure.")
    suite.skip("17_memory", "Constraints H,V<=30000 and N<=10 need only tiny fixed arrays and no large dynamic table or matrix allocation.")
    suite.skip("18_precision", "All coordinates and Manhattan distances are exact integers with no floating-point arithmetic or rounding.")
    suite.skip("19_collision", "With N<=10 distinct umbrella coordinates, no hash container or string key lookup is required.")

    suite.add("20_heuristic_trap", "pairwise_bisector_shadow", fmt(20, 20, [(1, 1), (1, 19), (10, 10)]))
    suite.add("20_heuristic_trap", "square_plus_center_even", fmt(20, 20, [(5, 5), (5, 15), (15, 5), (15, 15), (10, 10)]))
    suite.add("20_heuristic_trap", "four_way_exact_tie_block", fmt(20, 20, [(4, 4), (4, 16), (16, 4), (16, 16)]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
