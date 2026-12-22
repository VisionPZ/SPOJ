#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

BOARD_SIDE = 8
MAX_INPUT_BYTES = 115
MAX_OUTPUT_BYTES = 3
INF = 10**6


def parse_case(text: str):
    tokens = text.split()
    board_chars = []
    token_idx = 0
    while len(board_chars) < BOARD_SIDE * BOARD_SIDE and token_idx < len(tokens):
        for ch in tokens[token_idx]:
            board_chars.append(ch)
            if len(board_chars) == BOARD_SIDE * BOARD_SIDE:
                break
        token_idx += 1
    assert len(board_chars) == BOARD_SIDE * BOARD_SIDE
    grid = [
        board_chars[row * BOARD_SIDE : (row + 1) * BOARD_SIDE]
        for row in range(BOARD_SIDE)
    ]
    start = None
    goal = None
    for row in range(BOARD_SIDE):
        for col in range(BOARD_SIDE):
            ch = grid[row][col]
            assert ch in {".", "#", "$", "?"}
            if ch == "$":
                assert start is None
                start = (row, col)
            elif ch == "?":
                assert goal is None
                goal = (row, col)
    assert start is not None and goal is not None
    candidate_count = int(tokens[token_idx])
    token_idx += 1
    assert 0 <= candidate_count <= 10
    candidates = []
    for _ in range(candidate_count):
        row = int(tokens[token_idx])
        col = int(tokens[token_idx + 1])
        token_idx += 2
        assert 0 <= row < BOARD_SIDE and 0 <= col < BOARD_SIDE
        candidates.append((row, col))
    return grid, start, goal, candidates


def bellman_ford_distance(grid, start, goal):
    edges = []
    for row in range(BOARD_SIDE):
        for col in range(BOARD_SIDE):
            if grid[row][col] == "#":
                continue
            src = row * BOARD_SIDE + col
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr = row + dr
                nc = col + dc
                if 0 <= nr < BOARD_SIDE and 0 <= nc < BOARD_SIDE and grid[nr][nc] != "#":
                    edges.append((src, nr * BOARD_SIDE + nc))
    dist = [INF] * (BOARD_SIDE * BOARD_SIDE)
    dist[start[0] * BOARD_SIDE + start[1]] = 0
    for _ in range(BOARD_SIDE * BOARD_SIDE - 1):
        changed = False
        for src, dst in edges:
            cand = dist[src] + 1
            if cand < dist[dst]:
                dist[dst] = cand
                changed = True
        if not changed:
            break
    answer = dist[goal[0] * BOARD_SIDE + goal[1]]
    return -1 if answer >= INF else answer


def oracle(text: str) -> str:
    grid, start, goal, candidates = parse_case(text)
    base = bellman_ford_distance(grid, start, goal)
    assert base >= 0, f"no initial path in:\n{text}"
    best = base
    for row, col in candidates:
        if grid[row][col] != ".":
            continue
        grid[row][col] = "#"
        dist = bellman_ford_distance(grid, start, goal)
        grid[row][col] = "."
        if dist >= 0 and dist > best:
            best = dist
    return f"{best}\n"


def format_case(rows, candidates, eol="\n", trailing_eol=True, sep=" "):
    lines = ["".join(row) for row in rows]
    lines.append(str(len(candidates)))
    for row, col in candidates:
        lines.append(f"{row}{sep}{col}")
    body = eol.join(lines)
    return body + eol if trailing_eol else body


