#!/usr/bin/env python3
import bisect
import itertools
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 1250016
MAX_OUTPUT_BYTES = 11

SAMPLE_TEXT = """5 4 4 2
1 2 2 1
3 1 1 1
2 0 1 3
1 1 1 1
1 1 1 1
"""


def parse_case(text):
    tokens = [int(tok) for tok in text.split()]
    row_count, col_count, need_strips, need_pieces = tokens[:4]
    values = tokens[4:]
    assert len(values) == row_count * col_count
    grid = [values[r * col_count:(r + 1) * col_count] for r in range(row_count)]
    return row_count, col_count, need_strips, need_pieces, grid


def format_case(need_strips, need_pieces, grid):
    row_count = len(grid)
    col_count = len(grid[0])
    lines = [f"{row_count} {col_count} {need_strips} {need_pieces}"]
    for row in grid:
        lines.append(" ".join(str(val) for val in row))
    return "\n".join(lines) + "\n"


def best_strip_dp(col_sums, need_pieces):
    col_count = len(col_sums)
    pref = [0]
    running = 0
    for val in col_sums:
        running += val
        pref.append(running)
    if need_pieces == 1:
        return pref[col_count]
    dp = [0] * (col_count + 1)
    for col_end in range(1, col_count + 1):
        dp[col_end] = pref[col_end]
    for pieces in range(2, need_pieces + 1):
        next_dp = [0] * (col_count + 1)
        for col_end in range(pieces, col_count + 1):
            best = 0
            for split in range(pieces - 1, col_end):
                cand = dp[split]
                right = pref[col_end] - pref[split]
                if right < cand:
                    cand = right
                if cand > best:
                    best = cand
            next_dp[col_end] = best
        dp = next_dp
    return dp[col_count]


def oracle_dp(row_count, col_count, need_strips, need_pieces, grid):
    col_pref = [[0] * col_count]
    for row in grid:
        prev = col_pref[-1]
        col_pref.append([prev[c] + row[c] for c in range(col_count)])
    strip_best = [[0] * (row_count + 1) for _ in range(row_count)]
    for top in range(row_count):
        base = col_pref[top]
        for bottom in range(top + 1, row_count + 1):
            curr = col_pref[bottom]
            col_sums = [curr[c] - base[c] for c in range(col_count)]
            strip_best[top][bottom] = best_strip_dp(col_sums, need_pieces)
    if need_strips == 1:
        return strip_best[0][row_count]
    dp = [0] * (row_count + 1)
    for row_end in range(1, row_count + 1):
        dp[row_end] = strip_best[0][row_end]
    for strips in range(2, need_strips + 1):
        next_dp = [0] * (row_count + 1)
        for row_end in range(strips, row_count + 1):
            best = 0
            for split in range(strips - 1, row_end):
                cand = dp[split]
                last_strip = strip_best[split][row_end]
                if last_strip < cand:
                    cand = last_strip
                if cand > best:
                    best = cand
            next_dp[row_end] = best
        dp = next_dp
    return dp[row_count]


def can_cut_bisect(col_pref, row_count, col_count, need_strips, need_pieces, target):
    if target <= 0:
        return True
    strips = 0
    top = 0
    base = col_pref[0]
    for bottom in range(1, row_count + 1):
        curr = col_pref[bottom]
        strip_pref = list(itertools.accumulate(curr[c] - base[c] for c in range(col_count)))
        if strip_pref[-1] < target * need_pieces:
            continue
        pos = 0
        need_val = target
        pieces = 0
        while pieces < need_pieces:
            idx = bisect.bisect_left(strip_pref, need_val, pos, col_count)
            if idx == col_count:
                break
            pieces += 1
            pos = idx + 1
            need_val = strip_pref[idx] + target
        if pieces == need_pieces:
            strips += 1
            if strips == need_strips:
                return True
            top = bottom
            base = curr
    return False


