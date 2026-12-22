#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT
while REPO_ROOT != REPO_ROOT.parent and not (REPO_ROOT / "skills" / "spoj").is_dir():
    REPO_ROOT = REPO_ROOT.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_grid(text):
    tokens = [int(tok) for tok in text.split()]
    row_count = tokens[0]
    col_count = tokens[1]
    assert 0 < row_count <= 200 and 0 < col_count <= 200
    assert len(tokens) == 2 + row_count * col_count
    grid = []
    pos = 2
    for _ in range(row_count):
        row = tokens[pos:pos + col_count]
        for val in row:
            assert 0 <= val <= 200
        grid.append(row)
        pos += col_count
    return row_count, col_count, grid


def oracle_erode(text):
    row_count, col_count, grid = parse_grid(text)
    full_mask = (1 << col_count) - 1
    alive = [full_mask] * row_count
    level = 0
    while True:
        target = level + 1
        if target > (min(row_count, col_count) + 1) // 2:
            break
        if level == 0:
            next_alive = []
            has_any = False
            for r in range(row_count):
                mask = 0
                row = grid[r]
                for c in range(col_count):
                    if row[c] >= 1:
                        mask |= 1 << c
                next_alive.append(mask)
                if mask:
                    has_any = True
            if not has_any:
                break
            alive = next_alive
            level = 1
            continue
        horiz = [0] * row_count
        for r in range(row_count):
            row_mask = alive[r]
            horiz[r] = row_mask & (row_mask >> 1) & (row_mask << 1)
        next_alive = [0] * row_count
        has_any = False
        for r in range(1, row_count - 1):
            shrunk = horiz[r - 1] & horiz[r] & horiz[r + 1]
            if not shrunk:
                continue
            row = grid[r]
            kept = 0
            temp = shrunk
            while temp:
                lsb = temp & -temp
                col = lsb.bit_length() - 1
                if row[col] >= target:
                    kept |= lsb
                temp ^= lsb
            next_alive[r] = kept
            if kept:
                has_any = True
        if not has_any:
            break
        alive = next_alive
        level = target
    return f"{level}\n"


def brute_check(text):
    row_count, col_count, grid = parse_grid(text)
    best = 0
    for r in range(row_count):
        for c in range(col_count):
            limit = min(grid[r][c], r + 1, c + 1, row_count - r, col_count - c)
            for size in range(best + 1, limit + 1):
                ok = True
                radius = size - 1
                for dr in range(-radius, radius + 1):
                    row = grid[r + dr]
                    abs_dr = abs(dr)
                    for dc in range(-radius, radius + 1):
                        need = size - max(abs_dr, abs(dc))
                        if row[c + dc] < need:
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    best = size
                else:
                    break
    return f"{best}\n"


def format_grid(grid):
    row_count = len(grid)
    col_count = len(grid[0])
    lines = [f"{row_count} {col_count}"]
    for row in grid:
        lines.append(" ".join(str(val) for val in row))
    return "\n".join(lines) + "\n"


def make_cone(row_count, col_count, center_r, center_c, peak):
    grid = []
    for r in range(row_count):
        row = []
        for c in range(col_count):
            dist = max(abs(r - center_r), abs(c - center_c))
            row.append(max(0, peak - dist))
        grid.append(row)
    return grid


def make_const(row_count, col_count, value):
    return [[value] * col_count for _ in range(row_count)]


def run_self_checks():
    sample_text = (
        "5 6\n"
        "0 0 0 0 0 0\n"
        "0 1 0 0 0 0\n"
        "0 0 1 1 1 1\n"
        "0 0 1 1 2 1\n"
        "0 0 1 1 1 1\n"
    )
    assert oracle_erode(sample_text) == "2\n"
    assert brute_check(sample_text) == "2\n"
    empty_text = format_grid(make_const(4, 5, 0))
    assert oracle_erode(empty_text) == "0\n"
    assert brute_check(empty_text) == "0\n"
    cone_text = format_grid(make_cone(7, 7, 3, 3, 4))
    assert oracle_erode(cone_text) == "4\n"
    assert brute_check(cone_text) == "4\n"
    trap_grid = make_const(6, 7, 10)
    trap_grid[4][1] = 0
    trap_text = format_grid(trap_grid)
    assert oracle_erode(trap_text) == brute_check(trap_text)


