#!/usr/bin/env python3
from pathlib import Path
import random
import subprocess
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_TARGET = 1280504
MAX_OUTPUT_TARGET = 1276000

SAMPLE_INPUT = (
    "2\n"
    "8 8 19\n"
    "........\n"
    "2323..2.\n"
    "..23...2\n"
    ".3..33..\n"
    "2.321...\n"
    "....1.32\n"
    ".3...3..\n"
    "1...2..2\n"
    "6 6 6\n"
    "111.1.\n"
    "1.2121\n"
    "112.21\n"
    "..112.\n"
    "122111\n"
    "1..1..\n"
)

SAMPLE_SOL_1 = (
    "X.X.....\n"
    "2323X.2X\n"
    ".X23XX.2\n"
    "X3X.33.X\n"
    "2.321X.X\n"
    ".XX.1.32\n"
    ".3...3X.\n"
    "1X.X2XX2\n"
)

SAMPLE_SOL_2 = (
    "111.1X\n"
    "1X2121\n"
    "112X21\n"
    "..112X\n"
    "122111\n"
    "1XX1..\n"
)


def neighbor_coords(row, col, height, width):
    coords = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr = row + dr
            nc = col + dc
            if 0 <= nr < height and 0 <= nc < width:
                coords.append((nr, nc))
    return coords


def render_board_from_mines(mines, reveal_mask):
    height = len(mines)
    width = len(mines[0])
    mine_total = 0
    puzzle_rows = []
    solution_rows = []
    for row in range(height):
        p_row = []
        s_row = []
        for col in range(width):
            if mines[row][col]:
                mine_total += 1
                p_row.append(".")
                s_row.append("X")
            else:
                cnt = 0
                for nr, nc in neighbor_coords(row, col, height, width):
                    if mines[nr][nc]:
                        cnt += 1
                if cnt > 0 and reveal_mask[row][col]:
                    ch = str(cnt)
                    p_row.append(ch)
                    s_row.append(ch)
                else:
                    p_row.append(".")
                    s_row.append(".")
        puzzle_rows.append("".join(p_row))
        solution_rows.append("".join(s_row))
    return height, width, mine_total, puzzle_rows, solution_rows


def pack_cases(boards):
    in_parts = [str(len(boards))]
    out_parts = []
    for height, width, mine_total, p_rows, s_rows in boards:
        in_parts.append(f"{height} {width} {mine_total}")
        in_parts.extend(p_rows)
        if s_rows is None:
            out_parts.append("N")
        else:
            out_parts.append("Y")
            out_parts.extend(s_rows)
    return "\n".join(in_parts) + "\n", "\n".join(out_parts) + "\n"


def make_random_board(rng, height, width, density, reveal_prob):
    mines = [[1 if rng.random() < density else 0 for _ in range(width)] for _ in range(height)]
    total = sum(sum(row) for row in mines)
    if total == 0:
        mines[0][0] = 1
    elif total == height * width:
        mines[0][0] = 0
    reveal = [[rng.random() < reveal_prob for _ in range(width)] for _ in range(height)]
    return render_board_from_mines(mines, reveal)


def parse_input_tokens(inp_text):
    tokens = inp_text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    tests = []
    for _ in range(test_count):
        height = int(tokens[pos])
        width = int(tokens[pos + 1])
        mine_total = int(tokens[pos + 2])
        pos += 3
        raw_chars = []
        while len(raw_chars) < height * width:
            raw_chars.extend(tokens[pos])
            pos += 1
        assert len(raw_chars) == height * width
        grid = ["".join(raw_chars[r * width:(r + 1) * width]) for r in range(height)]
        tests.append((height, width, mine_total, grid))
    return tests