def oracle_bisect(row_count, col_count, need_strips, need_pieces, grid):
    col_pref = [[0] * col_count]
    for row in grid:
        prev = col_pref[-1]
        col_pref.append([prev[c] + row[c] for c in range(col_count)])
    total = sum(col_pref[row_count])
    if need_strips == 1 and need_pieces == 1:
        return total
    if need_strips == row_count and need_pieces == col_count:
        return min(min(row) for row in grid)
    if need_strips == 1:
        return best_linear_bisect(col_pref[row_count], need_pieces)
    if need_pieces == 1:
        row_sums = [sum(row) for row in grid]
        return best_linear_bisect(row_sums, need_strips)
    low = 0
    high = total // (need_strips * need_pieces)
    while low < high:
        mid = (low + high + 1) // 2
        if can_cut_bisect(col_pref, row_count, col_count, need_strips, need_pieces, mid):
            low = mid
        else:
            high = mid - 1
    return low


def best_linear_bisect(values, need_parts):
    pref = list(itertools.accumulate(values))
    total = pref[-1]
    low = 0
    high = total // need_parts
    length = len(values)
    while low < high:
        mid = (low + high + 1) // 2
        pos = 0
        need_val = mid
        parts = 0
        while parts < need_parts:
            idx = bisect.bisect_left(pref, need_val, pos, length)
            if idx == length:
                break
            parts += 1
            pos = idx + 1
            need_val = pref[idx] + mid
        if parts == need_parts:
            low = mid
        else:
            high = mid - 1
    return low


def oracle(text):
    row_count, col_count, need_strips, need_pieces, grid = parse_case(text)
    if row_count <= 9 and col_count <= 9:
        answer = oracle_dp(row_count, col_count, need_strips, need_pieces, grid)
    else:
        answer = oracle_bisect(row_count, col_count, need_strips, need_pieces, grid)
    return f"{answer}\n"


def self_check():
    assert oracle(SAMPLE_TEXT) == "3\n"
    rc, cc, ns, np, gr = parse_case(SAMPLE_TEXT)
    assert oracle_dp(rc, cc, ns, np, gr) == oracle_bisect(rc, cc, ns, np, gr)
    assert oracle(format_case(1, 1, [[4000]])) == "4000\n"
    assert oracle(format_case(2, 2, [[5, 3], [2, 9]])) == "2\n"
    rng = random.Random(123456)
    for _ in range(40):
        r = rng.randint(1, 7)
        c = rng.randint(1, 7)
        a = rng.randint(1, r)
        b = rng.randint(1, c)
        g = [[rng.randint(0, 12) for _ in range(c)] for _ in range(r)]
        assert oracle_dp(r, c, a, b, g) == oracle_bisect(r, c, a, b, g)


def make_global_cut_trap():
    grid = [
        [1, 2, 2, 1],
        [3, 1, 1, 1],
        [2, 0, 1, 3],
        [1, 1, 1, 1],
    ]
    return format_case(3, 2, grid)


def make_unequal_strip_trap():
    grid = [
        [10, 0, 10, 0],
        [0, 1, 0, 1],
        [0, 1, 0, 1],
        [0, 1, 0, 1],
        [0, 4, 0, 4],
        [10, 0, 10, 0],
    ]
    return format_case(2, 2, grid)


def make_earliest_cut_trap():
    grid = [
        [2, 2, 2, 2],
        [1, 1, 1, 1],
        [4, 0, 0, 4],
        [0, 4, 4, 0],
        [3, 1, 1, 3],
    ]
    return format_case(3, 2, grid)


def make_column_min_trap():
    grid = [
        [5, 0, 5],
        [0, 5, 0],
        [5, 0, 5],
    ]
    return format_case(2, 2, grid)


def global_vertical_best(grid, need_strips, need_pieces):
    row_count = len(grid)
    col_count = len(grid[0])
    if need_strips != 3 or need_pieces != 2:
        return -1
    best = 0
    for r1 in range(1, row_count - 1):
        for r2 in range(r1 + 1, row_count):
            for c1 in range(1, col_count):
                slices = [
                    sum(grid[r][c] for r in range(0, r1) for c in range(0, c1)),
                    sum(grid[r][c] for r in range(0, r1) for c in range(c1, col_count)),
                    sum(grid[r][c] for r in range(r1, r2) for c in range(0, c1)),
                    sum(grid[r][c] for r in range(r1, r2) for c in range(c1, col_count)),
                    sum(grid[r][c] for r in range(r2, row_count) for c in range(0, c1)),
                    sum(grid[r][c] for r in range(r2, row_count) for c in range(c1, col_count)),
                ]
                cand = min(slices)
                if cand > best:
                    best = cand
    return best