def verify_legal(rows, candidates):
    assert len(rows) == BOARD_SIDE and all(len(r) == BOARD_SIDE for r in rows)
    grid = [list(r) for r in rows]
    starts = [(r, c) for r in range(8) for c in range(8) if grid[r][c] == "$"]
    goals = [(r, c) for r in range(8) for c in range(8) if grid[r][c] == "?"]
    assert len(starts) == 1 and len(goals) == 1
    assert 0 <= len(candidates) <= 10
    start, goal = starts[0], goals[0]
    assert bellman_ford_distance(grid, start, goal) >= 0
    for r, c in candidates:
        assert 0 <= r < 8 and 0 <= c < 8
        assert grid[r][c] == ".", f"candidate ({r},{c}) is {grid[r][c]}"
        grid[r][c] = "#"
        assert bellman_ford_distance(grid, start, goal) >= 0, f"blocking ({r},{c}) disconnects"
        grid[r][c] = "."


def make_open_grid(start, goal):
    grid = [["." for _ in range(8)] for _ in range(8)]
    grid[start[0]][start[1]] = "$"
    grid[goal[0]][goal[1]] = "?"
    return grid


def make_wall_grid(start, goal, bombs):
    grid = make_open_grid(start, goal)
    for r, c in bombs:
        grid[r][c] = "#"
    return grid


def make_snake_grid():
    grid = [
        list("$......."),
        list("#######."),
        list("........"),
        list(".#######"),
        list("........"),
        list("#######."),
        list("........"),
        list("?#######"),
    ]
    return grid


def make_spiral_grid(open_shortcut=False):
    grid = [["#" for _ in range(8)] for _ in range(8)]
    path = (
        [(0, c) for c in range(8)]
        + [(r, 7) for r in range(1, 8)]
        + [(7, c) for c in range(6, -1, -1)]
        + [(r, 0) for r in range(6, 1, -1)]
        + [(2, c) for c in range(1, 6)]
        + [(r, 5) for r in range(3, 6)]
        + [(5, c) for c in range(4, 1, -1)]
        + [(4, 2)]
    )
    for r, c in path:
        grid[r][c] = "."
    grid[path[0][0]][path[0][1]] = "$"
    grid[path[-1][0]][path[-1][1]] = "?"
    if open_shortcut:
        grid[1][0] = "."
    return grid


def make_multi_bypass_grid(increasing=True):
    grid = [["#" for _ in range(8)] for _ in range(8)]
    grid[0] = list("$.......")
    grid[1] = list(".##.#.#.")
    grid[2] = list("....#.#.")
    grid[3] = list("#.#.#.#.")
    grid[4] = list("#.#...#.")
    grid[5] = list("#.#####.")
    grid[6] = list("#.......")
    grid[7] = list("#######?")
    if not increasing:
        grid[6][7] = "."
    return grid


def make_random_board(rng: random.Random, trials: int):
    best_case = None
    best_score = -1
    for _ in range(trials):
        density = rng.choice((0.0, 0.15, 0.30, 0.42, 0.55))
        grid = [["#" if rng.random() < density else "." for _ in range(8)] for _ in range(8)]
        start = (rng.randrange(8), rng.randrange(8))
        goal = (rng.randrange(8), rng.randrange(8))
        while goal == start:
            goal = (rng.randrange(8), rng.randrange(8))
        grid[start[0]][start[1]] = "$"
        grid[goal[0]][goal[1]] = "?"
        base = bellman_ford_distance(grid, start, goal)
        if base < 0:
            continue
        empties = [(r, c) for r in range(8) for c in range(8) if grid[r][c] == "."]
        non_cutting = []
        rng.shuffle(empties)
        for r, c in empties:
            grid[r][c] = "#"
            d = bellman_ford_distance(grid, start, goal)
            grid[r][c] = "."
            if d >= 0:
                non_cutting.append((r, c, d))
            if len(non_cutting) >= 16:
                break
        if not non_cutting:
            cand_count = 0
        else:
            cand_count = rng.randint(0, min(10, len(non_cutting)))
        chosen = non_cutting[:cand_count]
        candidates = [(r, c) for r, c, _ in chosen]
        max_d = max((d for _, _, d in chosen), default=base)
        detour = max_d - base
        score = detour * 10 + cand_count
        if score > best_score:
            best_score = score
            best_case = (["".join(row) for row in grid], candidates)
        if detour >= 4 and rng.random() < 0.35:
            break
    assert best_case is not None
    return best_case


