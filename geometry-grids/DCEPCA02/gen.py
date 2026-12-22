#!/usr/bin/env python3
from collections import deque
from itertools import permutations
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOVE = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}
ALL_PERMS = ["".join(item) for item in permutations("LRUD")]


def bfs_simulation(row_count, col_count, start_pos, end_pos, directions):
    start_row, start_col = start_pos
    end_row, end_col = end_pos
    queue = deque()
    seen = set()
    best_time = [None, None]
    for ant_type in (0, 1):
        state = (start_row, start_col, ant_type)
        seen.add(state)
        queue.append((start_row, start_col, ant_type, 0))
    while queue:
        row, col, ant_type, elapsed = queue.popleft()
        if (row, col) == (end_row, end_col) and best_time[ant_type] is None:
            best_time[ant_type] = elapsed
            if best_time[0] is not None and best_time[1] is not None:
                break
        for child_type in (0, 1):
            child_dirs = directions[0:2] if child_type == 0 else directions[2:4]
            for direction in child_dirs:
                delta_row, delta_col = MOVE[direction]
                next_row = row + delta_row
                next_col = col + delta_col
                if 0 <= next_row < row_count and 0 <= next_col < col_count:
                    next_state = (next_row, next_col, child_type)
                    if next_state not in seen:
                        seen.add(next_state)
                        queue.append((next_row, next_col, child_type, elapsed + 1))
    if best_time[0] is None or best_time[1] is None:
        return -1
    return best_time[0] + best_time[1]


def reachable_within(start_row, start_col, target_row, target_col, steps):
    return abs(target_row - start_row) + abs(target_col - start_col) <= steps


def earliest_type_arrival(row_count, col_count, start_pos, end_pos, type_dirs):
    start_row, start_col = start_pos
    end_row, end_col = end_pos
    best = None
    for direction in type_dirs:
        delta_row, delta_col = MOVE[direction]
        prev_row = end_row - delta_row
        prev_col = end_col - delta_col
        if not (0 <= prev_row < row_count and 0 <= prev_col < col_count):
            continue
        low = 0
        high = row_count + col_count
        while low < high:
            middle = (low + high) // 2
            if reachable_within(start_row, start_col, prev_row, prev_col, middle):
                high = middle
            else:
                low = middle + 1
        arrival = low + 1
        if best is None or arrival < best:
            best = arrival
    return best


def oracle(text):
    tokens = text.split()
    scan = 0
    test_count = int(tokens[scan])
    scan += 1
    output_lines = []
    for _ in range(test_count):
        row_count = int(tokens[scan])
        col_count = int(tokens[scan + 1])
        start_row = int(tokens[scan + 2])
        start_col = int(tokens[scan + 3])
        end_row = int(tokens[scan + 4])
        end_col = int(tokens[scan + 5])
        directions = tokens[scan + 6]
        scan += 7
        if (start_row, start_col) == (end_row, end_col):
            output_lines.append("0")
            continue
        first_time = earliest_type_arrival(
            row_count, col_count, (start_row, start_col), (end_row, end_col), directions[0:2]
        )
        second_time = earliest_type_arrival(
            row_count, col_count, (start_row, start_col), (end_row, end_col), directions[2:4]
        )
        if first_time is None or second_time is None:
            output_lines.append("-1")
        else:
            output_lines.append(str(first_time + second_time))
    return "\n".join(output_lines) + "\n"


def format_block(cases):
    lines = [str(len(cases))]
    for row_count, col_count, start_pos, end_pos, directions in cases:
        lines.append(f"{row_count} {col_count}")
        lines.append(f"{start_pos[0]} {start_pos[1]}")
        lines.append(f"{end_pos[0]} {end_pos[1]}")
        lines.append(directions)
    return "\n".join(lines) + "\n"


SAMPLE = """3
5 5
1 1
3 4
LRUD
2 4
0 2
0 3
RULD
2 4
0 2
1 1
URDL
"""
SAMPLE_OUT = "10\n-1\n6\n"

assert oracle(SAMPLE) == SAMPLE_OUT
assert bfs_simulation(5, 5, (1, 1), (3, 4), "LRUD") == 10
assert bfs_simulation(2, 4, (0, 2), (0, 3), "RULD") == -1
assert bfs_simulation(2, 4, (0, 2), (1, 1), "URDL") == 6
assert oracle(format_block([(1, 1, (0, 0), (0, 0), "LRUD")])) == "0\n"
assert oracle(format_block([(5, 5, (0, 0), (4, 4), "LRUD")])) == "16\n"
assert oracle(format_block([(5, 5, (0, 0), (4, 4), "ULDR")])) == "-1\n"
assert oracle(format_block([(5, 5, (0, 0), (4, 4), "URDL")])) == "16\n"
assert oracle(format_block([(1, 5, (0, 0), (0, 4), "LRUD")])) == "-1\n"
assert oracle(format_block([(500, 500, (0, 0), (499, 498), "ULDR")])) == "1996\n"