def make_random_grid(rng, per_seed):
    mode = rng.randrange(4)
    if mode == 0:
        r = rng.randint(1, 8)
        c = rng.randint(1, 8)
        hi = 4000
    elif mode == 1:
        r = rng.randint(1, 8)
        c = rng.randint(1, 8)
        hi = 15
    elif mode == 2:
        r = rng.randint(9, 16)
        c = rng.randint(9, 16)
        hi = 4000
    else:
        r = rng.randint(10, 20)
        c = rng.randint(10, 20)
        hi = 25
    a = rng.randint(1, r)
    b = rng.randint(1, c)
    budget = max(per_seed, r * c)
    values = [rng.randint(0, hi) for _ in range(budget)]
    grid = [values[row_idx * c:(row_idx + 1) * c] for row_idx in range(r)]
    return format_case(a, b, grid)


def exhaustive_cases():
    items = []
    for v0 in range(3):
        for v1 in range(3):
            for v2 in range(3):
                label = f"g{v0}{v1}{v2}"
                items.append((label, format_case(1, 2, [[v0, v1, v2]])))
    return items


def build_suite():
    self_check()
    suite = Suite(
        "XIXO",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_TEXT)

    suite.add("02_tiny", "1x1_zero", format_case(1, 1, [[0]]))
    suite.add("02_tiny", "1x1_one", format_case(1, 1, [[1]]))
    suite.add("02_tiny", "1x1_max", format_case(1, 1, [[4000]]))
    suite.add("02_tiny", "1x2_whole", format_case(1, 1, [[3, 5]]))
    suite.add("02_tiny", "1x2_split", format_case(1, 2, [[3, 5]]))
    suite.add("02_tiny", "2x1_whole", format_case(1, 1, [[4], [7]]))
    suite.add("02_tiny", "2x1_split", format_case(2, 1, [[4], [7]]))
    suite.add("02_tiny", "2x2_zeros", format_case(2, 2, [[0, 0], [0, 0]]))
    suite.add("02_tiny", "2x2_mixed", format_case(2, 2, [[0, 1], [2, 3]]))

    suite.add("03_boundary", "1x500_all_cols", format_case(1, 500, [[(i * 17) % 4001 for i in range(500)]]))
    suite.add("03_boundary", "500x1_all_rows", format_case(500, 1, [[(i * 19) % 4001] for i in range(500)]))
    suite.add("03_boundary", "1x500_whole", format_case(1, 1, [[4000] * 500]))
    suite.add("03_boundary", "500x1_whole", format_case(1, 1, [[4000] for _ in range(500)]))
    corner_zero = [[4000] * 500 for _ in range(500)]
    corner_zero[499][499] = 0
    suite.add("03_boundary", "500x500_all_cells_corner0", format_case(500, 500, corner_zero), expected="0\n")
    full_row_4000 = " ".join(["4000"] * 500)
    suite.add("03_boundary", "500x500_all_cells_4000", "500 500 500 500\n" + (full_row_4000 + "\n") * 500, expected="4000\n")
    suite.add("03_boundary", "500x500_one_strip", format_case(1, 500, [[(r + c) % 4001 for c in range(500)] for r in range(500)]))
    suite.add("03_boundary", "500x500_one_piece_per_row", format_case(500, 1, [[(r * 3 + c * 5) % 4001 for c in range(500)] for r in range(500)]))

    suite.add("04_structured", "sorted_asc", format_case(3, 3, [[r * 6 + c for c in range(6)] for r in range(6)]))
    suite.add("04_structured", "sorted_desc", format_case(3, 3, [[35 - (r * 6 + c) for c in range(6)] for r in range(6)]))
    suite.add("04_structured", "all_equal_7", format_case(2, 3, [[7] * 6 for _ in range(5)]))
    suite.add("04_structured", "all_zeros_5x6", format_case(3, 2, [[0] * 6 for _ in range(5)]))
    suite.add("04_structured", "checkerboard", format_case(3, 3, [[4000 if (r + c) % 2 == 0 else 0 for c in range(6)] for r in range(6)]))
    single_tl = [[0] * 6 for _ in range(6)]
    single_tl[0][0] = 4000
    suite.add("04_structured", "single_top_left", format_case(2, 2, single_tl))
    single_br = [[0] * 6 for _ in range(6)]
    single_br[5][5] = 4000
    suite.add("04_structured", "single_bottom_right", format_case(2, 2, single_br))
    suite.add("04_structured", "alt_rows", format_case(4, 2, [[10 if r % 2 == 0 else 0 for _ in range(5)] for r in range(8)]))
    suite.add("04_structured", "alt_cols", format_case(2, 4, [[0 if c % 2 == 0 else 10 for c in range(8)] for _ in range(5)]))

    sparse_grid = [[0] * 40 for _ in range(40)]
    for i in range(40):
        sparse_grid[i][i] = 4000
        sparse_grid[i][39 - i] = 3500
    suite.add("05_adversarial", "sparse_diagonals", format_case(8, 2, sparse_grid))
    exact_edge = [[100] * 6 for _ in range(6)]
    exact_edge[5][5] = 99
    suite.add("05_adversarial", "one_short_of_even", format_case(3, 3, exact_edge))
    left_heavy = [[4000 if c == 0 else 1 for c in range(8)] for _ in range(8)]
    suite.add("05_adversarial", "left_heavy_cols", format_case(4, 2, left_heavy))
    wide_gap = [[0 if 100 <= c < 400 else 4000 for c in range(500)] for _ in range(40)]
    suite.add("05_adversarial", "wide_zero_gap", format_case(4, 10, wide_gap))
    tall_gap = [[0 if 100 <= r < 400 else 4000 for _ in range(40)] for r in range(500)]
    suite.add("05_adversarial", "tall_zero_gap", format_case(10, 4, tall_gap))
    almost_equal_row = [4000 if c % 2 == 0 else 3999 for c in range(500)]
    suite.add("05_adversarial", "500x500_near_equal_250x250", format_case(250, 250, [almost_equal_row for _ in range(500)]))

    suite.random_cases(make_random_grid, seeds=32, per_seed=200)
    suite.exhaustive_cases(exhaustive_cases)

    rng_max = random.Random(20260808)
    max_input_lines = ["500 500 200 200"]
    for _ in range(500):
        max_input_lines.append(" ".join(str(rng_max.randint(1000, 4000)) for _ in range(500)))
    max_input_text = "\n".join(max_input_lines) + "\n"
    suite.add("08_max_input", "full_500x500_4digit", max_input_text)

    max_output_text = "500 500 1 1\n" + (full_row_4000 + "\n") * 500
    suite.add("09_max_output", "max_1e9", max_output_text, expected="1000000000\n")

    suite.add("10_format", "blank_lines_between_rows", SAMPLE_TEXT.replace("\n", "\n\n"), expected="3\n", raw=True)
    suite.add("10_format", "extra_spaces", "\n".join("   " + line.replace(" ", "   ") + "   " for line in SAMPLE_TEXT.strip().splitlines()) + "\n", expected="3\n", raw=True)
    suite.add("10_format", "crlf_lines", SAMPLE_TEXT.replace("\n", "\r\n"), expected="3\n", raw=True)
    suite.add("10_format", "leading_trailing_blank", "\n\n" + SAMPLE_TEXT + "\n\n", expected="3\n", raw=True)

    suite.add("11_state", "all_ones_8x8", format_case(4, 4, [[1] * 8 for _ in range(8)]))
    suite.add("11_state", "zero_border_8x8", format_case(3, 3, [[0 if r in (0, 7) or c in (0, 7) else 9 for c in range(8)] for r in range(8)]))

    suite.add("12_numeric", "500x500_2x2_max", "500 500 2 2\n" + (full_row_4000 + "\n") * 500, expected="250000000\n")
    suite.add("12_numeric", "500x500_1x2_max", "500 500 1 2\n" + (full_row_4000 + "\n") * 500, expected="500000000\n")
    row_3999 = " ".join(["3999"] * 500) + "\n"
    suite.add("12_numeric", "500x500_1x1_3999", "500 500 1 1\n" + row_3999 * 500, expected="999750000\n")
    suite.add("12_numeric", "500x500_250x1_alt", "500 500 250 1\n" + ((" ".join(["4000"] * 500) + "\n") + (" ".join(["0"] * 500) + "\n")) * 250, expected="2000000\n")

    rng_long1 = random.Random(20261301)
    long1 = [[rng_long1.randint(0, 4000) for _ in range(500)] for _ in range(500)]
    suite.add("13_long_run", "500x500_20x20_rand", format_case(20, 20, long1))
    rng_long2 = random.Random(20261302)
    long2 = [[rng_long2.randint(0, 4000) for _ in range(500)] for _ in range(500)]
    suite.add("13_long_run", "500x500_5x5_rand", format_case(5, 5, long2))

    extreme_row_last = " ".join(["4000"] * 499 + ["3999"]) + "\n"
    extreme_text = "500 500 1 1\n" + (full_row_4000 + "\n") * 499 + extreme_row_last
    suite.add("14_extreme", "500x500_999999999", extreme_text, expected="999999999\n")

    suite.add("15_envelope", "no_trailing_newline", SAMPLE_TEXT.rstrip("\n"), expected="3\n", raw=True)
    leading_zeros = "\n".join(
        " ".join(f"{int(tok):04d}" for tok in line.split())
        for line in SAMPLE_TEXT.strip().splitlines()
    ) + "\n"
    suite.add("15_envelope", "leading_zeros", leading_zeros, expected="3\n", raw=True)
    suite.add("15_envelope", "tab_separated", SAMPLE_TEXT.replace(" ", "\t"), expected="3\n", raw=True)
    suite.add("15_envelope", "mixed_crlf_tabs_noeof", SAMPLE_TEXT.replace(" ", "\t ").replace("\n", " \r\n\r\n").rstrip("\r\n "), expected="3\n", raw=True)
    suite.add("15_envelope", "single_line_stream", " ".join(SAMPLE_TEXT.split()), expected="3\n", raw=True)

    suite.skip(
        "16_recursion",
        "Statement defines a fixed 500x500 grid partitioning with no graph, tree, or recursive structure; iterative binary search and linear scans solve it without recursion.",
    )

    mem_row_even = " ".join(["4000" if c % 2 == 0 else "1000" for c in range(500)]) + "\n"
    mem_row_odd = " ".join(["1000" if c % 2 == 0 else "4000" for c in range(500)]) + "\n"
    suite.add("17_memory", "500x500_full_prefix_table", "500 500 125 125\n" + (mem_row_even + mem_row_odd) * 250)

    suite.skip(
        "18_precision",
        "All brownie chip counts and partition sums are exact non-negative integers up to 10^9; the statement has no floating point, division, or rounding.",
    )
    suite.skip(
        "19_collision",
        "The grid has fixed integer coordinates 0..499 and requires no hash table, dictionary, or deduplication container.",
    )

    global_trap = make_global_cut_trap()
    rc, cc, ns, np, gr = parse_case(global_trap)
    assert oracle_dp(rc, cc, ns, np, gr) > global_vertical_best(gr, ns, np)
    suite.add("20_heuristic_trap", "global_vertical_cuts_fail", global_trap)
    suite.add("20_heuristic_trap", "unequal_strips_beat_equal", make_unequal_strip_trap())
    suite.add("20_heuristic_trap", "earliest_cut_vs_greedy_max", make_earliest_cut_trap())
    suite.add("20_heuristic_trap", "column_min_trap", make_column_min_trap())

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