def main():
    run_self_checks()
    max_input_bytes = len("200 200\n") + 200 * (200 * 3 + 199 + 1)
    suite = Suite(
        "EMILABC",
        oracle_erode,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=4,
    )

    suite.sample(
        "5 6\n"
        "0 0 0 0 0 0\n"
        "0 1 0 0 0 0\n"
        "0 0 1 1 1 1\n"
        "0 0 1 1 2 1\n"
        "0 0 1 1 1 1\n"
    )

    suite.add("02_tiny", "one_zero", "1 1\n0\n")
    suite.add("02_tiny", "one_one", "1 1\n1\n")
    suite.add("02_tiny", "one_max", "1 1\n200\n")
    suite.add("02_tiny", "row_1x2", "1 2\n0 200\n")
    suite.add("02_tiny", "col_2x1", "2 1\n200\n0\n")
    suite.add("02_tiny", "square_2x2", format_grid(make_const(2, 2, 200)))
    suite.add("02_tiny", "square_3x3_flat1", format_grid(make_const(3, 3, 1)))
    suite.add("02_tiny", "square_4x4_peak2", format_grid([[1, 1, 1, 0], [1, 2, 1, 0], [1, 1, 1, 0], [0, 0, 0, 0]]))

    suite.add("03_boundary", "strip_1x200", format_grid(make_const(1, 200, 200)))
    suite.add("03_boundary", "strip_200x1", format_grid(make_const(200, 1, 200)))
    suite.add("03_boundary", "grid_199x199_max", format_grid(make_const(199, 199, 200)))
    suite.add("03_boundary", "grid_199x199_99", format_grid(make_const(199, 199, 99)))
    suite.add("03_boundary", "grid_200x200_zero", format_grid(make_const(200, 200, 0)))
    suite.add("03_boundary", "grid_200x200_one", format_grid(make_const(200, 200, 1)))
    corner_zero_5 = make_cone(5, 5, 2, 2, 3)
    corner_zero_5[0][0] = 0
    suite.add("03_boundary", "corner_zero_5x5", format_grid(corner_zero_5))
    cone_100 = make_cone(199, 199, 99, 99, 100)
    suite.add("03_boundary", "exact_cone_100", format_grid(cone_100))
    cone_100_chipped = [row[:] for row in cone_100]
    cone_100_chipped[0][0] = 0
    suite.add("03_boundary", "cone_100_chipped_corner", format_grid(cone_100_chipped))
    cone_200_chipped = make_cone(200, 200, 99, 99, 100)
    cone_200_chipped[50][149] = 49
    suite.add("03_boundary", "cone_200_chipped_mid", format_grid(cone_200_chipped))

    suite.add("04_structured", "equal_50x50_20", format_grid(make_const(50, 50, 20)))
    checker = [[200 if (r + c) % 2 == 0 else 0 for c in range(40)] for r in range(40)]
    suite.add("04_structured", "checker_40x40", format_grid(checker))
    row_sorted = [[c for c in range(60)] for _ in range(60)]
    suite.add("04_structured", "row_sorted_60x60", format_grid(row_sorted))
    col_sorted = [[199 - r for _ in range(60)] for r in range(60)]
    suite.add("04_structured", "col_sorted_60x60", format_grid(col_sorted))
    stripes = [[(r + c) % 10 for c in range(50)] for r in range(50)]
    suite.add("04_structured", "diagonal_stripes", format_grid(stripes))
    bowl = [[min(100, max(abs(r - 25), abs(c - 25))) for c in range(51)] for r in range(51)]
    suite.add("04_structured", "inverted_bowl", format_grid(bowl))
    ridge = [[200 if c == 20 else 5 for c in range(41)] for _ in range(41)]
    suite.add("04_structured", "single_col_ridge", format_grid(ridge))
    exact_15 = make_cone(15, 15, 7, 7, 8)
    suite.add("04_structured", "exact_cone_8", format_grid(exact_15))

    two_pass_sw = make_const(10, 12, 50)
    two_pass_sw[7][2] = 0
    suite.add("05_adversarial", "two_pass_killer_sw", format_grid(two_pass_sw))
    two_pass_ne = make_const(10, 12, 50)
    two_pass_ne[2][9] = 0
    suite.add("05_adversarial", "two_pass_killer_ne", format_grid(two_pass_ne))
    two_pass_four = make_const(11, 13, 50)
    two_pass_four[8][2] = 0
    two_pass_four[2][10] = 0
    two_pass_four[8][10] = 0
    two_pass_four[2][2] = 0
    suite.add("05_adversarial", "four_cone_pinch", format_grid(two_pass_four))
    center_hole = make_const(200, 200, 200)
    center_hole[100][100] = 0
    suite.add("05_adversarial", "center_hole_200", format_grid(center_hole))
    swiss = make_const(200, 200, 200)
    for r in range(0, 200, 19):
        for c in range(0, 200, 23):
            swiss[r][c] = 0
    suite.add("05_adversarial", "swiss_cheese_200", format_grid(swiss))
    border_dent = make_cone(199, 199, 99, 99, 100)
    border_dent[99][0] = 0
    border_dent[99][198] = 0
    border_dent[0][99] = 0
    border_dent[198][99] = 0
    suite.add("05_adversarial", "four_edge_dents", format_grid(border_dent))

    def make_random_block(rng, per_seed):
        mode = rng.randrange(4)
        if mode == 0:
            rows = rng.randint(15, 60)
            cols = max(15, (per_seed + rows - 1) // rows)
            cols = min(200, max(cols, rng.randint(15, 60)))
            grid = [[rng.randint(0, 200) for _ in range(cols)] for _ in range(rows)]
        elif mode == 1:
            rows = rng.randint(20, 80)
            cols = rng.randint(20, 80)
            cap = rng.randint(1, 8)
            grid = [[rng.randint(0, cap) for _ in range(cols)] for _ in range(rows)]
        elif mode == 2:
            rows = rng.randint(40, 140)
            cols = rng.randint(40, 140)
            low = rng.randint(50, 120)
            grid = [[rng.randint(low, 200) for _ in range(cols)] for _ in range(rows)]
        else:
            rows = rng.randint(25, 100)
            cols = rng.randint(25, 100)
            peak = rng.randint(2, min(rows, cols, 60))
            cr = rng.randint(0, rows - 1)
            cc = rng.randint(0, cols - 1)
            grid = make_cone(rows, cols, cr, cc, peak)
            for r in range(rows):
                for c in range(cols):
                    grid[r][c] = min(200, grid[r][c] + rng.randint(0, 3))
            holes = rng.randint(0, max(1, (rows * cols) // 250))
            for _ in range(holes):
                grid[rng.randrange(rows)][rng.randrange(cols)] = rng.randint(0, 2)
        return format_grid(grid)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        for mask in range(256):
            grid = [[0, 0, 0], [0, 2, 0], [0, 0, 0]]
            bit = 0
            for r in range(3):
                for c in range(3):
                    if r == 1 and c == 1:
                        continue
                    grid[r][c] = 1 if (mask >> bit) & 1 else 0
                    bit += 1
            yield f"n8_m{mask:03d}", format_grid(grid)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_200_grid", format_grid(make_const(200, 200, 200)))
    band_grid = [[100 + ((r * 7 + c * 13) % 101) for c in range(200)] for r in range(200)]
    suite.add("08_max_input", "band_100_200", format_grid(band_grid))

    cone_200_exact = make_cone(200, 200, 99, 99, 100)
    suite.add("09_max_output", "cone_200_peak100", format_grid(cone_200_exact))

    fmt_spaces = (
        "  3   3  \n"
        "\n"
        "  1    1   1\n"
        "1   2   1  \n"
        "\n"
        "  1 1  1\n"
    )
    suite.add("10_format", "extra_spaces_blanks", fmt_spaces)
    fmt_crlf = "3 3\r\n1 1 1\r\n1 2 1\r\n1 1 1\r\n"
    suite.add("10_format", "crlf_lines", fmt_crlf, raw=True, expected="2\n")

    dual = make_const(15, 31, 0)
    small_cone = make_cone(7, 7, 3, 3, 4)
    big_cone = make_cone(11, 11, 5, 5, 6)
    for r in range(7):
        for c in range(7):
            dual[r + 4][c + 2] = small_cone[r][c]
    for r in range(11):
        for c in range(11):
            dual[r + 2][c + 18] = big_cone[r][c]
    suite.add("11_state", "dual_pyramids_lr", format_grid(dual))
    dual_rev = [row[::-1] for row in dual]
    suite.add("11_state", "dual_pyramids_rl", format_grid(dual_rev))

    edge_vals = [[0, 1, 99, 100, 101, 199, 200] for _ in range(7)]
    suite.add("12_numeric", "boundary_values", format_grid(edge_vals))
    suite.add("12_numeric", "grid_200x200_100", format_grid(make_const(200, 200, 100)))
    suite.add("12_numeric", "grid_200x200_99", format_grid(make_const(200, 200, 99)))

    alt_max = [[200 if (r + c) % 2 == 0 else 199 for c in range(200)] for r in range(200)]
    suite.add("13_long_run", "alternating_200_199", format_grid(alt_max))
    slope_max = [[max(0, 200 - abs(r - 100) - abs(c - 100) // 2) for c in range(200)] for r in range(200)]
    suite.add("13_long_run", "diamond_slope_200", format_grid(slope_max))

    extreme_grid = [[200 - (abs(r - 99) // 5 + abs(c - 99) // 5) for c in range(200)] for r in range(200)]
    extreme_grid[0][0] = 100
    extreme_grid[199][199] = 100
    extreme_grid[0][199] = 100
    extreme_grid[199][0] = 100
    suite.add("14_extreme", "combined_max_200", format_grid(extreme_grid))

    no_nl = "3 3\n1 1 1\n1 2 1\n1 1 1"
    suite.add("15_envelope", "no_trailing_newline", no_nl, raw=True, expected="2\n")
    leading_zeros = "003 003\n001 001 001\n001 002 001\n001 001 001\n"
    suite.add("15_envelope", "leading_zeros", leading_zeros, raw=True, expected="2\n")
    tabs_crlf = "  3\t3 \r\n\r\n\t1\t1\t1\r\n1\t 2\t1 \r\n1\t1\t1\t\r\n"
    suite.add("15_envelope", "tabs_crlf_blanks", tabs_crlf, raw=True, expected="2\n")

    suite.skip(
        "16_recursion",
        "The input is a flat 200x200 height grid with no trees, graphs, or recursive nesting.",
    )

    suite.add("17_memory", "full_grid_199", format_grid(make_const(200, 200, 199)))

    suite.skip(
        "18_precision",
        "Every grid height and pyramid level count is an exact integer in 0..200 with no floats.",
    )
    suite.skip(
        "19_collision",
        "The grid has fixed dimensions up to 200x200 indexed directly in a flat array without hashing.",
    )

    decoy = make_const(15, 25, 0)
    decoy[2][2] = 200
    for dr in range(-1, 2):
        for dc in range(-1, 2):
            if dr != 0 or dc != 0:
                decoy[2 + dr][2 + dc] = 1
    small_real = make_cone(9, 9, 4, 4, 5)
    for r in range(9):
        for c in range(9):
            decoy[4 + r][12 + c] = small_real[r][c]
    suite.add("20_heuristic_trap", "tall_spike_decoy", format_grid(decoy))
    wide_flat = make_const(12, 20, 1)
    real_4 = make_cone(7, 7, 3, 3, 4)
    for r in range(7):
        for c in range(7):
            wide_flat[2 + r][11 + c] = real_4[r][c]
    suite.add("20_heuristic_trap", "wide_flat_plateau", format_grid(wide_flat))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
