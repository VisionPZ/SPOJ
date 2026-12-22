#!/usr/bin/env python3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

KNIGHT_STEPS = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
SAMPLE = """\
2
3 3
...
...
...
3 3
...
.#.
...
"""


def parse_cases(text):
    tokens = []
    pos = 0
    total = len(text)
    while pos < total:
        while pos < total and text[pos].isspace():
            pos += 1
        if pos >= total:
            break
        start = pos
        while pos < total and not text[pos].isspace():
            pos += 1
        tokens.append(text[start:pos])
    idx = 0
    t = int(tokens[idx])
    idx += 1
    cases = []
    for _ in range(t):
        rows = int(tokens[idx])
        cols = int(tokens[idx + 1])
        idx += 2
        cells = []
        while len(cells) < rows * cols:
            for ch in tokens[idx]:
                if ch in ".#":
                    cells.append(ch)
            idx += 1
        grid = ["".join(cells[r * cols:(r + 1) * cols]) for r in range(rows)]
        cases.append((rows, cols, grid))
    return cases


def solve_oracle_grid(rows, cols, grid):
    open_cells = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "."]
    k = len(open_cells)
    if k == 0:
        return 0
    adj = [0] * k
    has_edge = False
    for i in range(k):
        ri, ci = open_cells[i]
        for j in range(i + 1, k):
            rj, cj = open_cells[j]
            if (ri - rj, ci - cj) in KNIGHT_STEPS:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
                has_edge = True
    if not has_edge:
        return k
    best = [0]

    def dfs_three_color(pos, black_mask, white_mask, black_cnt, white_cnt):
        rem = k - pos
        if abs(black_cnt - white_cnt) > rem + 1:
            return
        max_possible = black_cnt + white_cnt + rem
        if abs(black_cnt - white_cnt) > 1:
            excess = abs(black_cnt - white_cnt) - 1
            if max_possible - (max_possible & 1) <= best[0] and excess > rem:
                return
        if max_possible <= best[0]:
            return
        if pos == k:
            if abs(black_cnt - white_cnt) <= 1 and black_cnt + white_cnt > best[0]:
                best[0] = black_cnt + white_cnt
            return
        if (adj[pos] & white_mask) == 0:
            dfs_three_color(pos + 1, black_mask | (1 << pos), white_mask, black_cnt + 1, white_cnt)
        if (adj[pos] & black_mask) == 0:
            dfs_three_color(pos + 1, black_mask, white_mask | (1 << pos), black_cnt, white_cnt + 1)
        dfs_three_color(pos + 1, black_mask, white_mask, black_cnt, white_cnt)

    dfs_three_color(0, 0, 0, 0, 0)
    return best[0]


def oracle(text):
    answers = []
    for rows, cols, grid in parse_cases(text):
        answers.append(str(solve_oracle_grid(rows, cols, grid)))
    return "\n".join(answers) + "\n"


def format_case(grids):
    lines = [str(len(grids))]
    for rows, cols, grid in grids:
        lines.append(f"{rows} {cols}")
        lines.extend(grid)
    return "\n".join(lines) + "\n"


def make_grid(rows, cols, open_coords):
    grid = [["#"] * cols for _ in range(rows)]
    for r, c in open_coords:
        grid[r][c] = "."
    return (rows, cols, ["".join(row) for row in grid])


def make_random_grid(rng, rows=None, cols=None, open_count=None, bias=None):
    if rows is None:
        rows = rng.randint(1, 10)
    if cols is None:
        cols = rng.randint(1, 10)
    max_open = min(10, rows * cols)
    if open_count is None:
        open_count = rng.randint(0, max_open)
    else:
        open_count = min(open_count, max_open)
    all_coords = [(r, c) for r in range(rows) for c in range(cols)]
    if bias == "same_parity":
        pool = [p for p in all_coords if (p[0] + p[1]) % 2 == 0]
        if len(pool) >= open_count:
            all_coords = pool
    elif bias == "compact":
        max_r = min(rows, 4)
        max_c = min(cols, 4)
        pool = [(r, c) for r in range(max_r) for c in range(max_c)]
        if len(pool) >= open_count:
            all_coords = pool
    chosen = rng.sample(all_coords, open_count)
    return make_grid(rows, cols, chosen)