def check_oracle_constants():
    sample_text = (
        "$......?\n"
        "########\n"
        "########\n"
        "########\n"
        "########\n"
        "########\n"
        "########\n"
        "#######.\n"
        "1\n"
        "7 7\n"
    )
    assert oracle(sample_text) == "7\n"
    open_text = format_case(make_open_grid((0, 0), (7, 7)), [])
    assert oracle(open_text) == "14\n"
    snake_text = format_case(make_snake_grid(), [])
    assert oracle(snake_text) == "35\n"
    spiral_detour = format_case(make_spiral_grid(open_shortcut=True), [(1, 0)])
    assert oracle(spiral_detour) == "38\n"


def add_verified(suite: Suite, cls: str, label: str, rows, candidates, **kwargs):
    verify_legal(rows, candidates)
    suite.add(cls, label, format_case(rows, candidates), **kwargs)


def build_suite() -> Suite:
    check_oracle_constants()
    suite = Suite(
        "PUCMM335",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_rows = [
        "$......?",
        "########",
        "########",
        "########",
        "########",
        "########",
        "########",
        "#######.",
    ]
    suite.sample(format_case(sample_rows, [(7, 7)]))

    tiny_h = [["#" for _ in range(8)] for _ in range(8)]
    tiny_h[0][0], tiny_h[0][1] = "$", "?"
    add_verified(suite, "02_tiny", "adjacent_horiz_n0", tiny_h, [])

    tiny_v = [["#" for _ in range(8)] for _ in range(8)]
    tiny_v[3][4], tiny_v[4][4] = "$", "?"
    add_verified(suite, "02_tiny", "adjacent_vert_n0", tiny_v, [])

    tiny_unused = [["#" for _ in range(8)] for _ in range(8)]
    tiny_unused[7][6], tiny_unused[7][7], tiny_unused[0][0] = "$", "?", "."
    add_verified(suite, "02_tiny", "adjacent_unused_dot", tiny_unused, [(0, 0)])

    add_verified(suite, "02_tiny", "empty_open_n0", make_open_grid((0, 0), (7, 7)), [])

    add_verified(
        suite,
        "03_boundary",
        "corners_diag_n10",
        make_open_grid((0, 0), (7, 7)),
        [(0, 1), (1, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (6, 7), (7, 6)],
    )
    add_verified(
        suite,
        "03_boundary",
        "opposite_corners_rev",
        make_open_grid((7, 7), (0, 0)),
        [(0, 1), (1, 0), (1, 2), (2, 1), (3, 4), (4, 3), (5, 6), (6, 5), (6, 7), (7, 6)],
    )
    add_verified(
        suite,
        "03_boundary",
        "top_right_bottom_left",
        make_open_grid((0, 7), (7, 0)),
        [(0, 0), (0, 6), (1, 7), (2, 5), (3, 4), (4, 3), (5, 2), (6, 0), (7, 1), (7, 7)],
    )
    add_verified(
        suite,
        "03_boundary",
        "bottom_left_top_right",
        make_open_grid((7, 0), (0, 7)),
        [(0, 0), (0, 6), (1, 7), (2, 6), (3, 5), (4, 4), (5, 3), (6, 1), (7, 1), (7, 7)],
    )
    add_verified(suite, "03_boundary", "n_zero_snake", make_snake_grid(), [])
    detour_one = make_wall_grid(
        (0, 0),
        (0, 2),
        [(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (0, 3), (1, 3), (2, 3), (3, 3)],
    )
    add_verified(suite, "03_boundary", "n_one_detour", detour_one, [(0, 1)])
    border_rows = [
        "$......?",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        "........",
    ]
    add_verified(
        suite,
        "03_boundary",
        "border_candidates_n10",
        border_rows,
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (7, 0), (7, 3), (7, 4), (7, 7)],
    )

    add_verified(
        suite,
        "04_structured",
        "sorted_candidates",
        make_open_grid((2, 2), (5, 5)),
        [(0, 0), (0, 7), (2, 3), (2, 4), (3, 2), (3, 3), (4, 4), (4, 5), (5, 4), (7, 7)],
    )
    add_verified(
        suite,
        "04_structured",
        "reverse_candidates",
        make_open_grid((2, 2), (5, 5)),
        [(7, 7), (5, 4), (4, 5), (4, 4), (3, 3), (3, 2), (2, 4), (2, 3), (0, 7), (0, 0)],
    )
    dup_grid = make_wall_grid(
        (0, 0),
        (0, 2),
        [(1, 1), (2, 1), (3, 1), (4, 1)],
    )
    add_verified(suite, "04_structured", "duplicate_candidates", dup_grid, [(0, 1)] * 10)
    mix_dup_grid = make_wall_grid((0, 0), (0, 4), [(1, 2), (2, 2), (3, 2)])
    add_verified(
        suite,
        "04_structured",
        "mixed_duplicates",
        mix_dup_grid,
        [(0, 1), (0, 2), (0, 3), (1, 0), (1, 4)] * 2,
    )
    parallel_eq = [
        "$......?",
        ".######.",
        "........",
        "########",
        "########",
        "########",
        "########",
        "########",
    ]
    add_verified(
        suite,
        "04_structured",
        "two_parallel_equal",
        parallel_eq,
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5)],
    )
    asym_rows = [
        "$......?",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        "........",
    ]
    add_verified(
        suite,
        "04_structured",
        "asymmetric_corridors",
        asym_rows,
        [(0, 4), (7, 0), (7, 1), (7, 2), (7, 5), (7, 6)],
    )
    striped_rows = [
        "$.......",
        ".####.#.",
        "........",
        ".#.##.#.",
        "........",
        ".####.#.",
        "........",
        ".#.##..?",
    ]
    add_verified(
        suite,
        "04_structured",
        "striped_walls",
        striped_rows,
        [(0, 5), (2, 2), (2, 5), (4, 2), (4, 5), (6, 2), (6, 5), (6, 6), (6, 7), (7, 6)],
    )

    adv_first = [
        "$.......",
        ".#####..",
        "........",
        ".#####..",
        "........",
        ".#####..",
        "........",
        "#######?",
    ]
    add_verified(
        suite,
        "05_adversarial",
        "best_candidate_first",
        adv_first,
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (2, 3), (2, 4), (4, 2), (6, 5)],
    )
    adv_last = make_spiral_grid(open_shortcut=True)
    add_verified(
        suite,
        "05_adversarial",
        "spiral_shortcut_last",
        adv_last,
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 7), (2, 7), (1, 0)],
    )
    adv_mid = make_spiral_grid(open_shortcut=True)
    add_verified(
        suite,
        "05_adversarial",
        "spiral_shortcut_mid",
        adv_mid,
        [(0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (0, 5), (0, 6), (0, 7), (1, 7), (2, 7)],
    )
    open_mid = make_open_grid((0, 0), (7, 7))
    add_verified(
        suite,
        "05_adversarial",
        "many_shortest_paths",
        open_mid,
        [(0, 3), (1, 2), (2, 1), (2, 4), (3, 3), (4, 2), (4, 5), (5, 4), (6, 3), (7, 4)],
    )
    choke_rows = [
        "$..#...?",
        ".#...#..",
        ".###.#..",
        ".....#..",
        ".#####..",
        "........",
        "########",
        "########",
    ]
    add_verified(
        suite,
        "05_adversarial",
        "narrow_choke_decoy",
        choke_rows,
        [(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (1, 6), (1, 7), (3, 0), (5, 3), (5, 4)],
    )
    multi_bp = make_multi_bypass_grid(increasing=True)
    add_verified(
        suite,
        "05_adversarial",
        "multi_bypass_grid",
        multi_bp,
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (2, 0), (2, 1), (2, 2)],
    )

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        rows, candidates = make_random_board(rng, 200)
        verify_legal(rows, candidates)
        suite.add("06_random", f"s{seed:02d}", format_case(rows, candidates), seed=seed)

    for mask in range(16):
        grid = [["#" for _ in range(8)] for _ in range(8)]
        grid[0][0] = "$"
        grid[0][2] = "?"
        cells = [(0, 1), (1, 0), (1, 1), (1, 2)]
        for bit, (r, c) in enumerate(cells):
            if (mask >> bit) & 1:
                grid[r][c] = "."
        if bellman_ford_distance(grid, (0, 0), (0, 2)) < 0:
            continue
        valid_single = []
        for r, c in cells:
            if grid[r][c] == ".":
                grid[r][c] = "#"
                if bellman_ford_distance(grid, (0, 0), (0, 2)) >= 0:
                    valid_single.append((r, c))
                grid[r][c] = "."
        add_verified(suite, "07_exhaustive", f"m{mask:02d}_n0", grid, [])
        if valid_single:
            add_verified(suite, "07_exhaustive", f"m{mask:02d}_all", grid, valid_single)

    max_in_rows = make_open_grid((0, 0), (7, 7))
    max_in_cands = [(0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2), (7, 2), (7, 3), (7, 4)]
    add_verified(suite, "08_max_input", "max_n10_lf", max_in_rows, max_in_cands)
    verify_legal(max_in_rows, max_in_cands)
    suite.add(
        "08_max_input",
        "max_n10_crlf",
        format_case(max_in_rows, max_in_cands, eol="\r\n", trailing_eol=True),
        raw=True,
    )

    alt_snake = [list(reversed(row)) for row in make_snake_grid()]
    add_verified(suite, "09_max_output", "snake_35_n0", alt_snake, [])
    add_verified(
        suite,
        "09_max_output",
        "spiral_38_detour",
        make_spiral_grid(open_shortcut=True),
        [(1, 0)],
    )

    blank_rows = sample_rows
    blank_text = (
        "\n\n".join(blank_rows)
        + "\n\n1\n\n7 7\n\n"
    )
    suite.add("10_format", "blank_lines_between", blank_text, raw=True)

    spaced_lines = ["  " + row + "  " for row in sample_rows]
    spaced_lines.append("  1  ")
    spaced_lines.append("  7   7  ")
    suite.add("10_format", "leading_trailing_spaces", "\n".join(spaced_lines) + "\n", raw=True)

    suite.add(
        "10_format",
        "crlf_sample",
        format_case(sample_rows, [(7, 7)], eol="\r\n", trailing_eol=True),
        raw=True,
    )

    unblock_rows = [
        "$..#...?",
        ".#...#..",
        ".#.#.#..",
        "...#....",
        "........",
        "########",
        "########",
        "########",
    ]
    add_verified(
        suite,
        "11_state",
        "forget_unblock_trap",
        unblock_rows,
        [(0, 1), (1, 0), (0, 2), (2, 0), (3, 0), (3, 1), (3, 2), (2, 2), (1, 2), (1, 3)],
    )
    chain_rows = [
        list("$......."),
        list("........"),
        list("........"),
        list("#######."),
        list("#######."),
        list("#######."),
        list("#######."),
        list("#######?"),
    ]
    add_verified(
        suite,
        "11_state",
        "repeated_restore_chain",
        chain_rows,
        [(0, 1), (1, 1), (0, 2), (1, 2), (0, 3), (1, 3), (0, 4), (1, 4), (0, 5), (1, 5)],
    )

    coord_ext = make_open_grid((0, 1), (7, 6))
    add_verified(
        suite,
        "12_numeric",
        "coord_zero_seven",
        coord_ext,
        [(0, 0), (0, 7), (7, 0), (7, 7)],
    )
    jump_rows = make_spiral_grid(open_shortcut=True)
    jump_rows[3][2] = "."
    add_verified(
        suite,
        "12_numeric",
        "big_detour_jump",
        jump_rows,
        [(1, 0), (3, 2)],
    )

    long_rows = make_open_grid((0, 0), (7, 7))
    add_verified(
        suite,
        "13_long_run",
        "all_ten_on_shortest_path",
        long_rows,
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 7), (2, 7), (3, 7)],
    )
    long_rows2 = [
        "$.......",
        ".#.#.#..",
        "........",
        ".#.#.#..",
        "........",
        ".#.#.#..",
        "........",
        ".#.#.#.?",
    ]
    add_verified(
        suite,
        "13_long_run",
        "slotted_grid_n10",
        long_rows2,
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (2, 1), (2, 3), (2, 5), (4, 5)],
    )

    ext_rows = make_spiral_grid(open_shortcut=True)
    add_verified(
        suite,
        "14_extreme",
        "max_n10_spiral_38",
        ext_rows,
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 7), (1, 0), (3, 7)],
    )
    ext_rows2 = make_spiral_grid(open_shortcut=True)
    add_verified(
        suite,
        "14_extreme",
        "max_n10_spiral_alt",
        ext_rows2,
        [(1, 0), (7, 7), (7, 6), (7, 5), (7, 4), (7, 3), (7, 2), (7, 1), (7, 0), (6, 0)],
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        format_case(sample_rows, [(7, 7)], trailing_eol=False),
        raw=True,
    )
    lz_rows = make_spiral_grid(open_shortcut=True)
    lz_text = "\n".join("".join(r) for r in lz_rows) + "\n02\n01 00\n00 01\n"
    suite.add("15_envelope", "leading_zeros", lz_text, raw=True)

    tab_rows = make_open_grid((0, 0), (7, 7))
    tab_cands = [(0, 1), (1, 0), (2, 3)]
    tab_text = (
        "\n".join("".join(r) + " \t" for r in tab_rows)
        + "\n3\t \n"
        + "\n".join(f"{r}\t{c} " for r, c in tab_cands)
        + "\n"
    )
    suite.add("15_envelope", "tabs_and_trailing_spaces", tab_text, raw=True)

    suite.add(
        "15_envelope",
        "crlf_no_final_eol",
        format_case(ext_rows, [(1, 0), (0, 1)], eol="\r\n", trailing_eol=False),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The 8x8 chessboard has only 64 squares and 4-neighbor moves, so shortest-path search is iterative with no recursion depth.",
    )
    suite.skip(
        "17_memory",
        "The input fixes an 8x8 chessboard with at most 10 candidate squares, so memory stays constant at a few kilobytes.",
    )
    suite.skip(
        "18_precision",
        "All chessboard coordinates and path lengths are exact small integers from 0 to 63 with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "The fixed 64-cell board uses direct array indexing and needs no hash table or keyed dictionary container.",
    )

    add_verified(
        suite,
        "20_heuristic_trap",
        "nearest_start_wrong",
        make_spiral_grid(open_shortcut=True),
        [(0, 1), (1, 0), (0, 2)],
    )
    deg_rows = [
        "$.......",
        "........",
        "######..",
        "#....#..",
        "#.##.#..",
        "#.##....",
        "#.#####.",
        ".......?",
    ]
    add_verified(
        suite,
        "20_heuristic_trap",
        "degree_greedy_wrong",
        deg_rows,
        [(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (2, 6), (2, 7)],
    )
    add_verified(
        suite,
        "20_heuristic_trap",
        "first_shortest_path_decoy",
        [
            "$......?",
            ".######.",
            "........",
            ".######.",
            "........",
            "#######.",
            "........",
            "#######.",
        ],
        [(0, 3), (2, 3), (0, 6)],
    )

    return suite


def main():
    suite = build_suite()
    suite.write()


if __name__ == "__main__":
    main()
