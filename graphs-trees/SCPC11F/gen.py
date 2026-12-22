#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """1 1 0
1 1
2 0 1
1 1
5 12 4
1 1 1 2 1 3 2 1 2 3 3 1 3 3 4 1 4 3 5 1 5 2 5 3
1 4 2 4 3 4 3 5
0
"""

SAMPLE_EXPECTED = """Draw
White wins by 3
Black wins by 1
"""

MAX_INPUT_TARGET = 400000
MAX_OUTPUT_TARGET = 40000


def validate_case(board_size, blacks, whites):
    assert 1 <= board_size <= 19, f"bad board_size {board_size}"
    assert len(blacks) >= 0 and len(whites) >= 0
    total = len(blacks) + len(whites)
    assert 1 <= total <= board_size * board_size, f"bad stone total {total}"
    seen = set()
    for row, col in blacks:
        assert 1 <= row <= board_size and 1 <= col <= board_size
        assert (row, col) not in seen
        seen.add((row, col))
    for row, col in whites:
        assert 1 <= row <= board_size and 1 <= col <= board_size
        assert (row, col) not in seen
        seen.add((row, col))


def format_case(board_size, blacks, whites):
    validate_case(board_size, blacks, whites)
    lines = [f"{board_size} {len(blacks)} {len(whites)}"]
    if blacks:
        lines.append(" ".join(f"{r} {c}" for r, c in blacks))
    if whites:
        lines.append(" ".join(f"{r} {c}" for r, c in whites))
    return "\n".join(lines) + "\n"


def format_suite(cases):
    return "".join(format_case(n, b, w) for n, b, w in cases) + "0\n"


def solve_board_dsu(board_size, blacks, whites):
    validate_case(board_size, blacks, whites)
    black_set = set(blacks)
    white_set = set(whites)
    parent = {}
    comp_size = {}
    comp_mask = {}
    for row in range(1, board_size + 1):
        for col in range(1, board_size + 1):
            point = (row, col)
            if point not in black_set and point not in white_set:
                parent[point] = point
                comp_size[point] = 1
                comp_mask[point] = 0

    def find_root(node):
        root = node
        while parent[root] != root:
            root = parent[root]
        while parent[node] != root:
            nxt = parent[node]
            parent[node] = root
            node = nxt
        return root

    def union_nodes(left, right):
        rl = find_root(left)
        rr = find_root(right)
        if rl == rr:
            return
        if comp_size[rl] < comp_size[rr]:
            rl, rr = rr, rl
        parent[rr] = rl
        comp_size[rl] += comp_size[rr]
        comp_mask[rl] |= comp_mask[rr]

    for point in parent:
        row, col = point
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr = row + dr
            nc = col + dc
            if 1 <= nr <= board_size and 1 <= nc <= board_size:
                neighbor = (nr, nc)
                if neighbor in black_set:
                    root = find_root(point)
                    comp_mask[root] |= 1
                elif neighbor in white_set:
                    root = find_root(point)
                    comp_mask[root] |= 2
                elif neighbor > point:
                    union_nodes(point, neighbor)

    black_score = 0
    white_score = 0
    for point, par in parent.items():
        if point == par:
            mask = comp_mask[point]
            if mask == 1:
                black_score += comp_size[point]
            elif mask == 2:
                white_score += comp_size[point]
    return black_score, white_score


def solve_board_dfs_crosscheck(board_size, blacks, whites):
    black_set = set(blacks)
    white_set = set(whites)
    seen = set()
    black_score = 0
    white_score = 0
    for row in range(1, board_size + 1):
        for col in range(1, board_size + 1):
            start = (row, col)
            if start in seen or start in black_set or start in white_set:
                continue
            stack = [start]
            seen.add(start)
            size = 0
            saw_black = False
            saw_white = False
            while stack:
                cr, cc = stack.pop()
                size += 1
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = cr + dr, cc + dc
                    if 1 <= nr <= board_size and 1 <= nc <= board_size:
                        nxt = (nr, nc)
                        if nxt in black_set:
                            saw_black = True
                        elif nxt in white_set:
                            saw_white = True
                        elif nxt not in seen:
                            seen.add(nxt)
                            stack.append(nxt)
            if saw_black and not saw_white:
                black_score += size
            elif saw_white and not saw_black:
                white_score += size
    return black_score, white_score


def format_winner(black_score, white_score):
    if white_score > black_score:
        return f"White wins by {white_score - black_score}"
    if black_score > white_score:
        return f"Black wins by {black_score - white_score}"
    return "Draw"


def oracle(text):
    tokens = text.split()
    idx = 0
    lines = []
    while idx < len(tokens):
        board_size = int(tokens[idx])
        idx += 1
        if board_size == 0:
            break
        black_count = int(tokens[idx])
        white_count = int(tokens[idx + 1])
        idx += 2
        blacks = []
        for _ in range(black_count):
            blacks.append((int(tokens[idx]), int(tokens[idx + 1])))
            idx += 2
        whites = []
        for _ in range(white_count):
            whites.append((int(tokens[idx]), int(tokens[idx + 1])))
            idx += 2
        bs, ws = solve_board_dsu(board_size, blacks, whites)
        lines.append(format_winner(bs, ws))
    return "\n".join(lines) + ("\n" if lines else "")


def random_board(rng, size=None, density=None, allow_empty_color=True):
    if size is None:
        size = rng.randint(1, 19)
    total_cells = size * size
    if density is None:
        stone_count = rng.randint(1, total_cells)
    else:
        stone_count = max(1, min(total_cells, int(round(total_cells * density))))
    all_cells = [(r, c) for r in range(1, size + 1) for c in range(1, size + 1)]
    chosen = rng.sample(all_cells, stone_count)
    if allow_empty_color and rng.random() < 0.15:
        if rng.random() < 0.5:
            return size, chosen, []
        return size, [], chosen
    split = rng.randint(0 if allow_empty_color else min(1, stone_count), stone_count)
    return size, chosen[:split], chosen[split:]


def make_checkerboard(size, leave_empty_parity=None):
    blacks = []
    whites = []
    for r in range(1, size + 1):
        for c in range(1, size + 1):
            if leave_empty_parity is not None and (r + c) % 2 == leave_empty_parity:
                continue
            if (r + c) % 2 == 0:
                blacks.append((r, c))
            else:
                whites.append((r, c))
    return size, blacks, whites


def make_eyes_board(size, color):
    stones = []
    for r in range(1, size + 1):
        for c in range(1, size + 1):
            if (r + c) % 2 == 0:
                stones.append((r, c))
    if color == "B":
        return size, stones, []
    return size, [], stones


def make_stripes(size, vertical=False, gap=2):
    blacks = []
    whites = []
    for r in range(1, size + 1):
        for c in range(1, size + 1):
            coord = c if vertical else r
            rem = coord % gap
            if rem == 0:
                if (coord // gap) % 2 == 0:
                    blacks.append((r, c))
                else:
                    whites.append((r, c))
    if not blacks and not whites:
        blacks.append((1, 1))
    return size, blacks, whites


def make_concentric(size):
    blacks = []
    whites = []
    for r in range(1, size + 1):
        for c in range(1, size + 1):
            ring = min(r - 1, c - 1, size - r, size - c)
            if ring % 2 == 0:
                if (ring // 2) % 2 == 0:
                    blacks.append((r, c))
                else:
                    whites.append((r, c))
    return size, blacks, whites


def make_diagonal_wall(size, color_main="B", extra_white=False):
    blacks = []
    whites = []
    for i in range(1, size + 1):
        if color_main == "B":
            blacks.append((i, i))
        else:
            whites.append((i, i))
    if extra_white:
        whites.append((1, size))
    return size, blacks, whites


def make_spiral_corridor(size, invert=False):
    walls = set()
    for r in range(2, size, 2):
        if (r // 2) % 2 == 1:
            for c in range(1, size):
                walls.add((r, c))
        else:
            for c in range(2, size + 1):
                walls.add((r, c))
    wall_list = sorted(walls)
    if not invert:
        return size, wall_list, []
    return size, [], wall_list


def make_single_opponent_ruin(size):
    blacks = [(1, 1), (1, 2), (2, 1)]
    whites = [(size, size)]
    return size, blacks, whites


def make_split_board(size, shift=0):
    mid = size // 2 + shift
    blacks = [(r, mid) for r in range(1, size + 1)]
    whites = [(r, mid + 1) for r in range(1, size + 1)]
    return size, blacks, whites


def make_exhaustive_n1_n2():
    cases_n1 = []
    for s in (1, 2):
        if s == 1:
            cases_n1.append((1, [(1, 1)], []))
        else:
            cases_n1.append((1, [], [(1, 1)]))
    cells = [(1, 1), (1, 2), (2, 1), (2, 2)]
    cases_n2 = []
    for code in range(1, 81):
        blacks = []
        whites = []
        val = code
        for r, c in cells:
            state = val % 3
            val //= 3
            if state == 1:
                blacks.append((r, c))
            elif state == 2:
                whites.append((r, c))
        cases_n2.append((2, blacks, whites))
    yield "n1_all", format_suite(cases_n1)
    yield "n2_all", format_suite(cases_n2)


def make_random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        mode = rng.random()
        if mode < 0.25:
            cases.append(random_board(rng, density=rng.uniform(0.01, 0.15)))
        elif mode < 0.65:
            cases.append(random_board(rng, density=rng.uniform(0.15, 0.65)))
        else:
            cases.append(random_board(rng, density=rng.uniform(0.65, 1.0)))
    return format_suite(cases)


def main():
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    suite = Suite(
        "SCPC11F",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_black", format_suite([(1, [(1, 1)], [])]))
    suite.add("02_tiny", "n1_white", format_suite([(1, [], [(1, 1)])]))
    suite.add("02_tiny", "n2_full_split", format_suite([
        (2, [(1, 1), (2, 2)], [(1, 2), (2, 1)]),
        (2, [(1, 1), (1, 2), (2, 1), (2, 2)], []),
        (2, [], [(1, 1), (1, 2), (2, 1), (2, 2)]),
        (2, [(1, 1)], []),
        (2, [(1, 1)], [(2, 2)]),
    ]))
    suite.add("02_tiny", "n3_eyes", format_suite([
        (3, [(1, 2), (2, 1)], [(2, 3), (3, 2)]),
        (3, [(1, 2), (2, 1), (2, 2)], []),
        (3, [], [(1, 2), (2, 1), (2, 2), (3, 2)]),
        (3, [(1, 1), (1, 3), (3, 1), (3, 3)], [(2, 2)]),
    ]))
    suite.add("02_tiny", "n4_mini_captures", format_suite([
        (4, [(1, 2), (2, 1)], [(3, 4), (4, 3)]),
        (4, [(2, 2), (2, 3), (3, 2), (3, 3)], []),
        (4, [], [(1, 1), (1, 4), (4, 1), (4, 4)]),
    ]))

    suite.add("03_boundary", "corners_and_edges", format_suite([
        (19, [(1, 1)], []),
        (19, [], [(1, 19)]),
        (19, [(19, 1)], []),
        (19, [], [(19, 19)]),
        (18, [(1, 1), (18, 18)], [(1, 18), (18, 1)]),
        (19, [(r, c) for r in range(1, 20) for c in range(1, 20) if (r, c) != (10, 10)], []),
        (19, [], [(r, c) for r in range(1, 20) for c in range(1, 20) if (r, c) != (1, 1)]),
        (19, [(1, 1)], [(r, c) for r in range(1, 20) for c in range(1, 20) if (r, c) != (1, 1)]),
    ]))
    suite.add("03_boundary", "only_black_and_only_white", format_suite([
        (1, [(1, 1)], []),
        (2, [(1, 1), (2, 2)], []),
        (5, [(3, 3)], []),
        (19, [(10, 10)], []),
        (1, [], [(1, 1)]),
        (2, [], [(1, 2), (2, 1)]),
        (5, [], [(1, 5)]),
        (19, [], [(10, 10)]),
    ]))
    suite.add("03_boundary", "all_n_values", format_suite([
        (n, [(1, 1)], [(n, n)] if n > 1 else []) for n in range(1, 20)
    ]))

    suite.add("04_structured", "checkerboards", format_suite([
        make_checkerboard(19),
        make_checkerboard(18),
        make_checkerboard(19, leave_empty_parity=0),
        make_checkerboard(19, leave_empty_parity=1),
        make_checkerboard(10, leave_empty_parity=0),
    ]))
    suite.add("04_structured", "stripes", format_suite([
        make_stripes(19, vertical=False, gap=2),
        make_stripes(19, vertical=True, gap=2),
        make_stripes(19, vertical=False, gap=3),
        make_stripes(19, vertical=True, gap=3),
        make_stripes(18, vertical=False, gap=4),
    ]))
    suite.add("04_structured", "concentric_rings", format_suite([
        make_concentric(19),
        make_concentric(18),
        make_concentric(11),
        make_concentric(5),
    ]))
    suite.add("04_structured", "split_and_diagonals", format_suite([
        make_split_board(19, shift=0),
        make_split_board(19, shift=1),
        make_split_board(18, shift=0),
        make_diagonal_wall(19, "B", False),
        make_diagonal_wall(19, "W", True),
    ]))

    suite.add("05_adversarial", "max_eyes_19", format_suite([
        make_eyes_board(19, "B"),
        make_eyes_board(19, "W"),
        make_eyes_board(18, "B"),
        make_eyes_board(18, "W"),
    ]))
    suite.add("05_adversarial", "single_ruin_and_nested", format_suite([
        make_single_opponent_ruin(19),
        (19, [(r, c) for r in range(1, 20) for c in (1, 19)] + [(r, c) for r in (1, 19) for c in range(2, 19)], [(10, 10)]),
        (19, [(r, c) for r in (1, 19) for c in range(1, 20)] + [(r, 1) for r in range(2, 19)] + [(r, 19) for r in range(2, 19)],
         [(r, c) for r in (5, 15) for c in range(5, 16)] + [(r, 5) for r in range(6, 15)] + [(r, 15) for r in range(6, 15)]),
        (19, [(r, c) for r in range(1, 20) for c in range(1, 20) if (r, c) not in ((1, 1), (19, 19))], [(19, 19)]),
    ]))
    suite.add("05_adversarial", "neutral_bridge", format_suite([
        (7, [(1, 2), (2, 1), (2, 2), (2, 3), (3, 2)], [(5, 6), (6, 5), (6, 6), (6, 7), (7, 6)]),
        (7, [(1, 2), (2, 1), (2, 2), (2, 3), (3, 2), (4, 4)], [(5, 6), (6, 5), (6, 6), (6, 7), (7, 6)]),
    ]))
    suite.add("05_adversarial", "all_empty_except_edge", format_suite([
        (19, [(1, 10)], []),
        (19, [], [(10, 1)]),
        (19, [(19, 10)], []),
        (19, [], [(10, 19)]),
    ]))
    suite.add("05_adversarial", "full_board_19_both", format_suite([
        (19, [(r, c) for r in range(1, 20) for c in range(1, 20)], []),
        (19, [], [(r, c) for r in range(1, 20) for c in range(1, 20)]),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_n1_n2)

    rng_max = random.Random(9001001)
    max_input_cases = []
    current_bytes = 2
    while True:
        candidate = random_board(rng_max, size=19, density=1.0, allow_empty_color=False)
        piece = format_case(*candidate)
        if current_bytes + len(piece) > MAX_INPUT_TARGET:
            break
        max_input_cases.append(candidate)
        current_bytes += len(piece)
    assert current_bytes * 10 >= MAX_INPUT_TARGET * 9
    suite.add("08_max_input", "full_19_pack", format_suite(max_input_cases))

    max_output_cases = []
    current_out = 0
    step_idx = 0
    while True:
        r = (step_idx // 19) % 19 + 1
        c = step_idx % 19 + 1
        if step_idx % 2 == 0:
            candidate = (19, [(r, c)], [])
            expected_line_len = len("Black wins by 360\n")
        else:
            candidate = (19, [], [(r, c)])
            expected_line_len = len("White wins by 360\n")
        if current_out + expected_line_len > MAX_OUTPUT_TARGET:
            break
        max_output_cases.append(candidate)
        current_out += expected_line_len
        step_idx += 1
    assert current_out * 10 >= MAX_OUTPUT_TARGET * 9
    suite.add("09_max_output", "max_score_lines", format_suite(max_output_cases))

    format_text = (
        "\n"
        "  1   1   0  \n"
        "  1   1\n\n"
        "2  0  1\n"
        "\n"
        "1  1\n\n"
        "   5 12   4\n"
        "1 1  1 2 1 3 2 1 2 3 3 1 3 3 4 1 4 3 5 1 5 2 5 3\n"
        "1 4 2 4 3 4   3 5   \n\n"
        "0\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", format_text, raw=True)

    state_cases = []
    for rep in range(15):
        state_cases.append((19, [(1, 1)], []))
        state_cases.append((19, [], [(19, 19)]))
        state_cases.append(make_checkerboard(19))
        state_cases.append((1, [(1, 1)], []))
        state_cases.append((1, [], [(1, 1)]))
        state_cases.append(make_single_opponent_ruin(19))
        if rep % 2 == 0:
            state_cases.append((5, [(1, 1), (1, 2), (2, 1)], [(5, 5), (5, 4), (4, 5)]))
    suite.add("11_state", "repeated_alternating", format_suite(state_cases))

    suite.add("12_numeric", "score_extremes", format_suite([
        (19, [(1, 1)], []),
        (19, [], [(1, 1)]),
        (19, [(1, 1), (1, 2)], []),
        (19, [], [(1, 1), (1, 2)]),
        (19, [(1, 1)], [(19, 19)]),
        (19, [(r, c) for r in range(1, 20) for c in range(1, 20) if (r, c) != (2, 2)], []),
        (19, [], [(r, c) for r in range(1, 20) for c in range(1, 20) if (r, c) != (2, 2)]),
        make_split_board(19, shift=0),
        make_split_board(18, shift=0),
        (19, [(1, 2), (2, 1)], [(19, 18), (18, 19)]),
        (19, [(1, 2), (2, 1)], [(19, 18), (18, 19), (18, 18)]),
    ]))

    rng_long = random.Random(777777)
    long_cases = [random_board(rng_long, size=19, density=rng_long.uniform(0.3, 1.0)) for _ in range(200)]
    suite.add("13_long_run", "two_hundred_full_19", format_suite(long_cases))

    suite.add("14_extreme", "combined_19_maxima", format_suite([
        make_checkerboard(19),
        make_eyes_board(19, "B"),
        make_eyes_board(19, "W"),
        make_spiral_corridor(19, invert=False),
        make_spiral_corridor(19, invert=True),
        (19, [(1, 1)], []),
        (19, [], [(19, 19)]),
        (19, [(r, c) for r in range(1, 20) for c in range(1, 20) if (r, c) != (10, 10)], []),
        (19, [(r, c) for r in range(1, 20) for c in range(1, 20) if (r, c) not in ((1, 1), (19, 19))], [(19, 19)]),
    ]))

    envelope_text = (
        "01\t01\t00\r\n"
        "01 01   \r\n"
        "002\t00\t001\r\n"
        "001\t002  \r\n"
        "005 012 004\r\n"
        "01 01 01 02 01 03 02 01 02 03 03 01 03 03 04 01 04 03 05 01 05 02 05 03\t\r\n"
        "01 04 02 04 03 04 03 05\r\n"
        "00"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eol", envelope_text, raw=True)

    suite.add("16_recursion", "spiral_corridors", format_suite([
        make_spiral_corridor(19, invert=False),
        make_spiral_corridor(19, invert=True),
        make_spiral_corridor(17, invert=False),
        make_spiral_corridor(18, invert=True),
    ]))

    suite.skip("17_memory", "Grid size n is capped at 19 (361 lattice points), so per-case storage is constant.")
    suite.skip("18_precision", "All scores and differences are exact integers from 0 to 360 with no floating point.")
    suite.skip("19_collision", "Board cells map directly to flat array indices 0..360 without hashing or keys.")

    diag_trap = [(i, i) for i in range(1, 20)]
    trap_cases = [
        (19, diag_trap, [(1, 19)]),
        (19, [(1, 2), (2, 1)], []),
        (19, [(r, 1) for r in range(1, 20) if r != 10] + [(10, 2)], [(10, 19)]),
        (5, [(1, 2), (2, 1), (2, 2), (2, 3), (1, 3), (3, 1), (3, 2), (3, 3)], [(5, 5)]),
        (6, [(1, 2), (2, 1), (3, 3), (3, 4), (4, 3), (4, 4)], [(6, 5), (5, 6)]),
        (19, [(r, c) for r in range(1, 11) for c in (1, 19)] + [(10, c) for c in range(2, 19)], [(5, 10)]),
    ]
    suite.add("20_heuristic_trap", "connectivity_border_majority", format_suite(trap_cases))
    suite.add("20_heuristic_trap", "neutral_neighbor_isolation", format_suite([
        (5, [(1, 2), (2, 1), (2, 2), (3, 2), (3, 3), (4, 3)], [(4, 5), (5, 4)]),
        (8, [(1, 3), (2, 3), (3, 1), (3, 2), (3, 3)], [(1, 6), (2, 6), (3, 6), (3, 7), (3, 8)]),
    ]))
    suite.add("10_format", "omitted_lines_adjacent", format_suite([
        (3, [(1, 1)], []),
        (3, [], [(3, 3)]),
        (3, [(2, 2)], []),
        (3, [], [(1, 3)]),
    ]))

    for check_case in (
        (1, [(1, 1)], []),
        (2, [], [(1, 1)]),
        (5, [(1, 1), (1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 3), (4, 1), (4, 3), (5, 1), (5, 2), (5, 3)], [(1, 4), (2, 4), (3, 4), (3, 5)]),
        *trap_cases,
        make_spiral_corridor(19, invert=False),
        make_eyes_board(19, "B"),
        make_checkerboard(19, leave_empty_parity=0),
    ):
        assert solve_board_dsu(*check_case) == solve_board_dfs_crosscheck(*check_case)
    rng_cross = random.Random(123456)
    for _ in range(100):
        cb = random_board(rng_cross)
        assert solve_board_dsu(*cb) == solve_board_dfs_crosscheck(*cb)

    report = suite.write()
    assert report["suite_level"] == 2
    assert report["random_seed_count"] >= 32
    assert report["case_count"] >= 60
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
