#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def dsu_components(grid):
    side = len(grid)
    parent = {}
    rank = {}

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(first, second):
        root_first = find(first)
        root_second = find(second)
        if root_first == root_second:
            return
        if rank[root_first] < rank[root_second]:
            root_first, root_second = root_second, root_first
        parent[root_second] = root_first
        if rank[root_first] == rank[root_second]:
            rank[root_first] += 1

    for row in range(side):
        line = grid[row]
        for col in range(side):
            if line[col] == "*":
                cell = (row, col)
                parent[cell] = cell
                rank[cell] = 0
                if row > 0 and grid[row - 1][col] == "*":
                    union(cell, (row - 1, col))
                if col > 0 and line[col - 1] == "*":
                    union(cell, (row, col - 1))

    groups = {}
    for cell in parent:
        groups.setdefault(find(cell), []).append(cell)
    return list(groups.values())


def solve_grid_bruteforce(grid):
    groups = dsu_components(grid)
    assert len(groups) == 2, f"expected 2 maps, got {len(groups)}"
    map_a, map_b = groups[0], groups[1]

    best_l1 = 10**9
    best_l8 = 10**9
    for row_a, col_a in map_a:
        for row_b, col_b in map_b:
            delta_r = abs(row_a - row_b)
            delta_c = abs(col_a - col_b)
            dist_l1 = delta_r + delta_c
            dist_l8 = delta_r if delta_r >= delta_c else delta_c
            if dist_l1 < best_l1:
                best_l1 = dist_l1
            if dist_l8 < best_l8:
                best_l8 = dist_l8
    return 1 if best_l1 == best_l8 else 0


def parse_input(text):
    length = len(text)
    pos = 0

    def read_int():
        nonlocal pos
        while pos < length and not ("0" <= text[pos] <= "9"):
            pos += 1
        value = 0
        while pos < length and "0" <= text[pos] <= "9":
            value = value * 10 + (ord(text[pos]) - 48)
            pos += 1
        return value

    def read_cell():
        nonlocal pos
        while pos < length and text[pos] not in "-*":
            pos += 1
        char = text[pos]
        pos += 1
        return char

    test_count = read_int()
    cases = []
    for _ in range(test_count):
        side = read_int()
        grid = ["".join(read_cell() for _ in range(side)) for _ in range(side)]
        cases.append(grid)
    return cases


def oracle(text):
    cases = parse_input(text)
    lines = []
    for index, grid in enumerate(cases, start=1):
        lines.append(f"Scenario #{index}: {solve_grid_bruteforce(grid)}")
    return "\n".join(lines) + "\n"


def pack_cases(grids):
    parts = [str(len(grids))]
    for grid in grids:
        parts.append(str(len(grid)))
        parts.extend(grid)
    return "\n".join(parts) + "\n"


def pack_expected(answers):
    return "".join(f"Scenario #{idx}: {ans}\n" for idx, ans in enumerate(answers, start=1))


def make_grid(side, cells_a, cells_b):
    board = [["-"] * side for _ in range(side)]
    for row, col in cells_a:
        board[row][col] = "*"
    for row, col in cells_b:
        board[row][col] = "*"
    return ["".join(row) for row in board]


def wrap_c_shape(side, arm_width=1):
    board = [["-"] * side for _ in range(side)]
    mid = side // 2
    top_end = max(1, mid - 2)
    bot_start = min(side - 2, mid + 2)
    for col in range(0, top_end + 1):
        for row in range(0, min(arm_width, side)):
            board[row][col] = "*"
    for row in range(0, mid + 1):
        board[row][0] = "*"
    for col in range(bot_start, side):
        for row in range(max(0, side - arm_width), side):
            board[row][col] = "*"
    for row in range(mid, side):
        board[row][side - 1] = "*"
    return ["".join(row) for row in board]