def build_suite():
    root = Path(__file__).resolve().parent
    suite = Suite(
        "DCEPC502",
        oracle,
        root,
        min_random_seeds=32,
        level=2,
        max_input_bytes=582,
        max_output_bytes=15,
    )
    suite.sample(SAMPLE)

    tiny_cases = [
        ("one_closed", [make_grid(1, 1, [])]),
        ("one_open", [make_grid(1, 1, [(0, 0)])]),
        ("row_two_open", [make_grid(1, 2, [(0, 0), (0, 1)])]),
        ("col_two_open", [make_grid(2, 1, [(0, 0), (1, 0)])]),
        ("two_by_two_all_closed", [make_grid(2, 2, [])]),
        ("two_by_two_all_open", [make_grid(2, 2, [(0, 0), (0, 1), (1, 0), (1, 1)])]),
        ("two_by_three_pair", [make_grid(2, 3, [(0, 0), (1, 2)])]),
        ("three_by_two_pair", [make_grid(3, 2, [(0, 0), (2, 1)])]),
        ("two_by_three_path3", [make_grid(2, 3, [(0, 0), (1, 2), (0, 1)])]),
        ("single_row_ten", [make_grid(1, 10, [(0, c) for c in range(10)])]),
        ("single_col_ten", [make_grid(10, 1, [(r, 0) for r in range(10)])]),
    ]
    for label, grids in tiny_cases:
        suite.add("02_tiny", label, format_case(grids))

    boundary_cases = [
        ("ten_by_ten_empty", [make_grid(10, 10, [])]),
        ("ten_by_ten_one_corner", [make_grid(10, 10, [(0, 0)])]),
        ("ten_by_ten_four_corners", [make_grid(10, 10, [(0, 0), (0, 9), (9, 0), (9, 9)])]),
        ("ten_by_ten_two_opposite_moves", [make_grid(10, 10, [(0, 0), (1, 2), (9, 9), (7, 8)])]),
        ("ten_by_ten_ten_diagonal", [make_grid(10, 10, [(i, i) for i in range(10)])]),
        ("max_k_ten_in_2x5", [make_grid(2, 5, [(r, c) for r in range(2) for c in range(5)])]),
        ("max_k_ten_in_5x2", [make_grid(5, 2, [(r, c) for r in range(5) for c in range(2)])]),
        ("five_mixed_bounds", [
            make_grid(10, 10, []),
            make_grid(10, 10, [(5, 5)]),
            make_grid(10, 10, [(0, 0), (1, 2)]),
            make_grid(10, 10, [(r, c) for r in range(3) for c in range(3)]),
            make_grid(10, 10, [(i, (i + 1) % 10) for i in range(10)]),
        ]),
    ]
    for label, grids in boundary_cases:
        suite.add("03_boundary", label, format_case(grids))

    structured_cases = [
        ("all_even_parity", [make_grid(10, 10, [(0, 0), (0, 2), (0, 4), (0, 6), (0, 8), (2, 0), (2, 2), (2, 4), (2, 6), (2, 8)])]),
        ("all_odd_parity", [make_grid(10, 10, [(0, 1), (0, 3), (0, 5), (0, 7), (0, 9), (3, 0), (3, 2), (3, 4), (3, 6), (3, 8)])]),
        ("knight_chain_ten", [make_grid(10, 10, [(0, 0), (1, 2), (2, 4), (3, 6), (4, 8), (6, 7), (7, 5), (8, 3), (9, 1), (7, 0)])]),
        ("eight_cycle_plus_two_iso", [make_grid(10, 10, [(r, c) for r in range(3) for c in range(3) if (r, c) != (1, 1)] + [(9, 9), (8, 8)])]),
        ("two_disjoint_edges", [make_grid(6, 6, [(0, 0), (1, 2), (4, 4), (5, 2)])]),
        ("five_disjoint_edges", [make_grid(10, 10, [(0, 0), (1, 2), (0, 5), (1, 7), (4, 0), (5, 2), (4, 5), (5, 7), (8, 0), (9, 2)])]),
        ("path_of_four_and_six", [make_grid(10, 10, [(0, 0), (1, 2), (2, 0), (3, 2), (6, 0), (7, 2), (8, 0), (9, 2), (7, 1), (8, 3)])]),
    ]
    for label, grids in structured_cases:
        suite.add("04_structured", label, format_case(grids))

    star_eight = [(5, 5), (3, 4), (3, 6), (4, 3), (4, 7), (6, 3), (6, 7), (7, 4), (7, 6)]
    adv_cases = [
        ("full_star_nine", [make_grid(10, 10, star_eight)]),
        ("star_plus_isolated", [make_grid(10, 10, star_eight + [(0, 0)])]),
        ("star_plus_neighbor_of_leaf", [make_grid(10, 10, star_eight + [(1, 3)])]),
        ("three_by_three_plus_bridge", [make_grid(4, 4, [(r, c) for r in range(3) for c in range(3)] + [(3, 3)])]),
        ("three_by_four_dense_ten", [make_grid(3, 4, [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 3)])]),
        ("four_by_four_cluster", [make_grid(4, 4, [(0, 1), (0, 2), (1, 0), (1, 2), (1, 3), (2, 0), (2, 1), (2, 3), (3, 1), (3, 2)])]),
    ]
    for label, grids in adv_cases:
        suite.add("05_adversarial", label, format_case(grids))

    def make_random_block(rng, _per_seed):
        t = 1 if rng.random() < 0.25 else rng.randint(2, 5)
        grids = []
        for _ in range(t):
            pick = rng.random()
            if pick < 0.2:
                grids.append(make_random_grid(rng, bias="compact"))
            elif pick < 0.35:
                grids.append(make_random_grid(rng, bias="same_parity"))
            else:
                grids.append(make_random_grid(rng))
        return format_case(grids)

    suite.random_cases(make_random_block, seeds=36, per_seed=1)

    def make_exhaustive():
        coords = [(r, c) for r in range(2) for c in range(3)]
        all_grids = []
        for mask in range(1 << len(coords)):
            chosen = [coords[bit] for bit in range(len(coords)) if (mask >> bit) & 1]
            all_grids.append(make_grid(2, 3, chosen))
        batches = []
        for start in range(0, len(all_grids), 5):
            chunk = all_grids[start:start + 5]
            batches.append((f"b{start // 5:02d}", format_case(chunk)))
        return batches

    suite.exhaustive_cases(make_exhaustive)

    max_in_grids = [
        make_grid(10, 10, [(0, 0), (1, 2), (2, 4), (3, 6), (4, 8), (6, 7), (7, 5), (8, 3), (9, 1), (7, 0)]),
        make_grid(10, 10, star_eight + [(0, 9)]),
        make_grid(10, 10, [(0, 0), (0, 2), (0, 4), (0, 6), (0, 8), (9, 1), (9, 3), (9, 5), (9, 7), (9, 9)]),
        make_grid(10, 10, [(2, 2), (2, 3), (2, 4), (3, 2), (3, 4), (4, 2), (4, 3), (4, 4), (5, 5), (6, 3)]),
        make_grid(10, 10, [(1, 1), (2, 3), (3, 1), (4, 3), (5, 1), (6, 3), (7, 1), (8, 3), (9, 1), (5, 5)]),
    ]
    suite.add("08_max_input", "max_5x10x10", format_case(max_in_grids))

    indep_ten = [(0, 0), (0, 2), (0, 4), (0, 6), (0, 8), (2, 0), (2, 2), (2, 4), (2, 6), (2, 8)]
    max_out_grids = [
        make_grid(10, 10, indep_ten),
        make_grid(10, 10, [(r, c) for r, c in indep_ten[:9]] + [(4, 0)]),
        make_grid(10, 10, [(r + 1, c + 1) for r, c in indep_ten]),
        make_grid(10, 10, [(0, c) for c in range(10)]),
        make_grid(10, 10, [(r, 9) for r in range(10)]),
    ]
    suite.add("09_max_output", "all_tens", format_case(max_out_grids))

    spaced_input = (
        "  3  \n\n"
        " 3   3 \n"
        "...\n"
        "...\n"
        "...\n\n"
        "   3   3   \n"
        "...\n"
        ".#.\n"
        "...\n\n"
        "2  3\n"
        ".#.\n"
        "#.#\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", spaced_input)

    state_a = [
        make_grid(10, 10, indep_ten),
        make_grid(10, 10, []),
        make_grid(3, 3, [(r, c) for r in range(3) for c in range(3)]),
        make_grid(1, 1, [(0, 0)]),
        make_grid(3, 3, [(r, c) for r in range(3) for c in range(3) if (r, c) != (1, 1)]),
    ]
    state_b = [
        make_grid(10, 10, star_eight + [(0, 0)]),
        make_grid(10, 10, []),
        make_grid(10, 10, indep_ten),
        make_grid(2, 3, [(0, 0), (1, 2)]),
        make_grid(10, 10, []),
    ]
    suite.add("11_state", "alternating_sizes", format_case(state_a))
    suite.add("11_state", "high_zero_high_low", format_case(state_b))

    numeric_grids = [
        make_grid(10, 10, []),
        make_grid(10, 10, [(9, 9)]),
        make_grid(10, 10, [(0, 0), (1, 2), (2, 4)]),
        make_grid(10, 10, [(r, c) for r in range(3) for c in range(3)]),
        make_grid(10, 10, indep_ten),
    ]
    suite.add("12_numeric", "zero_to_ten_outputs", format_case(numeric_grids))

    long_run_grids = [
        make_grid(10, 10, [(2, 2), (2, 4), (3, 3), (3, 5), (4, 2), (4, 4), (5, 3), (5, 5), (6, 2), (6, 4)]),
        make_grid(10, 10, [(1, 2), (1, 4), (2, 1), (2, 3), (2, 5), (3, 2), (3, 4), (4, 1), (4, 3), (4, 5)]),
        make_grid(10, 10, [(0, 0), (1, 2), (2, 1), (3, 3), (4, 2), (5, 4), (6, 3), (7, 5), (8, 4), (9, 6)]),
        make_grid(10, 10, [(4, 4), (2, 3), (2, 5), (3, 2), (3, 6), (5, 2), (5, 6), (6, 3), (6, 5), (7, 7)]),
        make_grid(10, 10, [(0, 1), (1, 3), (2, 0), (2, 2), (3, 1), (4, 3), (5, 0), (5, 2), (6, 1), (7, 3)]),
    ]
    suite.add("13_long_run", "five_dense_10x10", format_case(long_run_grids))

    extreme_grids = [
        make_grid(10, 10, star_eight + [(9, 9)]),
        make_grid(10, 10, [(0, 0), (1, 2), (2, 0), (0, 2), (1, 0), (2, 2), (3, 1), (1, 3), (2, 4), (4, 3)]),
        make_grid(10, 10, [(0, 0), (0, 9), (9, 0), (9, 9), (4, 4), (5, 6), (6, 4), (4, 6), (3, 5), (5, 4)]),
        make_grid(10, 10, [(i, (i * 2) % 10) for i in range(10)]),
        make_grid(10, 10, [(2, 3), (2, 4), (3, 1), (3, 5), (4, 2), (4, 6), (5, 1), (5, 5), (6, 3), (6, 4)]),
    ]
    suite.add("14_extreme", "combined_maxima", format_case(extreme_grids))

    env_text = (
        "05\t  \r\n"
        "03\t03  \r\n"
        "... \r\n"
        "...\t\r\n"
        "...\r\n"
        "\r\n"
        "03   03\r\n"
        "...\r\n"
        ".#.\r\n"
        "...\r\n"
        "010\t010\r\n"
        + "\r\n".join(make_grid(10, 10, indep_ten)[2]) + "\r\n"
        "01\t01\r\n"
        ".\r\n"
        "02 03\r\n"
        ".#.\r\n"
        "#.#"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, expected=oracle(env_text), raw=True)

    suite.skip(
        "16_recursion",
        "Problem limits open positions '.' to at most 10, so no deep chain or recursion over 10 exists.",
    )
    suite.skip(
        "17_memory",
        "Grid is at most 10 by 10 with at most 10 open positions and T at most 5, so allocation is tiny.",
    )
    suite.skip(
        "18_precision",
        "Problem uses exact integer counts of at most 10 knights with no division, rounding, or floats.",
    )
    suite.skip(
        "19_collision",
        "Open positions fit in a 10-bit mask with direct indexing, so no hashing or key clustering occurs.",
    )

    shifted_star = [(4, 4), (2, 3), (2, 5), (3, 2), (3, 6), (5, 2), (5, 6), (6, 3), (6, 5)]
    trap_cases = [
        ("cycle_vs_mis", [make_grid(3, 3, [(r, c) for r in range(3) for c in range(3) if (r, c) != (1, 1)])]),
        ("star_center_trap", [make_grid(9, 9, shifted_star)]),
        ("star_plus_leaf_pair", [make_grid(10, 10, shifted_star + [(2, 2)])]),
        ("asymmetric_components", [make_grid(10, 10, [(0, 0), (1, 2), (2, 0), (9, 9)])]),
        ("two_dense_clusters", [make_grid(6, 6, [(0, 0), (1, 2), (2, 0), (0, 2), (1, 0), (3, 1), (4, 3), (5, 1), (3, 3), (4, 1)])]),
    ]
    for label, grids in trap_cases:
        suite.add("20_heuristic_trap", label, format_case(grids))

    report = suite.write()
    print(f"wrote {report['case_count']} cases level={report['suite_level']}")


if __name__ == "__main__":
    build_suite()