def verify_certificate(inp_text, out_text):
    tests = parse_input_tokens(inp_text)
    out_tokens = out_text.split()
    out_pos = 0
    total_score = 0
    perfect_count = 0
    yes_count = 0
    total_clues = 0
    total_violations = 0
    for idx, (height, width, mine_total, grid) in enumerate(tests):
        if out_pos >= len(out_tokens):
            raise AssertionError(f"case {idx}: missing output flag")
        flag_char = out_tokens[out_pos]
        out_pos += 1
        if flag_char == "N":
            continue
        if flag_char != "Y":
            raise AssertionError(f"case {idx}: expected Y or N, got {flag_char!r}")
        yes_count += 1
        if out_pos + height > len(out_tokens):
            raise AssertionError(f"case {idx}: truncated grid output")
        out_grid = out_tokens[out_pos:out_pos + height]
        out_pos += height
        placed_mines = 0
        for row in range(height):
            if len(out_grid[row]) != width:
                raise AssertionError(f"case {idx} row {row}: width mismatch")
            for col in range(width):
                orig = grid[row][col]
                got = out_grid[row][col]
                if orig == ".":
                    if got not in (".", "X"):
                        raise AssertionError(f"case {idx} ({row},{col}): invalid char {got!r}")
                    if got == "X":
                        placed_mines += 1
                elif got != orig:
                    raise AssertionError(f"case {idx} ({row},{col}): altered clue {orig!r} -> {got!r}")
        if placed_mines != mine_total:
            raise AssertionError(f"case {idx}: mine count {placed_mines} != {mine_total}")
        satisfied = 0
        violated = 0
        for row in range(height):
            for col in range(width):
                orig = grid[row][col]
                if orig != ".":
                    need = int(orig)
                    actual = 0
                    for nr, nc in neighbor_coords(row, col, height, width):
                        if out_grid[nr][nc] == "X":
                            actual += 1
                    if actual == need:
                        satisfied += 1
                    else:
                        violated += 1
        total_clues += satisfied + violated
        total_violations += violated
        if violated == 0:
            total_score += satisfied * 10
            perfect_count += 1
        else:
            total_score += max(0, satisfied - violated)
    if out_pos != len(out_tokens):
        raise AssertionError(f"trailing output tokens: {out_pos} != {len(out_tokens)}")
    return total_score, perfect_count, yes_count, len(tests), total_clues, total_violations


def oracle_solve_small(grid, mine_total):
    height = len(grid)
    width = len(grid[0])
    dots = []
    dot_map = {}
    clues = []
    for row in range(height):
        for col in range(width):
            ch = grid[row][col]
            if ch == ".":
                dot_map[(row, col)] = len(dots)
                dots.append((row, col))
            else:
                clues.append((row, col, int(ch)))
    if mine_total > len(dots):
        return None
    clue_nbrs = []
    for row, col, need in clues:
        nbrs = [dot_map[(nr, nc)] for nr, nc in neighbor_coords(row, col, height, width) if (nr, nc) in dot_map]
        clue_nbrs.append((need, nbrs))
    state = [-1] * len(dots)

    def dfs(mines_used):
        if mines_used > mine_total or mines_used + state.count(-1) < mine_total:
            return False
        forced = []
        changed = True
        while changed:
            changed = False
            for need, nbrs in clue_nbrs:
                placed = 0
                unk = []
                for idx in nbrs:
                    if state[idx] == 1:
                        placed += 1
                    elif state[idx] == -1:
                        unk.append(idx)
                if placed > need or placed + len(unk) < need:
                    for idx in forced:
                        state[idx] = -1
                    return False
                if unk and placed == need:
                    for idx in unk:
                        state[idx] = 0
                        forced.append(idx)
                    changed = True
                elif unk and placed + len(unk) == need:
                    for idx in unk:
                        state[idx] = 1
                        forced.append(idx)
                        mines_used += 1
                    changed = True
            if mines_used > mine_total or mines_used + state.count(-1) < mine_total:
                for idx in forced:
                    state[idx] = -1
                return False
        if -1 not in state:
            if mines_used == mine_total:
                return True
            for idx in forced:
                state[idx] = -1
            return False
        pick = state.index(-1)
        for val in (0, 1):
            state[pick] = val
            if dfs(mines_used + val):
                return True
            state[pick] = -1
        for idx in forced:
            state[idx] = -1
        return False

    if not dfs(0):
        return None
    rows = [list(line) for line in grid]
    for idx, (row, col) in enumerate(dots):
        if state[idx] == 1:
            rows[row][col] = "X"
    return ["".join(line) for line in rows]


def build_independent_oracle(inp_text):
    tests = parse_input_tokens(inp_text)
    out_parts = []
    for height, width, mine_total, grid in tests:
        solved = oracle_solve_small(grid, mine_total)
        if solved is None:
            out_parts.append("N")
        else:
            out_parts.append("Y")
            out_parts.extend(solved)
    return "\n".join(out_parts) + "\n"