def random_connected_walk(rng, side, target_size, forbidden):
    candidates = [(r, c) for r in range(side) for c in range(side) if (r, c) not in forbidden]
    if not candidates:
        return []
    start = rng.choice(candidates)
    chosen = {start}
    frontier = [start]
    while len(chosen) < target_size and frontier:
        cur_r, cur_c = rng.choice(frontier)
        neighbors = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = cur_r + dr, cur_c + dc
            if 0 <= nr < side and 0 <= nc < side and (nr, nc) not in chosen and (nr, nc) not in forbidden:
                neighbors.append((nr, nc))
        if not neighbors:
            frontier.remove((cur_r, cur_c))
            continue
        nxt = rng.choice(neighbors)
        chosen.add(nxt)
        frontier.append(nxt)
    return list(chosen)


def random_two_map_grid(rng):
    mode = rng.randrange(5)
    if mode == 0:
        side = rng.randint(2, 6)
    elif mode == 1:
        side = rng.randint(4, 8)
    elif mode == 2:
        side = rng.randint(6, 10)
    else:
        side = rng.randint(3, 7)

    for _ in range(50):
        max_a = max(1, (side * side) // 3)
        size_a = rng.randint(1, max_a)
        cells_a = random_connected_walk(rng, side, size_a, set())
        if not cells_a:
            continue
        forbidden = set(cells_a)
        for row, col in cells_a:
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = row + dr, col + dc
                if 0 <= nr < side and 0 <= nc < side:
                    forbidden.add((nr, nc))
        size_b = rng.randint(1, max_a)
        cells_b = random_connected_walk(rng, side, size_b, forbidden)
        if not cells_b:
            continue
        grid = make_grid(side, cells_a, cells_b)
        if len(dsu_components(grid)) == 2:
            return grid

    return ["*-", "-*"]


def build_c_blocks_max(side, gap=2):
    mid = side // 2
    left_col_end = mid - gap - 1
    right_col_start = mid + gap
    lines = []
    for row in range(side):
        if row <= mid - 2:
            lines.append("*" * (left_col_end + 1) + "-" * (side - left_col_end - 1))
        elif row == mid - 1:
            lines.append("*" + "-" * (side - 1))
        elif row == mid:
            lines.append("*" + "-" * (side - 2) + "*")
        else:
            lines.append("-" * right_col_start + "*" * (side - right_col_start))
    return lines


def build_snake_sep_max(side):
    lines = []
    box = side // 2 - 2
    for row in range(side):
        row_chars = ["-"] * side
        if row <= box:
            if row % 2 == 0:
                for col in range(0, box + 1):
                    row_chars[col] = "*"
            else:
                bridge = box if (row // 2) % 2 == 0 else 0
                row_chars[bridge] = "*"
        elif row >= side - 1 - box:
            local = row - (side - 1 - box)
            if local % 2 == 0:
                for col in range(side - 1 - box, side):
                    row_chars[col] = "*"
            else:
                bridge = side - 1 if (local // 2) % 2 == 0 else side - 1 - box
                row_chars[bridge] = "*"
        lines.append("".join(row_chars))
    return lines


def build_full_snake_tie_max(side):
    lines = []
    last_row = side - 4
    for row in range(side):
        if row <= last_row:
            if row % 2 == 0:
                lines.append("*" * side)
            else:
                if (row // 2) % 2 == 0:
                    lines.append("-" * (side - 1) + "*")
                else:
                    lines.append("*" + "-" * (side - 1))
        elif row == side - 1:
            lines.append("-" * (side // 2) + "*" + "-" * (side - side // 2 - 1))
        else:
            lines.append("-" * side)
    return lines


def build_padded_7x6():
    return [
        "***----",
        "*------",
        "*------",
        "*----*-",
        "-----*-",
        "-----*-",
        "---***-",
    ]


def self_check():
    sample_text = (
        "2\n"
        "5\n"
        "---**\n"
        "---**\n"
        "-----\n"
        "**---\n"
        "**---\n"
        "4\n"
        "*--*\n"
        "*--*\n"
        "*--*\n"
        "*--*\n"
    )
    assert oracle(sample_text) == "Scenario #1: 0\nScenario #2: 1\n"
    assert solve_grid_bruteforce(["*-", "-*"]) == 0
    assert solve_grid_bruteforce(build_padded_7x6()) == 0
    assert solve_grid_bruteforce(["*---*", "----*", "--***", "--*--", "-----"]) == 0
    assert solve_grid_bruteforce(["*-*", "-**", "---"]) == 0
    assert solve_grid_bruteforce(["*--*", "*--*", "*--*", "*--*"]) == 1
    assert solve_grid_bruteforce(wrap_c_shape(10, 1)) == 0
    assert solve_grid_bruteforce(wrap_c_shape(16, 2)) == 0
    assert solve_grid_bruteforce(build_c_blocks_max(12, 2)) == 0
    assert solve_grid_bruteforce(build_c_blocks_max(12, 3)) == 0
    assert solve_grid_bruteforce(build_snake_sep_max(12)) == 0
    assert solve_grid_bruteforce(build_full_snake_tie_max(12)) == 1


def main():
    self_check()
    suite = Suite(
        "RPLJ",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=1_001_000,
        max_output_bytes=100_000,
    )

    sample_text = (
        "2\n"
        "5\n"
        "---**\n"
        "---**\n"
        "-----\n"
        "**---\n"
        "**---\n"
        "4\n"
        "*--*\n"
        "*--*\n"
        "*--*\n"
        "*--*\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "diag_pair_a", pack_cases([["*-", "-*"]]))
    suite.add("02_tiny", "diag_pair_b", pack_cases([["-*", "*-"]]))
    suite.add("02_tiny", "two_rows_tie", pack_cases([["***", "---", "***"]]))
    suite.add("02_tiny", "two_cols_tie", pack_cases([["*-*", "*-*", "*-*"]]))

    suite.add("03_boundary", "min_n_all_pairs", pack_cases([["*-", "-*"], ["-*", "*-"]]))
    suite.add("03_boundary", "gap2_vertical", pack_cases([["*--", "---", "*--"]]))
    suite.add("03_boundary", "gap2_horiz_diag", pack_cases([["*-*", "-**", "---"]]))
    corner_1000 = [["-"] * 1000 for _ in range(1000)]
    corner_1000[0][0] = "*"
    corner_1000[999][999] = "*"
    suite.add(
        "03_boundary",
        "n1000_corners_diag",
        pack_cases([["".join(row) for row in corner_1000]]),
        expected=pack_expected([0]),
    )

    suite.add("04_structured", "parallel_rows", pack_cases([["*****", "-----", "-----", "*****", "-----"]]))
    suite.add("04_structured", "parallel_cols", pack_cases([["*---*", "*---*", "*---*", "*---*", "*---*"]]))
    suite.add("04_structured", "diag_squares", pack_cases([["**----", "**----", "------", "------", "----**", "----**"]]))
    suite.add("04_structured", "single_vs_frame", pack_cases([
        ["****---", "*--*---", "*------", "*--*---", "****---", "-------", "-----**"]
    ]))
    suite.add("04_structured", "l_shape_tie", pack_cases([
        ["*---*", "----*", "--***", "--*--", "-----"]
    ]))

    suite.add("05_adversarial", "wrap_c_10", pack_cases([wrap_c_shape(10, 1)]))
    suite.add("05_adversarial", "wrap_c_18", pack_cases([wrap_c_shape(18, 2)]))
    suite.add("05_adversarial", "nested_u_arms", pack_cases([
        wrap_c_shape(14, 1),
        wrap_c_shape(20, 1),
        wrap_c_shape(24, 2),
    ]))
    suite.add("05_adversarial", "almost_wrap_tie", pack_cases([
        [
            "****----",
            "*-------",
            "*-------",
            "*-----*-",
            "------*-",
            "------*-",
            "---****-",
            "--------",
        ]
    ]))

    def make_random_block(rng, count):
        grids = [random_two_map_grid(rng) for _ in range(count)]
        return pack_cases(grids)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def enum_small_valid(side):
        found = []
        total = 1 << (side * side)
        for mask in range(total):
            grid = []
            stars = 0
            for row in range(side):
                chars = []
                for col in range(side):
                    if (mask >> (row * side + col)) & 1:
                        chars.append("*")
                        stars += 1
                    else:
                        chars.append("-")
                grid.append("".join(chars))
            if stars < 2:
                continue
            if len(dsu_components(grid)) == 2:
                found.append(grid)
        return found

    suite.add("07_exhaustive", "all_2x2_two_maps", pack_cases(enum_small_valid(2)))
    suite.add("07_exhaustive", "all_3x3_two_maps", pack_cases(enum_small_valid(3)))

    max_diag_lines = []
    for row in range(1000):
        if row < 200:
            max_diag_lines.append("-" * 800 + "*" * 200)
        elif row >= 800:
            max_diag_lines.append("*" * 200 + "-" * 800)
        else:
            max_diag_lines.append("-" * 1000)
    suite.add(
        "08_max_input",
        "n1000_diag_blocks",
        pack_cases([max_diag_lines]),
        expected=pack_expected([0]),
    )

    max_col_lines = ["*" + "-" * 998 + "*" for _ in range(1000)]
    suite.add(
        "08_max_input",
        "n1000_parallel_cols",
        pack_cases([max_col_lines]),
        expected=pack_expected([1]),
    )

    tiny_cases = []
    tiny_answers = []
    for idx in range(6000):
        if idx % 3 == 0:
            tiny_cases.append(["*-", "-*"])
            tiny_answers.append(0)
        elif idx % 3 == 1:
            tiny_cases.append(["-*", "*-"])
            tiny_answers.append(0)
        else:
            tiny_cases.append(["*-*", "*-*", "*-*"])
            tiny_answers.append(1)
    suite.add(
        "09_max_output",
        "many_tiny_6000",
        pack_cases(tiny_cases),
        expected=pack_expected(tiny_answers),
    )

    suite.add(
        "10_format",
        "blank_lines_between",
        "3\n\n2\n*-\n-*\n\n\n3\n*-*\n*-*\n*-*\n\n\n3\n*-*\n-**\n---\n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "spaced_grid_cells",
        "2\n   3   \n * - * \n - * * \n - - - \n  2  \n * - \n - * \n",
        raw=True,
    )
    suite.add(
        "10_format",
        "leading_trailing_spaces",
        "  2  \n  4  \n  *--*  \n  *--*  \n  *--*  \n  *--*  \n  2  \n  *-  \n  -*  \n",
        raw=True,
    )

    suite.add(
        "11_state",
        "alternating_zero_one",
        pack_cases([
            wrap_c_shape(10, 1),
            ["*--*", "*--*", "*--*", "*--*"],
            ["*-", "-*"],
            ["*---*", "----*", "--***", "--*--", "-----"],
            wrap_c_shape(12, 1),
            ["*--", "---", "*--"],
            ["-*", "*-"],
        ]),
    )
    suite.add(
        "11_state",
        "repeated_identical",
        pack_cases([wrap_c_shape(8, 1)] * 6 + [["*-*", "*-*", "*-*"]] * 6),
    )
    mixed_large = [
        ["".join(row) for row in corner_1000],
        ["*-", "-*"],
        ["*-*", "*-*", "*-*"],
        build_c_blocks_max(1000, 4),
        ["*-*", "-**", "---"],
    ]
    suite.add(
        "11_state",
        "large_then_tiny_then_large",
        pack_cases(mixed_large),
        expected=pack_expected([0, 0, 1, 0, 0]),
    )

    suite.add(
        "12_numeric",
        "gap_999_aligned_tie",
        pack_cases([["*" + "-" * 998 + "*"] + ["-" * 1000] * 999]),
        expected=pack_expected([1]),
    )
    suite.add(
        "12_numeric",
        "gap_999_diag_corner",
        pack_cases([["-" * 999 + "*"] + ["-" * 1000] * 998 + ["*" + "-" * 999]]),
        expected=pack_expected([0]),
    )
    suite.add(
        "12_numeric",
        "min_gaps_1_and_2",
        pack_cases([
            ["*-", "-*"],
            ["*--", "---", "*--"],
            ["*-*", "-**", "---"],
            ["*---*", "---**", "-----", "-----", "-----"],
        ]),
    )

    suite.add(
        "13_long_run",
        "n1000_wrap_c_full_passes",
        pack_cases([wrap_c_shape(1000, 1)]),
        expected=pack_expected([0]),
    )
    suite.add(
        "13_long_run",
        "n1000_wrap_c_wide_arms",
        pack_cases([wrap_c_shape(1000, 200)]),
        expected=pack_expected([0]),
    )

    suite.add(
        "14_extreme",
        "n1000_half_filled_wrap_c",
        pack_cases([build_c_blocks_max(1000, 2)]),
        expected=pack_expected([0]),
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n2\n*-\n-*\n3\n*-*\n*-*\n*-*",
        expected="Scenario #1: 0\nScenario #2: 1\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_spaces",
        "2\r\n\t3\t\r\n*-*\r\n*-*\r\n*-*\r\n\r\n\t2\t\r\n*-\r\n-*\r\n",
        expected="Scenario #1: 1\nScenario #2: 0\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "002\n003\n*-*\n-**\n---\n002\n-*\n*-\n",
        expected="Scenario #1: 0\nScenario #2: 0\n",
        raw=True,
    )

    suite.add(
        "16_recursion",
        "n1000_snake_sep_zero",
        pack_cases([build_snake_sep_max(1000)]),
        expected=pack_expected([0]),
    )
    suite.add(
        "16_recursion",
        "n1000_snake_full_tie",
        pack_cases([build_full_snake_tie_max(1000)]),
        expected=pack_expected([1]),
    )

    suite.add(
        "17_memory",
        "n1000_max_queue_wrap",
        pack_cases([build_c_blocks_max(1000, 3)]),
        expected=pack_expected([0]),
    )

    suite.skip(
        "18_precision",
        "The statement uses only integer grid coordinates, 4-way Manhattan steps, and 8-way Chebyshev steps with no floating point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "The solution indexes flat fixed-size arrays directly by integer row and column offsets and uses no hash table, dictionary, or key-based container.",
    )

    suite.add("20_heuristic_trap", "wrap_c_7x6_breaks_axis_check", pack_cases([build_padded_7x6()]))
    suite.add("20_heuristic_trap", "l_shape_breaks_per_point_and_axis", pack_cases([
        ["*----*", "-----*", "-----*", "--****", "--*---", "------"]
    ]))
    suite.add("20_heuristic_trap", "l_shape_breaks_global_min", pack_cases([
        ["*----*", "-----*", "-----*", "---***", "---*--", "------"]
    ]))
    suite.add("20_heuristic_trap", "global_diag_beats_aligned_tie", pack_cases([
        ["*-*", "-**", "---"],
        ["*---*-", "----*-", "--***-", "------", "------", "------"],
        ["*---*", "----*", "---**", "-----", "-----"],
        ["*--**-", "----*-", "---**-", "------", "------", "------"],
    ]))
    n1000_global_diag = [["-"] * 1000 for _ in range(1000)]
    n1000_global_diag[0][0] = "*"
    n1000_global_diag[0][999] = "*"
    for r in range(1, 500):
        n1000_global_diag[r][999] = "*"
    for c in range(499, 1000):
        n1000_global_diag[499][c] = "*"
    suite.add(
        "20_heuristic_trap",
        "n1000_global_diag_beats_far_aligned",
        pack_cases([["".join(row) for row in n1000_global_diag]]),
        expected=pack_expected([0]),
    )
    suite.add("20_heuristic_trap", "combined_traps", pack_cases([
        build_padded_7x6(),
        wrap_c_shape(12, 1),
        ["*---*", "----*", "--***", "--*--", "-----"],
        ["*-*", "-**", "---"],
        ["*--*", "*--*", "*--*", "*--*"],
    ]))

    suite.write()


if __name__ == "__main__":
    main()
