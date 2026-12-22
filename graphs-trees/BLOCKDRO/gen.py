#!/usr/bin/env python3
from __future__ import annotations

import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

DELTAS = ((-2, 0), (-1, 0), (1, 0), (2, 0), (0, -2), (0, -1), (0, 1), (0, 2))

SAMPLE = """1
3 3
3 1
3 1
1 0 0
3 1 1
3 1 1
"""


def format_case(rows, cols, sx, sy, fx, fy, grid):
    lines = [f"{rows} {cols}", f"{sx} {sy}", f"{fx} {fy}"]
    for row in grid:
        lines.append(" ".join(str(value) for value in row))
    return "\n".join(lines) + "\n"


def format_bundle(cases, blank_between=False):
    sep = "\n" if blank_between else ""
    return f"{len(cases)}\n" + sep + sep.join(format_case(*case) for case in cases)


def count_ways_dfs(rows, cols, sx, sy, fx, fy, grid):
    start_row = sx - 1
    start_col = sy - 1
    finish_row = fx - 1
    finish_col = fy - 1
    if not (0 <= start_row < rows and 0 <= start_col < cols):
        return 0
    if not (0 <= finish_row < rows and 0 <= finish_col < cols):
        return 0
    cells = [
        (row_idx, col_idx)
        for row_idx in range(rows)
        for col_idx in range(cols)
        if grid[row_idx][col_idx] > 0
    ]
    index_of = {coord: idx for idx, coord in enumerate(cells)}
    if (start_row, start_col) not in index_of or (finish_row, finish_col) not in index_of:
        return 0
    start_idx = index_of[(start_row, start_col)]
    finish_idx = index_of[(finish_row, finish_col)]
    cell_count = len(cells)
    departures = [grid[row_idx][col_idx] for row_idx, col_idx in cells]
    departures[finish_idx] -= 1
    if any(value < 0 for value in departures):
        return 0
    total_jumps = sum(departures)
    if total_jumps == 0:
        return 1 if start_idx == finish_idx else 0

    adjacency = []
    for row_idx, col_idx in cells:
        neighbors = []
        for dr, dc in DELTAS:
            nr = row_idx + dr
            nc = col_idx + dc
            if (nr, nc) in index_of:
                neighbors.append(index_of[(nr, nc)])
        adjacency.append(tuple(neighbors))

    shifts = []
    current_shift = 0
    for value in departures:
        shifts.append(current_shift)
        current_shift += value.bit_length()
    step_bits = [1 << shift for shift in shifts]
    pos_shift = current_shift

    init_state = 0
    for idx, value in enumerate(departures):
        init_state |= value << shifts[idx]

    remaining = list(departures)
    memo = {}

    def dfs(cell_idx, packed_state, jumps_left):
        if jumps_left == 0:
            return 1 if cell_idx == finish_idx else 0
        key = (cell_idx << pos_shift) | packed_state
        cached = memo.get(key)
        if cached is not None:
            return cached
        if remaining[cell_idx] == 0:
            return 0
        remaining[cell_idx] -= 1
        next_state = packed_state - step_bits[cell_idx]
        next_left = jumps_left - 1
        total = 0
        for neighbor_idx in adjacency[cell_idx]:
            if remaining[neighbor_idx] > 0 or (neighbor_idx == finish_idx and next_left == 0):
                total += dfs(neighbor_idx, next_state, next_left)
        remaining[cell_idx] += 1
        memo[key] = total
        return total

    return dfs(start_idx, init_state, total_jumps)


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    outputs = []
    for _ in range(case_count):
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        sx = int(tokens[pos + 2])
        sy = int(tokens[pos + 3])
        fx = int(tokens[pos + 4])
        fy = int(tokens[pos + 5])
        pos += 6
        grid = []
        for _ in range(rows):
            grid.append([int(value) for value in tokens[pos:pos + cols]])
            pos += cols
        outputs.append(str(count_ways_dfs(rows, cols, sx, sy, fx, fy, grid)))
    return "\n".join(outputs) + "\n"


def generate_walk(rng, rows, cols, jumps, max_attempts=50):
    for _ in range(max_attempts):
        fx = rng.randrange(rows)
        fy = rng.randrange(cols)
        grid = [[0] * cols for _ in range(rows)]
        grid[fx][fy] = 1
        cx, cy = fx, fy
        for _ in range(jumps):
            options = []
            for dr, dc in DELTAS:
                nx, ny = cx + dr, cy + dc
                if 0 <= nx < rows and 0 <= ny < cols:
                    options.append((nx, ny))
            cx, cy = rng.choice(options)
            grid[cx][cy] += 1
        if rows * cols <= 25 or jumps <= 20:
            return (rows, cols, cx + 1, cy + 1, fx + 1, fy + 1, grid)
        active = sum(1 for row in grid for val in row if val > 0)
        if active <= 16:
            return (rows, cols, cx + 1, cy + 1, fx + 1, fy + 1, grid)
    return (rows, cols, cx + 1, cy + 1, fx + 1, fy + 1, grid)