def self_check():
    sample_out = "Y\n" + SAMPLE_SOL_1 + "Y\n" + SAMPLE_SOL_2
    score, perfect, yes_cnt, total, clues, vio = verify_certificate(SAMPLE_INPUT, sample_out)
    assert score == 480 and perfect == 2 and yes_cnt == 2 and total == 2 and vio == 0
    bad_mine = sample_out.replace("1XX1..", "1X.1..", 1)
    rejected = False
    try:
        verify_certificate(SAMPLE_INPUT, bad_mine)
    except AssertionError:
        rejected = True
    assert rejected
    bad_clue = sample_out.replace("2323X.2X", "3323X.2X", 1)
    rejected = False
    try:
        verify_certificate(SAMPLE_INPUT, bad_clue)
    except AssertionError:
        rejected = True
    assert rejected


def make_structured_board(kind, height, width):
    mines = [[0] * width for _ in range(height)]
    reveal = [[True] * width for _ in range(height)]
    if kind == "checker":
        for r in range(height):
            for c in range(width):
                mines[r][c] = (r + c) & 1
    elif kind == "rows":
        for r in range(height):
            for c in range(width):
                mines[r][c] = r & 1
    elif kind == "cols":
        for r in range(height):
            for c in range(width):
                mines[r][c] = c & 1
    elif kind == "border":
        for r in range(height):
            for c in range(width):
                if r == 0 or r == height - 1 or c == 0 or c == width - 1:
                    mines[r][c] = 1
    elif kind == "diag":
        for r in range(height):
            for c in range(width):
                if r == c or r + c == width - 1:
                    mines[r][c] = 1
    elif kind == "islands":
        for r in range(1, height - 1, 4):
            for c in range(1, width - 1, 4):
                mines[r][c] = 1
                if r + 1 < height:
                    reveal[r + 1][c] = True
    return render_board_from_mines(mines, reveal)


def make_corridor_board(height, width):
    mines = [[0] * width for _ in range(height)]
    reveal = [[False] * width for _ in range(height)]
    for r in range(height):
        if r % 2 == 0:
            for c in range(width):
                if (c % 3) == 0:
                    mines[r][c] = 1
        else:
            for c in range(width):
                if c % 2 == 1:
                    reveal[r][c] = True
    if sum(sum(row) for row in mines) == 0:
        mines[0][0] = 1
    return render_board_from_mines(mines, reveal)


def make_parity_trap_board():
    height = 7
    width = 11
    mines = [[0] * width for _ in range(height)]
    reveal = [[False] * width for _ in range(height)]
    mines[1][1] = 1
    mines[1][2] = 1
    reveal[1][0] = True
    reveal[2][1] = True
    reveal[2][2] = True
    mines[5][8] = 1
    mines[5][9] = 1
    reveal[5][7] = True
    reveal[4][8] = True
    reveal[4][9] = True
    reveal[3][5] = True
    mines[2][5] = 1
    mines[4][5] = 1
    mines[3][4] = 1
    return render_board_from_mines(mines, reveal)