cross_rng = random.Random(20261222)
for directions in ALL_PERMS:
    assert bfs_simulation(3, 4, (0, 1), (2, 2), directions) == int(
        oracle(format_block([(3, 4, (0, 1), (2, 2), directions)])).strip()
    )
for _ in range(120):
    rows = cross_rng.randint(1, 8)
    cols = cross_rng.randint(1, 8)
    start_pos = (cross_rng.randrange(rows), cross_rng.randrange(cols))
    end_pos = (cross_rng.randrange(rows), cross_rng.randrange(cols))
    directions = cross_rng.choice(ALL_PERMS)
    assert bfs_simulation(rows, cols, start_pos, end_pos, directions) == int(
        oracle(format_block([(rows, cols, start_pos, end_pos, directions)])).strip()
    )


def build_suite():
    suite = Suite(
        "DCEPCA02",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=293,
        max_output_bytes=50,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "grid_1x1_same", format_block([(1, 1, (0, 0), (0, 0), "LRUD")]))
    suite.add("02_tiny", "grid_1x2_forward", format_block([(1, 2, (0, 0), (0, 1), "RULD")]))
    suite.add("02_tiny", "grid_1x2_backward", format_block([(1, 2, (0, 1), (0, 0), "LURD")]))
    suite.add("02_tiny", "grid_2x1_forward", format_block([(2, 1, (0, 0), (1, 0), "DLUR")]))
    suite.add("02_tiny", "grid_2x1_backward", format_block([(2, 1, (1, 0), (0, 0), "ULDR")]))
    suite.add("02_tiny", "grid_1x3_middle_ok", format_block([(1, 3, (0, 0), (0, 1), "RULD")]))
    suite.add("02_tiny", "grid_3x1_middle_ok", format_block([(3, 1, (0, 0), (1, 0), "DULR")]))
    suite.add("02_tiny", "grid_2x2_diag", format_block([(2, 2, (0, 0), (1, 1), "DRUL")]))

    suite.add("03_boundary", "same_corners_500", format_block([
        (500, 500, (0, 0), (0, 0), "LRUD"),
        (500, 500, (0, 499), (0, 499), "UDLR"),
        (500, 500, (499, 0), (499, 0), "URDL"),
        (500, 500, (499, 499), (499, 499), "DLUR"),
        (500, 500, (250, 250), (250, 250), "ULDR"),
    ]))
    suite.add("03_boundary", "strip_1x500", format_block([
        (1, 500, (0, 0), (0, 499), "RULD"),
        (1, 500, (0, 0), (0, 250), "RLUD"),
        (1, 500, (0, 0), (0, 250), "RULD"),
        (1, 500, (0, 499), (0, 0), "LURD"),
        (1, 500, (0, 499), (0, 1), "LDUR"),
    ]))
    suite.add("03_boundary", "strip_500x1", format_block([
        (500, 1, (0, 0), (499, 0), "DLUR"),
        (500, 1, (0, 0), (250, 0), "DULR"),
        (500, 1, (0, 0), (250, 0), "DLUR"),
        (500, 1, (499, 0), (0, 0), "ULDR"),
        (500, 1, (499, 0), (1, 0), "URDL"),
    ]))
    suite.add("03_boundary", "borders_top_bottom", format_block([
        (500, 500, (250, 250), (0, 250), "DULR"),
        (500, 500, (250, 250), (0, 250), "LRUD"),
        (500, 500, (250, 250), (499, 250), "DULR"),
        (500, 500, (250, 250), (499, 250), "LRUD"),
    ]))
    suite.add("03_boundary", "borders_left_right", format_block([
        (500, 500, (250, 250), (250, 0), "LRUD"),
        (500, 500, (250, 250), (250, 0), "LURD"),
        (500, 500, (250, 250), (250, 499), "RLUD"),
        (500, 500, (250, 250), (250, 499), "RDUL"),
    ]))
    suite.add("03_boundary", "opposite_corners_splits", format_block([
        (500, 500, (0, 0), (499, 499), "URDL"),
        (500, 500, (0, 0), (499, 499), "DRUL"),
        (500, 500, (0, 0), (499, 499), "LRUD"),
        (500, 500, (499, 499), (0, 0), "ULDR"),
        (500, 500, (499, 499), (0, 0), "URDL"),
        (500, 500, (0, 499), (499, 0), "DLUR"),
        (500, 500, (499, 0), (0, 499), "URDL"),
    ]))
    suite.add("03_boundary", "one_step_from_edge", format_block([
        (500, 500, (1, 1), (0, 1), "ULDR"),
        (500, 500, (1, 1), (1, 0), "LURD"),
        (500, 500, (498, 498), (499, 498), "DRUL"),
        (500, 500, (498, 498), (498, 499), "RDUL"),
    ]))
    suite.add("03_boundary", "min_positive_sum", format_block([
        (3, 3, (1, 1), (1, 2), "RULD"),
        (3, 3, (1, 1), (2, 1), "DULR"),
        (3, 3, (1, 1), (1, 0), "LRUD"),
        (3, 3, (1, 1), (0, 1), "UDLR"),
    ]))

    suite.add("04_structured", "adjacent_four_dirs", format_block([
        (10, 10, (5, 5), (4, 5), "UDLR"),
        (10, 10, (5, 5), (6, 5), "UDLR"),
        (10, 10, (5, 5), (5, 4), "LRUD"),
        (10, 10, (5, 5), (5, 6), "LRUD"),
    ]))
    suite.add("04_structured", "square_all_splits", format_block([
        (20, 20, (5, 5), (15, 15), "LRUD"),
        (20, 20, (5, 5), (15, 15), "UDLR"),
        (20, 20, (5, 5), (15, 15), "ULDR"),
        (20, 20, (5, 5), (15, 15), "URDL"),
        (20, 20, (5, 5), (15, 15), "DLUR"),
        (20, 20, (5, 5), (15, 15), "DRUL"),
    ]))
    suite.add("04_structured", "wide_rect_splits", format_block([
        (7, 50, (3, 10), (3, 40), "LRUD"),
        (7, 50, (3, 10), (3, 40), "URDL"),
        (7, 50, (3, 10), (3, 40), "ULDR"),
        (7, 50, (3, 10), (0, 49), "DLUR"),
        (7, 50, (3, 10), (6, 0), "RULD"),
    ]))
    suite.add("04_structured", "tall_rect_splits", format_block([
        (50, 7, (10, 3), (40, 3), "UDLR"),
        (50, 7, (10, 3), (40, 3), "URDL"),
        (50, 7, (10, 3), (40, 3), "ULDR"),
        (50, 7, (10, 3), (49, 0), "DLUR"),
        (50, 7, (10, 3), (0, 6), "RULD"),
    ]))
    suite.add("04_structured", "symmetric_mirror", format_block([
        (15, 15, (2, 12), (12, 2), "LRUD"),
        (15, 15, (12, 2), (2, 12), "LRUD"),
        (15, 15, (2, 2), (12, 12), "LRUD"),
        (15, 15, (12, 12), (2, 2), "LRUD"),
    ]))
    suite.add("04_structured", "same_row_same_col", format_block([
        (12, 12, (6, 1), (6, 10), "RLUD"),
        (12, 12, (6, 1), (6, 10), "RULD"),
        (12, 12, (1, 6), (10, 6), "DULR"),
        (12, 12, (1, 6), (10, 6), "DLUR"),
    ]))

    suite.add("05_adversarial", "corner_blocked_a", format_block([
        (500, 500, (0, 0), (499, 499), "ULDR"),
        (500, 500, (0, 0), (0, 499), "DLUR"),
        (500, 500, (499, 499), (0, 0), "DRUL"),
        (500, 500, (499, 0), (499, 499), "ULDR"),
    ]))
    suite.add("05_adversarial", "corner_blocked_b", format_block([
        (500, 500, (0, 0), (499, 499), "DRUL"),
        (500, 500, (0, 0), (0, 499), "URDL"),
        (500, 500, (499, 499), (0, 0), "ULDR"),
        (500, 500, (499, 0), (499, 499), "DRUL"),
    ]))
    suite.add("05_adversarial", "detour_plus_two", format_block([
        (500, 500, (0, 0), (499, 498), "ULDR"),
        (500, 500, (0, 0), (498, 499), "ULDR"),
        (500, 500, (499, 499), (0, 1), "DRUL"),
        (500, 500, (499, 499), (1, 0), "DRUL"),
    ]))
    suite.add("05_adversarial", "ul_dr_vs_transpose", format_block([
        (2, 5, (0, 0), (1, 4), "ULDR"),
        (2, 5, (0, 0), (0, 4), "ULDR"),
        (5, 2, (0, 0), (4, 1), "ULDR"),
        (5, 2, (0, 0), (4, 0), "ULDR"),
        (3, 6, (1, 0), (0, 5), "ULDR"),
        (6, 3, (0, 1), (5, 0), "DRUL"),
    ]))
    suite.add("05_adversarial", "ur_dl_vs_cartesian", format_block([
        (2, 4, (0, 2), (1, 1), "URDL"),
        (2, 4, (0, 2), (0, 3), "RULD"),
        (4, 2, (2, 0), (1, 1), "URDL"),
        (4, 2, (2, 0), (3, 0), "DLUR"),
    ]))
    suite.add("05_adversarial", "near_corner_asymmetric", format_block([
        (500, 500, (0, 0), (1, 1), "ULDR"),
        (500, 500, (0, 0), (1, 1), "DRUL"),
        (500, 500, (499, 499), (498, 498), "ULDR"),
        (500, 500, (499, 499), (498, 498), "DRUL"),
    ]))
    suite.add("05_adversarial", "only_one_in_bounds", format_block([
        (1, 2, (0, 0), (0, 1), "LRUD"),
        (1, 2, (0, 0), (0, 1), "UDLR"),
        (2, 1, (0, 0), (1, 0), "UDLR"),
        (2, 1, (0, 0), (1, 0), "LRUD"),
    ]))

    def make_random_block(rng, count):
        cases = []
        for idx in range(count):
            mode = idx % 4
            if mode == 0:
                rows = rng.randint(1, 10)
                cols = rng.randint(1, 10)
            elif mode == 1:
                rows = rng.randint(1, 80)
                cols = rng.randint(1, 80)
            elif mode == 2:
                rows = rng.randint(50, 500)
                cols = rng.randint(50, 500)
            else:
                rows = rng.choice([1, 2, 3, 499, 500])
                cols = rng.randint(1, 500)
            start_pos = (rng.randrange(rows), rng.randrange(cols))
            end_pos = (rng.randrange(rows), rng.randrange(cols))
            directions = rng.choice(ALL_PERMS)
            cases.append((rows, cols, start_pos, end_pos, directions))
        return format_block(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=10)

    suite.add("07_exhaustive", "perms_corner_0_9", format_block([
        (3, 4, (0, 1), (2, 3), perm) for perm in ALL_PERMS[0:10]
    ]))
    suite.add("07_exhaustive", "perms_corner_10_19", format_block([
        (3, 4, (0, 1), (2, 3), perm) for perm in ALL_PERMS[10:20]
    ]))
    suite.add("07_exhaustive", "perms_corner_20_23", format_block([
        (3, 4, (0, 1), (2, 3), perm) for perm in ALL_PERMS[20:24]
    ]))
    pairs_2x2 = [
        (2, 2, (sx, sy), (ex, ey), "ULDR")
        for sx in range(2)
        for sy in range(2)
        for ex in range(2)
        for ey in range(2)
    ]
    suite.add("07_exhaustive", "grid_2x2_pairs_a", format_block(pairs_2x2[0:8]))
    suite.add("07_exhaustive", "grid_2x2_pairs_b", format_block(pairs_2x2[8:16]))
    pairs_1x3 = [
        (1, 3, (0, sy), (0, ey), "RULD")
        for sy in range(3)
        for ey in range(3)
    ]
    suite.add("07_exhaustive", "grid_1x3_all_pairs", format_block(pairs_1x3))

    max_input_cases = [
        (500, 500, (100 + idx, 200 + idx), (499 - idx, 450 - idx), ALL_PERMS[idx])
        for idx in range(10)
    ]
    max_input_text = format_block(max_input_cases)
    assert len(max_input_text.encode("utf-8")) == 293
    suite.add("08_max_input", "max_10_cases_293b", max_input_text)

    max_output_cases = [
        (500, 500, (idx, 0), (499, 498 - idx), "ULDR")
        for idx in range(10)
    ]
    max_output_text = format_block(max_output_cases)
    max_output_expected = oracle(max_output_text)
    assert len(max_output_expected.encode("utf-8")) == 50
    suite.add("09_max_output", "max_10_four_digit", max_output_text)

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  3  \n\n  5   5 \n  1   1 \n  3   4 \n   LRUD   \n\n 2  4\n 0  2\n 0  3\n RULD \n\n2 4\n0 2\n1 1\nURDL\n\n",
        expected="10\n-1\n6\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_sample",
        SAMPLE.replace("\n", "\r\n"),
        expected=SAMPLE_OUT,
        raw=True,
    )
    suite.add(
        "10_format",
        "inline_tokens",
        "2 5 5 1 1 3 4 LRUD 2 4 0 2 1 1 URDL\n",
        expected="10\n6\n",
    )

    suite.add("11_state", "repeated_identical", format_block([
        (5, 5, (1, 1), (3, 4), "LRUD") for _ in range(10)
    ]))
    suite.add("11_state", "alternating_states", format_block([
        (1, 1, (0, 0), (0, 0), "LRUD"),
        (2, 4, (0, 2), (0, 3), "RULD"),
        (500, 500, (0, 0), (499, 498), "ULDR"),
        (1, 1, (0, 0), (0, 0), "UDLR"),
        (500, 500, (0, 0), (499, 499), "ULDR"),
        (2, 4, (0, 2), (1, 1), "URDL"),
        (500, 500, (499, 499), (499, 499), "LRUD"),
        (1, 2, (0, 0), (0, 1), "LRUD"),
        (500, 500, (0, 0), (499, 499), "URDL"),
        (5, 5, (1, 1), (3, 4), "LRUD"),
    ]))

    suite.add("12_numeric", "max_1996_and_min_0", format_block([
        (500, 500, (0, 0), (499, 498), "ULDR"),
        (500, 500, (0, 0), (498, 499), "ULDR"),
        (500, 500, (0, 0), (499, 499), "URDL"),
        (500, 500, (0, 0), (0, 0), "LRUD"),
        (500, 500, (0, 0), (0, 1), "RULD"),
    ]))
    suite.add("12_numeric", "threshold_999_1000", format_block([
        (500, 500, (0, 0), (249, 250), "URDL"),
        (500, 500, (0, 0), (250, 250), "URDL"),
        (500, 500, (0, 0), (250, 249), "DRUL"),
        (500, 500, (0, 0), (499, 0), "DRUL"),
        (500, 500, (0, 0), (0, 499), "URDL"),
    ]))
    suite.add("12_numeric", "unreachable_modes", format_block([
        (500, 500, (250, 250), (0, 0), "ULDR"),
        (500, 500, (250, 250), (0, 0), "DRUL"),
        (500, 500, (250, 250), (0, 499), "URDL"),
        (500, 500, (250, 250), (499, 0), "DLUR"),
        (500, 500, (250, 250), (499, 499), "ULDR"),
    ]))

    suite.add("13_long_run", "ten_max_grids_a", format_block([
        (500, 500, (0, idx), (499, 499 - idx), "URDL") for idx in range(10)
    ]))
    suite.add("13_long_run", "ten_max_grids_b", format_block([
        (500, 500, (idx, 499), (499 - idx, 0), "DLUR") for idx in range(10)
    ]))

    extreme_cases = [
        (500, 500, (100, 100 + idx), (499, 498 - idx), "ULDR")
        for idx in range(10)
    ]
    extreme_text = format_block(extreme_cases)
    assert len(extreme_text.encode("utf-8")) == 293
    assert len(oracle(extreme_text).encode("utf-8")) == 50
    suite.add("14_extreme", "combined_max_in_and_out", extreme_text)

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        SAMPLE.rstrip("\n"),
        expected=SAMPLE_OUT,
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "0003\n005 005\n001 001\n003 004\nLRUD\n002 004\n000 002\n000 003\nRULD\n002 004\n000 002\n001 001\nURDL\n",
        expected=SAMPLE_OUT,
    )
    suite.add(
        "15_envelope",
        "tabs_and_trailing_spaces",
        "2\t \n500\t500   \n000\t000 \n499\t498\t \nULDR  \n5\t5\n1\t1\n3\t4\nLRUD\t",
        expected="1996\n10\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "mixed_crlf_blank_only",
        "2\r\n   \t  \r\n500 500\r\n100 100\r\n499 498\r\nULDR\r\n\t\r\n500 500\r\n499 499\r\n499 499\r\nLRUD   ",
        expected="1596\n0\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Statement defines a rectangular grid with closed-form neighbor distances; no tree, graph depth, or recursive structure exists.",
    )
    suite.skip(
        "17_memory",
        "Constraints bound T <= 10 and M, N <= 500 inside a 1536 MB limit, and the solution uses constant state without allocating a grid.",
    )
    suite.skip(
        "18_precision",
        "All coordinates and arrival times are exact non-negative integers with no floating-point inputs, divisions, or rounding rules.",
    )
    suite.skip(
        "19_collision",
        "Each test case holds grid dimensions, start and end coordinates, and four direction letters; no hashing or key lookups are used.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every rectangular grid cell is reached at exact Manhattan distance from start, so checking the two final-hop neighbors per type is exact.",
    )

    return suite


if __name__ == "__main__":
    build_suite().write()