def make_two_cell_ping_pong(rows, cols, r1, c1, r2, c2, jumps):
    grid = [[0] * cols for _ in range(rows)]
    grid[r1][c1] = 1
    cx, cy = r1, c1
    for step in range(jumps):
        if step % 2 == 0:
            cx, cy = r2, c2
        else:
            cx, cy = r1, c1
        grid[cx][cy] += 1
    return (rows, cols, cx + 1, cy + 1, r1 + 1, c1 + 1, grid)


def make_max_input_case():
    cases = [
        make_two_cell_ping_pong(8, 8, 0, 0, 0, 1, 25),
        make_two_cell_ping_pong(8, 8, 3, 4, 3, 6, 25),
        make_two_cell_ping_pong(8, 8, 7, 7, 5, 7, 25),
        make_two_cell_ping_pong(8, 8, 2, 2, 4, 2, 25),
        make_two_cell_ping_pong(8, 8, 6, 1, 6, 3, 25),
    ]
    return format_bundle(cases)


def main():
    assert count_ways_dfs(3, 3, 3, 1, 3, 1, [[1, 0, 0], [3, 1, 1], [3, 1, 1]]) == 152
    assert count_ways_dfs(1, 1, 1, 1, 1, 1, [[1]]) == 1
    assert count_ways_dfs(1, 3, 1, 1, 1, 3, [[1, 0, 1]]) == 1
    assert count_ways_dfs(3, 3, 2, 2, 2, 2, [[2, 2, 2], [2, 10, 2], [2, 2, 2]]) == 0

    suite = Suite(
        "BLOCKDRO",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=712,
        max_output_bytes=60,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_cell_ok", format_bundle([(1, 1, 1, 1, 1, 1, [[1]])]))
    suite.add("02_tiny", "single_cell_tall", format_bundle([(1, 1, 1, 1, 1, 1, [[2]])]))
    suite.add("02_tiny", "two_cells_dist1", format_bundle([(1, 2, 1, 1, 1, 2, [[1, 1]])]))
    suite.add("02_tiny", "two_cells_dist2_gap", format_bundle([(1, 3, 1, 1, 1, 3, [[1, 0, 1]])]))

    suite.add("03_boundary", "start_empty", format_bundle([(3, 3, 1, 2, 1, 1, [[1, 0, 1], [0, 0, 0], [0, 0, 0]])]))
    suite.add("03_boundary", "finish_empty", format_bundle([(3, 3, 1, 1, 1, 2, [[1, 0, 1], [0, 0, 0], [0, 0, 0]])]))
    suite.add("03_boundary", "single_stone_diff_pos", format_bundle([(3, 3, 1, 1, 3, 3, [[1, 0, 0], [0, 0, 0], [0, 0, 0]])]))
    suite.add("03_boundary", "unreachable_gap3", format_bundle([(1, 4, 1, 1, 1, 4, [[1, 0, 0, 1]])]))
    suite.add(
        "03_boundary",
        "min_official_3x3_j15",
        format_bundle([(3, 3, 1, 1, 3, 3, [[2, 2, 2], [2, 2, 2], [2, 1, 1]])]),
    )
    suite.add(
        "03_boundary",
        "max_official_8x8_j15",
        format_bundle([
            (
                8,
                8,
                1,
                1,
                5,
                5,
                [
                    [1, 0, 1, 0, 1, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [1, 0, 1, 0, 1, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [1, 0, 1, 0, 1, 0, 1, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [1, 0, 1, 0, 1, 0, 1, 0],
                    [0, 0, 1, 0, 1, 0, 1, 0],
                ],
            )
        ]),
    )

    suite.add(
        "04_structured",
        "all_equal_3x3",
        format_bundle([(3, 3, 1, 1, 1, 1, [[2, 2, 2], [2, 2, 2], [2, 2, 2]])]),
    )
    suite.add(
        "04_structured",
        "checkerboard_5x5",
        format_bundle([
            (
                5,
                5,
                1,
                1,
                5,
                5,
                [
                    [1, 0, 1, 0, 1],
                    [0, 0, 0, 0, 0],
                    [1, 0, 1, 0, 1],
                    [0, 0, 0, 0, 0],
                    [1, 0, 1, 0, 1],
                ],
            )
        ]),
    )
    suite.add(
        "04_structured",
        "cross_5x5",
        format_bundle([
            (
                5,
                5,
                3,
                3,
                3,
                3,
                [
                    [0, 0, 1, 0, 0],
                    [0, 0, 2, 0, 0],
                    [1, 2, 2, 2, 1],
                    [0, 0, 2, 0, 0],
                    [0, 0, 1, 0, 0],
                ],
            )
        ]),
    )
    suite.add(
        "04_structured",
        "disconnected_islands",
        format_bundle([
            (
                4,
                4,
                1,
                1,
                4,
                4,
                [
                    [1, 1, 0, 0],
                    [0, 0, 0, 0],
                    [0, 0, 0, 0],
                    [0, 0, 1, 1],
                ],
            )
        ]),
    )
    suite.add(
        "04_structured",
        "star_impossible",
        format_bundle([(3, 3, 2, 2, 2, 2, [[2, 2, 2], [2, 10, 2], [2, 2, 2]])]),
    )

    suite.add(
        "05_adversarial",
        "dense_3x3_j25_adj",
        format_bundle([(3, 3, 1, 1, 1, 2, [[3, 3, 3], [3, 3, 3], [3, 3, 2]])]),
    )
    suite.add(
        "05_adversarial",
        "dense_3x3_j25_corner",
        format_bundle([(3, 3, 3, 3, 3, 3, [[3, 3, 3], [3, 3, 3], [3, 3, 2]])]),
    )
    suite.add(
        "05_adversarial",
        "dense_3x4_j25",
        format_bundle([(3, 4, 1, 1, 3, 4, [[3, 3, 2, 2], [2, 2, 2, 2], [2, 2, 2, 2]])]),
    )
    suite.add(
        "05_adversarial",
        "mixed_4x4_j25",
        format_bundle([
            (
                4,
                4,
                1,
                1,
                4,
                4,
                [
                    [2, 2, 2, 2],
                    [2, 2, 2, 2],
                    [2, 2, 1, 1],
                    [1, 1, 1, 1],
                ],
            )
        ]),
    )

    def make_random_bundle(rng, per_seed):
        cases = []
        for idx in range(5):
            rows = rng.randint(3, 8)
            cols = rng.randint(3, 8)
            jumps = rng.randint(15, 22) if idx < 4 else rng.randint(15, 20)
            if rows * cols >= 25:
                jumps = min(jumps, 18)
            cases.append(generate_walk(rng, rows, cols, jumps))
        return format_bundle(cases)

    suite.random_cases(make_random_bundle, seeds=32, per_seed=5)

    def make_exhaustive():
        all_cases = []
        for mask in range(1, 16):
            grid = [[(mask >> 0) & 1, (mask >> 1) & 1], [(mask >> 2) & 1, (mask >> 3) & 1]]
            if sum(grid[0]) + sum(grid[1]) <= 4:
                all_cases.append((2, 2, 1, 1, 2, 2, grid))
        yield "all_2x2_bits", format_bundle(all_cases)
        line_cases = []
        for combo in itertools.product((0, 1, 2), repeat=4):
            if 1 <= sum(combo) <= 4 and combo[0] > 0:
                line_cases.append((1, 4, 1, 1, 1, 4, [list(combo)]))
        yield "all_1x4_small", format_bundle(line_cases[:30])

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_712b_5x8x8", make_max_input_case())

    max_out_case = (3, 3, 1, 1, 1, 2, [[3, 3, 3], [3, 3, 3], [3, 3, 2]])
    suite.add(
        "09_max_output",
        "five_high_3x3",
        format_bundle([max_out_case] * 5),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "2\n\n  3   3  \n 3  1 \n3   1\n1  0  0\n3  1  1\n3  1  1\n\n1 3\n1 1\n1 3\n1 0 1\n",
    )

    suite.add(
        "11_state",
        "mixed_reset",
        format_bundle([
            (3, 3, 3, 1, 3, 1, [[1, 0, 0], [3, 1, 1], [3, 1, 1]]),
            (3, 3, 2, 2, 2, 2, [[2, 2, 2], [2, 10, 2], [2, 2, 2]]),
            (1, 1, 1, 1, 1, 1, [[1]]),
            (1, 3, 1, 1, 1, 3, [[1, 0, 1]]),
            (3, 3, 1, 1, 1, 2, [[3, 3, 3], [3, 3, 3], [3, 3, 2]]),
        ]),
    )

    suite.add(
        "12_numeric",
        "over_int32_3x3",
        format_bundle([(3, 3, 1, 1, 1, 1, [[3, 3, 3], [3, 2, 3], [3, 3, 3]])]),
    )
    suite.add(
        "12_numeric",
        "ping_pong_13_13",
        format_bundle([make_two_cell_ping_pong(3, 3, 1, 1, 1, 2, 25)]),
    )

    suite.add(
        "13_long_run",
        "five_dense_3x3_j25",
        format_bundle([
            (3, 3, 3, 3, 3, 3, [[3, 3, 3], [3, 3, 3], [3, 3, 2]]),
            (3, 3, 1, 1, 3, 3, [[3, 3, 3], [3, 3, 3], [3, 3, 2]]),
            (3, 3, 1, 2, 1, 2, [[3, 2, 3], [3, 3, 3], [3, 3, 3]]),
            (3, 3, 1, 1, 1, 1, [[4, 4, 4], [3, 3, 3], [2, 2, 1]]),
            (3, 3, 1, 1, 1, 2, [[3, 3, 3], [3, 3, 3], [3, 3, 2]]),
        ]),
    )

    suite.add(
        "14_extreme",
        "combined_8x8_j25",
        format_bundle([
            make_two_cell_ping_pong(8, 8, 0, 0, 2, 0, 25),
            (
                8,
                8,
                1,
                1,
                1,
                2,
                [
                    [3, 3, 3, 0, 0, 0, 0, 0],
                    [3, 3, 3, 0, 0, 0, 0, 0],
                    [3, 3, 2, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                ],
            ),
            (
                8,
                8,
                8,
                8,
                6,
                8,
                [
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 3, 3, 3],
                    [0, 0, 0, 0, 0, 3, 2, 3],
                    [0, 0, 0, 0, 0, 3, 3, 3],
                ],
            ),
            make_two_cell_ping_pong(8, 8, 7, 0, 7, 1, 25),
            make_two_cell_ping_pong(8, 8, 4, 4, 4, 6, 25),
        ]),
    )

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        "02\r\n\t03\t03   \r\n03 01\r\n03 01\r\n01 00 00\r\n03 01 01\r\n03 01 01\r\n   \r\n01 03\t\r\n01 01\r\n01 03\r\n01 00 01",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The solution is purely iterative layer-by-layer DP with no recursion, and the statement bounds jump count to 25.",
    )

    suite.add(
        "17_memory",
        "max_grid_wide_branch_8x8",
        format_bundle([
            (
                8,
                8,
                1,
                1,
                5,
                5,
                [
                    [2, 2, 2, 1, 1, 0, 0, 0],
                    [2, 2, 2, 1, 0, 0, 0, 0],
                    [2, 2, 2, 1, 0, 0, 0, 0],
                    [1, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 1, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                ],
            ),
            (
                8,
                8,
                1,
                1,
                3,
                4,
                [
                    [2, 2, 2, 2, 0, 0, 0, 0],
                    [2, 2, 2, 2, 0, 0, 0, 0],
                    [2, 2, 2, 2, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 0, 0, 0, 0, 0, 0],
                ],
            ),
        ]),
    )

    suite.skip(
        "18_precision",
        "The statement defines integer island heights and asks for an exact integer count with no floating-point values or rounding.",
    )

    suite.add(
        "19_collision",
        "symmetric_packed_masks",
        format_bundle([
            (3, 3, 1, 1, 3, 3, [[2, 2, 2], [2, 2, 2], [2, 2, 2]]),
            (3, 3, 1, 2, 3, 2, [[2, 2, 2], [2, 2, 2], [2, 2, 2]]),
            (3, 3, 2, 1, 2, 3, [[2, 2, 2], [2, 2, 2], [2, 2, 2]]),
            (3, 3, 1, 3, 3, 1, [[2, 2, 2], [2, 2, 2], [2, 2, 2]]),
            (3, 3, 2, 2, 1, 1, [[2, 2, 2], [2, 2, 2], [2, 2, 2]]),
        ]),
    )

    suite.add(
        "20_heuristic_trap",
        "jump2_and_leaf_trap",
        format_bundle([
            (1, 5, 1, 1, 1, 5, [[2, 1, 2, 0, 1]]),
            (3, 3, 1, 2, 1, 2, [[1, 3, 1], [0, 1, 0], [0, 0, 0]]),
            (3, 4, 1, 1, 1, 4, [[2, 0, 2, 1], [1, 0, 0, 0], [0, 0, 0, 0]]),
        ]),
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases")


if __name__ == "__main__":
    main()