def generate_suite():
    self_check()
    suite = Suite(
        "MSWP",
        build_independent_oracle,
        SCRIPT_DIR,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    sample_expected = "Y\n" + SAMPLE_SOL_1 + "Y\n" + SAMPLE_SOL_2
    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=sample_expected)

    tiny_boards = [
        render_board_from_mines([[1 if (r == 0 and c == 0) else 0 for c in range(5)] for r in range(5)], [[True] * 5 for _ in range(5)]),
        render_board_from_mines([[0 if (r == 2 and c == 2) else 1 for c in range(5)] for r in range(5)], [[True] * 5 for _ in range(5)]),
        render_board_from_mines([[1] * 5 for _ in range(5)], [[False] * 5 for _ in range(5)]),
        render_board_from_mines([[1 if (r == 2 and c == 2) else 0 for c in range(5)] for r in range(5)], [[r == 1 and c == 2 for c in range(5)] for r in range(5)]),
        render_board_from_mines([[1 if (r in (1, 3) and c in (1, 3)) else 0 for c in range(5)] for r in range(5)], [[True] * 5 for _ in range(5)]),
    ]
    tin_text, tout_text = pack_cases(tiny_boards)
    suite.add("02_tiny", "degenerate_5x5", tin_text, expected=tout_text)
    all_dots_5 = "1\n5 5 1\n.....\n.....\n.....\n.....\n.....\n"
    all_dots_5_out = "Y\nX....\n.....\n.....\n.....\n.....\n"
    suite.add("02_tiny", "zero_clues_n1", all_dots_5, expected=all_dots_5_out)

    b_one = render_board_from_mines([[1 if (r == 0 and c == 0) else 0 for c in range(50)] for r in range(50)], [[True] * 50 for _ in range(50)])
    b_max_m1 = render_board_from_mines([[0 if (r == 25 and c == 25) else 1 for c in range(50)] for r in range(50)], [[True] * 50 for _ in range(50)])
    b_all_dots = render_board_from_mines([[1] * 50 for _ in range(50)], [[False] * 50 for _ in range(50)])
    b_eight = render_board_from_mines([[1 if (abs(r - 2) <= 1 and abs(c - 2) <= 1 and not (r == 2 and c == 2)) else 0 for c in range(5)] for r in range(5)], [[True] * 5 for _ in range(5)])
    bin_t, bout_t = pack_cases([b_one, b_max_m1, b_all_dots, b_eight])
    suite.add("03_boundary", "extremes", bin_t, expected=bout_t)
    b_corners = render_board_from_mines(
        [[1 if (r in (0, 4) and c in (0, 4)) else 0 for c in range(5)] for r in range(5)],
        [[True] * 5 for _ in range(5)],
    )
    bc_in, bc_out = pack_cases([b_corners])
    suite.add("03_boundary", "corner_mines", bc_in, expected=bc_out)

    for label, kind, h, w in [
        ("checker_20", "checker", 20, 20),
        ("rows_20", "rows", 20, 20),
        ("cols_20", "cols", 20, 20),
        ("border_30", "border", 30, 30),
        ("diag_25", "diag", 25, 25),
        ("islands_40", "islands", 40, 40),
    ]:
        si, so = pack_cases([make_structured_board(kind, h, w)])
        suite.add("04_structured", label, si, expected=so)

    adv_121 = (
        "1\n5 6 4\n"
        "......\n"
        ".121..\n"
        "......\n"
        ".121..\n"
        "......\n"
    )
    adv_121_out = "Y\n.X.X..\n.121..\n......\n.121..\n.X.X..\n"
    suite.add("05_adversarial", "pattern_121", adv_121, expected=adv_121_out)

    adv_1221 = (
        "1\n5 6 2\n"
        "......\n"
        "1221..\n"
        "......\n"
        "......\n"
        "......\n"
    )
    adv_1221_out = "Y\n.XX...\n1221..\n......\n......\n......\n"
    suite.add("05_adversarial", "pattern_1221", adv_1221, expected=adv_1221_out)

    corr_in, corr_out = pack_cases([make_corridor_board(30, 30)])
    suite.add("05_adversarial", "corridor_30", corr_in, expected=corr_out)
    par_in, par_out = pack_cases([make_parity_trap_board()])
    suite.add("05_adversarial", "parity_trap", par_in, expected=par_out)

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        boards = []
        for _ in range(200):
            height = rng.randint(5, 11)
            width = rng.randint(5, 11)
            density = rng.uniform(0.10, 0.50)
            reveal_prob = rng.uniform(0.35, 0.85)
            boards.append(make_random_board(rng, height, width, density, reveal_prob))
        ri, ro = pack_cases(boards)
        suite.add("06_random", f"s{seed:02d}", ri, seed=seed, expected=ro)

    exh_boards = []
    for mask in range(1, 16):
        mines = [[0] * 5 for _ in range(5)]
        for bit in range(4):
            if (mask >> bit) & 1:
                mines[1 + (bit // 2)][1 + (bit % 2)] = 1
        reveal = [[True] * 5 for _ in range(5)]
        exh_boards.append(render_board_from_mines(mines, reveal))
    for count in range(1, 9):
        mines = [[0] * 5 for _ in range(5)]
        ring = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2), (3, 3)]
        for idx in range(count):
            mines[ring[idx][0]][ring[idx][1]] = 1
        reveal = [[True] * 5 for _ in range(5)]
        exh_boards.append(render_board_from_mines(mines, reveal))
    ei, eo = pack_cases(exh_boards)
    suite.add("07_exhaustive", "ring_and_2x2", ei, expected=eo)

    rng_max_in = random.Random(88001)
    max_in_boards = [make_random_board(rng_max_in, 50, 50, 0.22, 0.72) for _ in range(500)]
    mi_in, mi_out = pack_cases(max_in_boards)
    suite.add("08_max_input", "t500_50x50", mi_in, expected=mi_out)

    rng_max_out = random.Random(99002)
    max_out_boards = [make_random_board(rng_max_out, 50, 50, 0.20, 0.80) for _ in range(500)]
    mo_in, mo_out = pack_cases(max_out_boards)
    suite.add("09_max_output", "t500_50x50_y", mo_in, expected=mo_out)

    fmt_text = (
        "\n  2 \n\n"
        "  8\t8   19  \n"
        "  ........ \n"
        "2323..2.\n"
        "..23...2\n"
        ".3..33..\n"
        "2.321...\n"
        "....1.32\n"
        ".3...3..\n"
        "1...2..2\n\n"
        "6   6\t6\n"
        "111.1.\n"
        "1.2121\n"
        "112.21\n"
        "..112.\n"
        "122111\n"
        "1..1..\n\n"
    )
    suite.add("10_format", "blank_lines_and_tabs", fmt_text, expected=sample_expected, raw=True)

    state_boards = [
        render_board_from_mines([[1 if (r + c) % 3 == 0 else 0 for c in range(25)] for r in range(25)], [[True] * 25 for _ in range(25)]),
        render_board_from_mines([[1 if (r == 0 and c == 0) else 0 for c in range(5)] for r in range(5)], [[True] * 5 for _ in range(5)]),
        (5, 5, 25, ["1...." , ".....", ".....", ".....", "....."], None),
        render_board_from_mines([[1 if (r == 2 and c == 2) else 0 for c in range(5)] for r in range(5)], [[True] * 5 for _ in range(5)]),
        render_board_from_mines([[1 if (r + c) % 3 == 0 else 0 for c in range(25)] for r in range(25)], [[True] * 25 for _ in range(25)]),
    ]
    st_in, st_out = pack_cases(state_boards)
    suite.add("11_state", "mixed_and_impossible", st_in, expected=st_out)

    num_boards = [
        (5, 5, 25, ["1....", ".....", ".....", ".....", "....."], None),
        render_board_from_mines([[1] * 50 for _ in range(50)], [[False] * 50 for _ in range(50)]),
        render_board_from_mines([[0 if (r == 0 and c == 0) else 1 for c in range(50)] for r in range(50)], [[True] * 50 for _ in range(50)]),
        render_board_from_mines([[1 if (r == 49 and c == 49) else 0 for c in range(50)] for r in range(50)], [[True] * 50 for _ in range(50)]),
    ]
    ni, no = pack_cases(num_boards)
    suite.add("12_numeric", "mine_count_edges", ni, expected=no)

    rng_lr = random.Random(13001)
    lr_boards = [
        make_random_board(rng_lr, 50, 50, rng_lr.uniform(0.18, 0.28), rng_lr.uniform(0.45, 0.72))
        for _ in range(500)
    ]
    lr_in, lr_out = pack_cases(lr_boards)
    suite.add("13_long_run", "t500_mixed_50x50", lr_in, expected=lr_out)

    rng_ext = random.Random(14001)
    ext_boards = []
    for idx in range(500):
        if idx % 10 == 0:
            ext_boards.append(make_structured_board("checker", 50, 50))
        else:
            ext_boards.append(make_random_board(rng_ext, 50, 50, rng_ext.uniform(0.12, 0.42), rng_ext.uniform(0.35, 0.85)))
    ex_in, ex_out = pack_cases(ext_boards)
    suite.add("14_extreme", "combined_50x50_t500", ex_in, expected=ex_out)

    env_crlf = SAMPLE_INPUT.replace("\n", "\r\n")
    suite.add("15_envelope", "crlf", env_crlf, expected=sample_expected, raw=True)
    env_no_nl = (
        "0002\n"
        "008\t008\t0019 \n"
        "........ \n"
        "2323..2.\n"
        "..23...2\n"
        ".3..33..\n"
        "2.321...\n"
        "....1.32\n"
        ".3...3..\n"
        "1...2..2\n"
        "06 06 006\n"
        "111.1.\n"
        "1.2121\n"
        "112.21\n"
        "..112.\n"
        "122111\n"
        "1..1.."
    )
    suite.add("15_envelope", "no_eof_nl_leading_zeros", env_no_nl, expected=sample_expected, raw=True)

    rec_boards = [make_corridor_board(50, 50) for _ in range(10)]
    rec_in, rec_out = pack_cases(rec_boards)
    suite.add("16_recursion", "deep_corridor_50x50", rec_in, expected=rec_out)

    mem_boards = [make_structured_board("checker", 50, 50) for _ in range(50)]
    mem_in, mem_out = pack_cases(mem_boards)
    suite.add("17_memory", "dense_50x50_50", mem_in, expected=mem_out)

    suite.skip(
        "18_precision",
        "MSWP uses only exact integer mine counts from 1 to 8, grid dimensions, and integer scoring with no floating-point requirements in the problem statement.",
    )
    suite.skip(
        "19_collision",
        "MSWP operates on dense fixed rectangular grids up to 50x50 indexed directly by row and column with no hash containers or arbitrary keys in the specification.",
    )

    trap_global = (
        "1\n5 5 5\n"
        "11111\n"
        ".....\n"
        "11111\n"
        ".....\n"
        ".....\n"
    )
    trap_global_out = (
        "Y\n"
        "11111\n"
        "X..X.\n"
        "11111\n"
        "X.X.X\n"
        ".....\n"
    )
    trap_global_board = render_board_from_mines(
        [
            [0, 0, 0, 0, 0],
            [1, 0, 0, 1, 0],
            [0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0],
            [1, 0, 1, 0, 1],
        ],
        [[r in (0, 2) for _ in range(5)] for r in range(5)],
    )
    tg_in, tg_out = pack_cases([trap_global_board])
    suite.add("20_heuristic_trap", "global_count_trap", tg_in, expected=tg_out)
    suite.add("20_heuristic_trap", "coupled_parity_trap", par_in + " ", expected=par_out, raw=True)

    return suite.write()


