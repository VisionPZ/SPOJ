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

MAX_VALUE = 1000000000
MAX_INPUT_TARGET = 20000000
MAX_OUTPUT_TARGET = 49700


def is_arith_rect(grid, top, bot, left, right):
    if right - left >= 2:
        for row_idx in range(top, bot + 1):
            row = grid[row_idx]
            step = row[left + 1] - row[left]
            for col_idx in range(left + 2, right + 1):
                if row[col_idx] - row[col_idx - 1] != step:
                    return False
    if bot - top >= 2:
        for col_idx in range(left, right + 1):
            step = grid[top + 1][col_idx] - grid[top][col_idx]
            for row_idx in range(top + 2, bot + 1):
                if grid[row_idx][col_idx] - grid[row_idx - 1][col_idx] != step:
                    return False
    return True


def brute_max_area(grid):
    row_count = len(grid)
    col_count = len(grid[0])
    best = min(row_count, 2) * min(col_count, 2)
    for top in range(row_count):
        for bot in range(top, row_count):
            height = bot - top + 1
            if height * col_count <= best:
                continue
            for left in range(col_count):
                for right in range(left, col_count):
                    area = height * (right - left + 1)
                    if area <= best:
                        continue
                    if is_arith_rect(grid, top, bot, left, right):
                        best = area
    return best