def verify_dir(cmd):
    in_dir = SCRIPT_DIR / "in"
    exact_classes = {"01_sample", "02_tiny", "03_boundary", "04_structured", "07_exhaustive", "10_format", "11_state", "12_numeric", "15_envelope", "20_heuristic_trap"}
    total_score = 0
    total_perfect = 0
    total_tests = 0
    for inp_path in sorted(in_dir.glob("*.txt")):
        inp_text = inp_path.read_text(encoding="utf-8")
        res = subprocess.run(cmd, input=inp_text, capture_output=True, text=True, timeout=31)
        if res.returncode != 0:
            raise SystemExit(f"FAIL {inp_path.stem}: exit={res.returncode} stderr={res.stderr}")
        score, perfect, yes_cnt, count, clues, vio = verify_certificate(inp_text, res.stdout)
        total_score += score
        total_perfect += perfect
        total_tests += count
        cls = "_".join(inp_path.stem.split("_")[:2])
        if cls in exact_classes and inp_path.stem != "11_state_mixed_and_impossible" and inp_path.stem != "12_numeric_mine_count_edges":
            if vio != 0 or perfect != count:
                raise SystemExit(f"FAIL exactness on {inp_path.stem}: perfect={perfect}/{count} vio={vio}")
    print(f"verify-dir OK: perfect={total_perfect}/{total_tests} score={total_score}")


def verify_optimal(cmd):
    sample_path = SCRIPT_DIR / "in" / "01_sample_sample.txt"
    inp_text = sample_path.read_text(encoding="utf-8")
    res = subprocess.run(cmd, input=inp_text, capture_output=True, text=True, timeout=31)
    if res.returncode != 0:
        raise SystemExit(f"FAIL optimal sample exit={res.returncode}")
    score, perfect, yes_cnt, count, clues, vio = verify_certificate(inp_text, res.stdout)
    if score != 480 or perfect != 2 or vio != 0:
        raise SystemExit(f"FAIL optimal sample: score={score} perfect={perfect}/{count} vio={vio}")
    print(f"verify-optimal OK: sample={score}.{perfect:03d}")


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--verify-dir":
        verify_dir(sys.argv[2:])
    elif len(sys.argv) >= 3 and sys.argv[1] == "--verify-optimal":
        verify_optimal(sys.argv[2:])
    else:
        report = generate_suite()
        print(f"generated cases={report['case_count']} unique={report['unique_inputs']} seeds={report['random_seed_count']}")


if __name__ == "__main__":
    main()