def oracle_text(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(case_count):
        row_count = int(tokens[pos])
        col_count = int(tokens[pos + 1])
        pos += 2
        grid = []
        for _ in range(row_count):
            row = [int(tokens[pos + col_idx]) for col_idx in range(col_count)]
            pos += col_count
            grid.append(row)
        answers.append(str(brute_max_area(grid)))
    return "\n".join(answers) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for grid in cases:
        lines.append(f"{len(grid)} {len(grid[0])}")
        for row in grid:
            lines.append(" ".join(str(val) for val in row))
    return "\n".join(lines) + "\n"


def make_bilinear_grid(rows, cols, base, row_step, col_step, cross_step):
    return [
        [base + row_step * r + col_step * c + cross_step * r * c for c in range(cols)]
        for r in range(rows)
    ]


def check_oracle_asserts():
    sample_grid = [
        [5, 3, 5, 7],
        [2, 4, 4, 4],
        [3, 5, 3, 1],
        [6, 3, 2, 4],
    ]
    assert brute_max_area(sample_grid) == 9
    assert brute_max_area([[0, 1, 2], [1, 2, 3]]) == 6
    assert brute_max_area([[10, 2], [99, 0]]) == 4
    trap_grid = [
        [0, 1, 2, 3, 9],
        [0, 1, 2, 3, 4],
        [0, 1, 2, 3, 4],
        [0, 1, 2, 3, 4],
        [9, 1, 2, 3, 4],
    ]
    assert brute_max_area(trap_grid) == 16


def build_max_input_text():
    row_line = " ".join("0" for _ in range(3000))
    lines = ["1", "3000 3000"]
    lines.extend(row_line for _ in range(3000))
    return "\n".join(lines) + "\n", "9000000\n"


def build_max_output_text():
    lines = ["10000"]
    answers = []
    block_row = " ".join("0" for _ in range(32))
    block_32 = "\n".join(["32 32"] + [block_row for _ in range(32)])
    lines.extend(block_32 for _ in range(9700))
    answers.extend(["1024"] * 9700)
    block_10_row = " ".join("0" for _ in range(10))
    block_10 = "\n".join(["10 10"] + [block_10_row for _ in range(10)])
    lines.extend(block_10 for _ in range(300))
    answers.extend(["100"] * 300)
    return "\n".join(lines) + "\n", "\n".join(answers) + "\n"


def build_long_run_text():
    row_count = 1500
    col_count = 2000
    lines = ["1", f"{row_count} {col_count}"]
    base_even = " ".join(str((c * 2) % 3) for c in range(col_count))
    base_odd = " ".join(str((c * 2 + 1) % 3) for c in range(col_count))
    for r in range(row_count):
        lines.append(base_even if (r & 1) == 0 else base_odd)
    return "\n".join(lines) + "\n", "4\n"


def build_long_run_check():
    row_count = 12
    col_count = 12
    grid = [
        [((c * 2 + (r & 1)) % 3) for c in range(col_count)]
        for r in range(row_count)
    ]
    assert brute_max_area(grid) == 4


def build_extreme_text():
    row_count = 200
    col_count = 200
    grid_rows = []
    for r in range(row_count):
        row = []
        for c in range(col_count):
            if r == 0 or c == 0 or r == row_count - 1 or c == col_count - 1:
                row.append(str(MAX_VALUE if ((r + c) & 1) == 0 else 0))
            else:
                row.append(str(MAX_VALUE - (r + c)))
        grid_rows.append(" ".join(row))
    text = "1\n200 200\n" + "\n".join(grid_rows) + "\n"
    expected = str((row_count - 2) * (col_count - 2)) + "\n"
    return text, expected


def build_extreme_check():
    row_count = 8
    col_count = 8
    grid = []
    for r in range(row_count):
        row = []
        for c in range(col_count):
            if r == 0 or c == 0 or r == row_count - 1 or c == col_count - 1:
                row.append(MAX_VALUE if ((r + c) & 1) == 0 else 0)
            else:
                row.append(MAX_VALUE - (r + c))
        grid.append(row)
    assert brute_max_area(grid) == (row_count - 2) * (col_count - 2)


def build_random_case_block(rng, item_count):
    cases = []
    for idx in range(item_count):
        mode = idx % 5
        if mode == 0:
            rows = rng.randint(1, 7)
            cols = rng.randint(1, 7)
            top_val = rng.randint(1, 4)
            cases.append([[rng.randint(0, top_val) for _ in range(cols)] for _ in range(rows)])
        elif mode == 1:
            rows = rng.randint(3, 8)
            cols = rng.randint(3, 8)
            grid = [[rng.randint(0, 20) for _ in range(cols)] for _ in range(rows)]
            r0 = rng.randint(0, rows - 3)
            r1 = rng.randint(r0 + 2, rows - 1)
            c0 = rng.randint(0, cols - 3)
            c1 = rng.randint(c0 + 2, cols - 1)
            base = rng.randint(0, 100)
            dr = rng.randint(-3, 3)
            dc = rng.randint(-3, 3)
            dt = rng.randint(-1, 1)
            for r in range(r0, r1 + 1):
                for c in range(c0, c1 + 1):
                    rr = r - r0
                    cc = c - c0
                    val = base + dr * rr + dc * cc + dt * rr * cc
                    grid[r][c] = max(0, min(MAX_VALUE, val))
            cases.append(grid)
        elif mode == 2:
            rows = rng.randint(1, 3)
            cols = rng.randint(3, 12)
            cases.append([[rng.randint(0, 3) for _ in range(cols)] for _ in range(rows)])
        elif mode == 3:
            rows = rng.randint(3, 12)
            cols = rng.randint(1, 3)
            cases.append([[rng.randint(0, 3) for _ in range(cols)] for _ in range(rows)])
        else:
            rows = rng.randint(4, 9)
            cols = rng.randint(4, 9)
            grid = make_bilinear_grid(rows, cols, 1000, rng.randint(-2, 2), rng.randint(-2, 2), rng.randint(-1, 1))
            for _ in range(rng.randint(1, 5)):
                grid[rng.randint(0, rows - 1)][rng.randint(0, cols - 1)] = rng.randint(0, MAX_VALUE)
            cases.append(grid)
    return format_cases(cases)


def main():
    check_oracle_asserts()
    build_long_run_check()
    build_extreme_check()
    suite = Suite(
        "NPC2014H",
        oracle_text,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.skip(
        "16_recursion",
        "The solution is strictly iterative over matrix rows with a flat stack and makes zero recursive calls.",
    )
    suite.skip(
        "18_precision",
        "All matrix values, differences, heights, widths, and areas are exact integers with zero floating point.",
    )
    suite.skip(
        "19_collision",
        "The solution uses only fixed flat arrays and a monotonic stack with zero hash maps or hash sets.",
    )

    suite.sample(
        "2\n"
        "4 4\n"
        "5 3 5 7\n"
        "2 4 4 4\n"
        "3 5 3 1\n"
        "6 3 2 4\n"
        "2 3\n"
        "0 1 2\n"
        "1 2 3\n"
    )

    suite.add("02_tiny", "one_cell", format_cases([[[0]]]))
    suite.add("02_tiny", "one_by_two", format_cases([[[0, 1000000000]]]))
    suite.add("02_tiny", "two_by_one", format_cases([[[1000000000], [0]]]))
    suite.add("02_tiny", "two_by_two", format_cases([[[7, 99], [3, 5]]]))
    suite.add("02_tiny", "one_by_five_mixed", format_cases([[[1, 3, 5, 7, 10]]]))
    suite.add("02_tiny", "five_by_one_mixed", format_cases([[[1], [3], [5], [7], [10]]]))
    suite.add("02_tiny", "three_by_three_corners", format_cases([[[9, 1, 8], [1, 1, 1], [7, 1, 6]]]))

    suite.add("03_boundary", "max_val_uniform", format_cases([make_bilinear_grid(6, 6, MAX_VALUE, 0, 0, 0)]))
    suite.add("03_boundary", "zero_to_max_step", format_cases([[[0, 500000000, MAX_VALUE]]]))
    suite.add("03_boundary", "overflow_pair", format_cases([[[MAX_VALUE, MAX_VALUE - 1, MAX_VALUE - 2], [0, 500000000, MAX_VALUE], [MAX_VALUE, 0, MAX_VALUE]]]))
    suite.add("03_boundary", "two_by_twenty_edge", format_cases([[[i for i in range(20)], [MAX_VALUE - i for i in range(20)]]]))
    suite.add("03_boundary", "twenty_by_two_edge", format_cases([[[i, 20 - i] for i in range(20)]]))

    suite.add("04_structured", "all_equal_7x9", format_cases([[[4] * 9 for _ in range(7)]]))
    suite.add("04_structured", "increasing_rows_cols", format_cases([[[r * 3 + c * 5 for c in range(8)] for r in range(7)]]))
    suite.add("04_structured", "bilinear_cross", format_cases([make_bilinear_grid(7, 7, 50, 2, 3, 1)]))
    suite.add("04_structured", "alternating_bars", format_cases([[[(r + c) % 2 for c in range(10)] for r in range(10)]]))
    suite.add("04_structured", "reverse_decreasing", format_cases([[[200 - 4 * r - 7 * c for c in range(9)] for r in range(8)]]))
    suite.add("04_structured", "single_defect_center", format_cases([[[1 if (r == 3 and c == 3) else 0 for c in range(7)] for r in range(7)]]))

    suite.add(
        "05_adversarial",
        "equal_height_stack",
        format_cases([
            [
                [0 if (r == 0 and c == 2) else 5 for c in range(12)]
                for r in range(10)
            ]
        ]),
    )
    suite.add(
        "05_adversarial",
        "broken_outer_cols",
        format_cases([
            [
                [99 if (r == 1 and c in (0, 6)) else (r + c) for c in range(7)]
                for r in range(8)
            ]
        ]),
    )
    suite.add(
        "05_adversarial",
        "stepped_inner_heights",
        format_cases([
            [
                [
                    99 if (r < 2 and c in (0, 4)) or (r == 0 and c == 2) else 0
                    for c in range(5)
                ]
                for r in range(8)
            ]
        ]),
    )
    suite.add(
        "05_adversarial",
        "sawtooth_rows",
        format_cases([
            [[(c * 2 + r * 3) % 5 for c in range(14)] for r in range(12)]
        ]),
    )

    suite.random_cases(build_random_case_block, seeds=32, per_seed=200)

    exhaustive_grids = []
    for vals in itertools.product((0, 1, 2), repeat=9):
        if len(exhaustive_grids) >= 120:
            break
        grid = [list(vals[0:3]), list(vals[3:6]), list(vals[6:9])]
        exhaustive_grids.append(grid)
    suite.add("07_exhaustive", "three_by_three_sample_120", format_cases(exhaustive_grids))
    exhaustive_1x4 = [
        [list(vals)] for vals in itertools.product((0, 1, 2), repeat=4)
    ]
    suite.add("07_exhaustive", "all_one_by_four_ternary", format_cases(exhaustive_1x4))

    max_in_text, max_in_exp = build_max_input_text()
    suite.add("08_max_input", "grid_3000x3000_zeros", max_in_text, expected=max_in_exp)

    max_out_text, max_out_exp = build_max_output_text()
    suite.add("09_max_output", "ten_thousand_cases", max_out_text, expected=max_out_exp)

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  2  \n\n 3   3 \n\n 1  2  3 \n 2  4  6 \n 3  6  9 \n\n\n 2 4 \n   5 5 5 9 \n   1 2 3 4  \n\n",
    )
    suite.add(
        "10_format",
        "crlf_and_tabs",
        "2\r\n3\t3\r\n0\t1\t2\r\n1\t2\t3\r\n2\t3\t4\r\n1\t4\r\n9\t7\t5\t3\r\n",
        raw=True,
        expected="9\n4\n",
    )

    suite.add(
        "11_state",
        "mixed_sizes_repeat",
        format_cases([
            [[1, 2, 3], [2, 4, 6], [3, 6, 9]],
            [[0]],
            [[5, 5, 5, 5, 5]],
            [[9], [7], [5], [3], [1]],
            [[1, 2], [3, 4]],
            [[0, 1, 2], [1, 2, 3], [2, 3, 4]],
            [[10, 20, 30, 41], [10, 20, 30, 40], [10, 20, 30, 40]],
            [[1, 2, 3], [2, 4, 6], [3, 6, 9]],
        ]),
    )

    suite.add(
        "12_numeric",
        "int32_sum_edges",
        format_cases([
            [
                [0, 500000000, 1000000000],
                [1000000000, 500000000, 0],
                [500000000, 500000000, 500000000],
            ],
            [
                [1000000000, 1000000000, 999999999],
                [1000000000, 999999999, 999999998],
                [1000000000, 999999998, 999999996],
            ],
            [
                [0, 0, 1],
                [0, 1, 2],
                [0, 2, 4],
            ],
        ]),
    )

    long_text, long_exp = build_long_run_text()
    suite.add("13_long_run", "alternating_1500x2000", long_text, expected=long_exp)

    ext_text, ext_exp = build_extreme_text()
    suite.add("14_extreme", "max_val_border_200x200", ext_text, expected=ext_exp)

    suite.add(
        "15_envelope",
        "no_trailing_newline_leading_zeros",
        "2\n003 003\n000 001 002\n001 002 003\n002 003 004\n01 04\n0000000009\t0000000006\t0000000003\t0000000000",
        raw=True,
        expected="9\n4\n",
    )
    suite.add(
        "15_envelope",
        "trailing_spaces_tabs_crlf",
        "1 \t\r\n 4  4 \r\n0005\t0003\t0005\t0007  \r\n2 4 4 4\r\n3 5 3 1\r\n6 3 2 4",
        raw=True,
        expected="9\n",
    )

    suite.add(
        "17_memory",
        "wide_3000_and_tall_3000",
        "2\n"
        + "3 3000\n"
        + "\n".join(" ".join("0" for _ in range(3000)) for _ in range(3))
        + "\n3000 3\n"
        + "\n".join("0 0 0" for _ in range(3000))
        + "\n",
        expected="9000\n9000\n",
    )

    suite.add(
        "20_heuristic_trap",
        "equal_lowered_outer_cols",
        format_cases([
            [[2, 1, 0]] + [[1, 1, 1] for _ in range(9)],
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "lower_height_beats_inner",
        format_cases([
            [
                [9, 0, 0, 0, 9],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
            ]
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "two_row_beats_tall_narrow",
        format_cases([
            [
                [9, 9, 9, 9, 9, 9, 9, 9, 9],
                [0, 1, 2, 3, 4, 5, 6, 7, 8],
                [0, 9, 9, 9, 9, 9, 9, 9, 0],
                [0, 9, 9, 9, 9, 9, 9, 9, 0],
                [0, 9, 9, 9, 9, 9, 9, 9, 0],
            ]
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "single_row_beats_square",
        format_cases([
            [
                [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
                [5, 0, 7, 1, 8, 2, 9, 3, 1, 4],
                [9, 2, 0, 8, 3, 6, 1, 5, 4, 7],
            ]
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "outer_col_breaks_interior",
        format_cases([
            [
                [9, 1, 2, 3, 9],
                [0, 1, 2, 3, 4],
                [0, 1, 2, 3, 4],
                [0, 1, 2, 3, 4],
                [9, 1, 2, 3, 4],
            ]
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "one_side_extension_beats_both",
        format_cases([
            [
                [9, 0, 0, 0, 0],
                [9, 0, 0, 0, 0],
                [9, 0, 0, 0, 0],
                [9, 0, 0, 0, 0],
                [9, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0],
            ]
        ]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
