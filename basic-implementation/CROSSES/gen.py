#!/usr/bin/env python3
from __future__ import annotations

import itertools
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = "1\n3 2 1\n1 1\n2 3\n2 2\n3 3\n1 2\n"
SAMPLE_OUTPUT = "case 1 Y\n3 1\n1 3\n2 1\n3 2\n"

SKIP_RECURSION = (
    "Board simulation and black-move search are iterative over a flat n by n grid "
    "with fixed-size arrays, so no statement feature requires recursion or deep call chains."
)
SKIP_PRECISION = (
    "Coordinates, move counts, and final scores (sr, sb) are exact integers on an "
    "n by n grid with no floating-point values or rounding anywhere in the statement."
)
SKIP_COLLISION = (
    "Cells live on a fixed 1..n by 1..n integer coordinate grid indexed directly in "
    "a flat array with no hash tables, string keys, or collision-prone containers."
)


def simulate_rect_oracle(n: int, red_moves: list[tuple[int, int]], black_moves: list[tuple[int, int]]) -> tuple[int, int]:
    grid = [[0] * n for _ in range(n)]
    total = n * n
    red_len = len(red_moves)
    black_len = len(black_moves)
    assert red_len + black_len == total

    def drop(row: int, col: int, color: int) -> None:
        r0 = row - 1
        c0 = col - 1
        assert 0 <= r0 < n and 0 <= c0 < n
        assert grid[r0][c0] == 0
        grid[r0][c0] = color
        to_kill: set[tuple[int, int]] = set()
        for r1 in range(n - 1):
            for c1 in range(n - 1):
                if grid[r1][c1] > 0 and grid[r1 + 1][c1] > 0 and grid[r1][c1 + 1] > 0 and grid[r1 + 1][c1 + 1] > 0:
                    r2 = r1 + 1
                    while r2 + 1 < n and all(grid[r2 + 1][cc] > 0 for cc in range(c1, c1 + 2)):
                        r2 += 1
                    c2 = c1 + 1
                    while c2 + 1 < n and all(grid[rr][c2 + 1] > 0 for rr in range(r1, r2 + 1)):
                        c2 += 1
                    for rr in range(r1, r2 + 1):
                        for cc in range(c1, c2 + 1):
                            to_kill.add((rr, cc))
        for rr, cc in to_kill:
            grid[rr][cc] = -1

    for idx in range(red_len):
        drop(red_moves[idx][0], red_moves[idx][1], 1)
        if idx < black_len:
            drop(black_moves[idx][0], black_moves[idx][1], 2)

    red_score = sum(1 for r in range(n) for c in range(n) if grid[r][c] == 1)
    black_score = sum(1 for r in range(n) for c in range(n) if grid[r][c] == 2)
    return red_score, black_score


def simulate_fast(n: int, red_moves: list[tuple[int, int]], black_moves: list[tuple[int, int]]) -> tuple[int, int]:
    stride = n + 2
    grid = [0] * (stride * stride)
    alive = [0, 0, 0]
    m = len(black_moves)
    for idx in range(len(red_moves)):
        rx, ry = red_moves[idx]
        rp = rx * stride + ry
        grid[rp] = 1
        alive[1] += 1
        kill = 0
        if grid[rp - stride - 1] and grid[rp - stride] and grid[rp - 1]:
            kill |= 1
        if grid[rp - stride] and grid[rp - stride + 1] and grid[rp + 1]:
            kill |= 2
        if grid[rp - 1] and grid[rp + stride - 1] and grid[rp + stride]:
            kill |= 4
        if grid[rp + 1] and grid[rp + stride] and grid[rp + stride + 1]:
            kill |= 8
        if kill:
            if kill & 1:
                tl = rp - stride - 1
                for p in (tl, tl + 1, tl + stride, tl + stride + 1):
                    v = grid[p]
                    if v:
                        alive[v] -= 1
                        grid[p] = 0
            if kill & 2:
                tl = rp - stride
                for p in (tl, tl + 1, tl + stride, tl + stride + 1):
                    v = grid[p]
                    if v:
                        alive[v] -= 1
                        grid[p] = 0
            if kill & 4:
                tl = rp - 1
                for p in (tl, tl + 1, tl + stride, tl + stride + 1):
                    v = grid[p]
                    if v:
                        alive[v] -= 1
                        grid[p] = 0
            if kill & 8:
                tl = rp
                for p in (tl, tl + 1, tl + stride, tl + stride + 1):
                    v = grid[p]
                    if v:
                        alive[v] -= 1
                        grid[p] = 0
        if idx < m:
            bx, by = black_moves[idx]
            bp = bx * stride + by
            grid[bp] = 2
            alive[2] += 1
            bkill = 0
            if grid[bp - stride - 1] and grid[bp - stride] and grid[bp - 1]:
                bkill |= 1
            if grid[bp - stride] and grid[bp - stride + 1] and grid[bp + 1]:
                bkill |= 2
            if grid[bp - 1] and grid[bp + stride - 1] and grid[bp + stride]:
                bkill |= 4
            if grid[bp + 1] and grid[bp + stride] and grid[bp + stride + 1]:
                bkill |= 8
            if bkill:
                if bkill & 1:
                    tl = bp - stride - 1
                    for p in (tl, tl + 1, tl + stride, tl + stride + 1):
                        v = grid[p]
                        if v:
                            alive[v] -= 1
                            grid[p] = 0
                if bkill & 2:
                    tl = bp - stride
                    for p in (tl, tl + 1, tl + stride, tl + stride + 1):
                        v = grid[p]
                        if v:
                            alive[v] -= 1
                            grid[p] = 0
                if bkill & 4:
                    tl = bp - 1
                    for p in (tl, tl + 1, tl + stride, tl + stride + 1):
                        v = grid[p]
                        if v:
                            alive[v] -= 1
                            grid[p] = 0
                if bkill & 8:
                    tl = bp
                    for p in (tl, tl + 1, tl + stride, tl + stride + 1):
                        v = grid[p]
                        if v:
                            alive[v] -= 1
                            grid[p] = 0
    return alive[1], alive[2]


assert simulate_rect_oracle(3, [(1, 1), (2, 3), (2, 2), (3, 3), (1, 2)], [(3, 1), (1, 3), (2, 1), (3, 2)]) == (2, 1)
assert simulate_rect_oracle(3, [(1, 1), (2, 3), (2, 2), (3, 3), (1, 2)], [(3, 2), (1, 3), (3, 1), (2, 1)]) == (2, 3)
assert simulate_fast(3, [(1, 1), (2, 3), (2, 2), (3, 3), (1, 2)], [(3, 1), (1, 3), (2, 1), (3, 2)]) == (2, 1)
assert simulate_fast(3, [(1, 1), (2, 3), (2, 2), (3, 3), (1, 2)], [(3, 2), (1, 3), (3, 1), (2, 1)]) == (2, 3)


def parse_input(text: str) -> list[tuple[int, int, int, list[tuple[int, int]]]]:
    tokens = text.split()
    if not tokens:
        return []
    pos = 0
    t = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(t):
        n = int(tokens[pos])
        sr = int(tokens[pos + 1])
        sb = int(tokens[pos + 2])
        pos += 3
        red_len = (n * n + 1) // 2
        red_moves = []
        for _ in range(red_len):
            red_moves.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        cases.append((n, sr, sb, red_moves))
    return cases


def verify_output(input_text: str, output_text: str) -> tuple[bool, int, int, str]:
    cases = parse_input(input_text)
    lines = output_text.splitlines()
    idx = 0
    solved_count = 0
    unsolved_count = 0
    for case_no, (n, sr, sb, red_moves) in enumerate(cases, start=1):
        if idx >= len(lines):
            return False, solved_count, unsolved_count, f"case {case_no}: missing header"
        header = lines[idx]
        idx += 1
        prefix = f"case {case_no} "
        if header == prefix + "N":
            unsolved_count += 1
            continue
        if header != prefix + "Y":
            return False, solved_count, unsolved_count, f"case {case_no}: bad header {header!r}"
        black_len = (n * n) // 2
        if idx + black_len > len(lines):
            return False, solved_count, unsolved_count, f"case {case_no}: truncated moves"
        red_set = set(red_moves)
        seen_black = set()
        black_moves = []
        for _ in range(black_len):
            parts = lines[idx].split()
            idx += 1
            if len(parts) != 2:
                return False, solved_count, unsolved_count, f"case {case_no}: bad move line"
            try:
                bx = int(parts[0])
                by = int(parts[1])
            except ValueError:
                return False, solved_count, unsolved_count, f"case {case_no}: non-int coord"
            if not (1 <= bx <= n and 1 <= by <= n):
                return False, solved_count, unsolved_count, f"case {case_no}: coord out of bounds {(bx, by)}"
            if (bx, by) in red_set or (bx, by) in seen_black:
                return False, solved_count, unsolved_count, f"case {case_no}: duplicate or occupied {(bx, by)}"
            seen_black.add((bx, by))
            black_moves.append((bx, by))
        if n <= 12:
            got_r, got_b = simulate_rect_oracle(n, red_moves, black_moves)
        else:
            got_r, got_b = simulate_fast(n, red_moves, black_moves)
        if (got_r, got_b) != (sr, sb):
            return False, solved_count, unsolved_count, (
                f"case {case_no}: score mismatch got=({got_r},{got_b}) expected=({sr},{sb})"
            )
        solved_count += 1
    if idx != len(lines):
        return False, solved_count, unsolved_count, f"trailing lines starting at {idx}: {lines[idx]!r}"
    return True, solved_count, unsolved_count, "ok"


def format_case(n: int, sr: int, sb: int, red_moves: list[tuple[int, int]]) -> str:
    parts = [f"{n} {sr} {sb}\n"]
    parts.extend(f"{x} {y}\n" for x, y in red_moves)
    return "".join(parts)


def format_batch(games: list[tuple[int, int, int, list[tuple[int, int]]]]) -> str:
    parts = [f"{len(games)}\n"]
    for n, sr, sb, red_moves in games:
        parts.append(format_case(n, sr, sb, red_moves))
    return "".join(parts)


def format_answer(answers: list[tuple[int, list[tuple[int, int]] | None]]) -> str:
    parts = []
    for case_no, black_moves in answers:
        if black_moves is None:
            parts.append(f"case {case_no} N\n")
        else:
            parts.append(f"case {case_no} Y\n")
            parts.extend(f"{x} {y}\n" for x, y in black_moves)
    return "".join(parts)


def make_game(n: int, rng: random.Random, red_mode: str = "rand", black_mode: str = "rand", force_win: bool = True):
    coords = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)]
    red_len = (n * n + 1) // 2
    if red_mode == "rand":
        rng.shuffle(coords)
        red_moves = coords[:red_len]
        black_pool = coords[red_len:]
    elif red_mode == "row":
        red_moves = coords[:red_len]
        black_pool = coords[red_len:]
    elif red_mode == "rev_row":
        red_moves = list(reversed(coords))[:red_len]
        black_pool = list(reversed(coords))[red_len:]
    elif red_mode == "col":
        col_coords = [(r, c) for c in range(1, n + 1) for r in range(1, n + 1)]
        red_moves = col_coords[:red_len]
        black_pool = col_coords[red_len:]
    elif red_mode == "checker":
        evens = [p for p in coords if (p[0] + p[1]) % 2 == 0]
        odds = [p for p in coords if (p[0] + p[1]) % 2 == 1]
        rng.shuffle(evens)
        rng.shuffle(odds)
        red_moves = (evens + odds)[:red_len]
        black_pool = (evens + odds)[red_len:]
    elif red_mode == "stripes":
        evens = [p for p in coords if p[0] % 2 == 1]
        odds = [p for p in coords if p[0] % 2 == 0]
        red_moves = (evens + odds)[:red_len]
        black_pool = (evens + odds)[red_len:]
    elif red_mode == "diag":
        diag_coords = sorted(coords, key=lambda p: (p[0] + p[1], p[0], p[1]))
        red_moves = diag_coords[:red_len]
        black_pool = diag_coords[red_len:]
    else:
        center = (n + 1) / 2.0
        spiral = sorted(coords, key=lambda p: (abs(p[0] - center) + abs(p[1] - center), p[0], p[1]))
        red_moves = spiral[:red_len]
        black_pool = spiral[red_len:]

    if black_mode == "rand":
        black_moves = list(black_pool)
        rng.shuffle(black_moves)
    elif black_mode == "row":
        black_moves = sorted(black_pool)
    elif black_mode == "rev_row":
        black_moves = sorted(black_pool, reverse=True)
    elif black_mode == "col":
        black_moves = sorted(black_pool, key=lambda p: (p[1], p[0]))
    elif black_mode == "parity":
        black_moves = sorted(black_pool, key=lambda p: (p[0] % 2, p[1] % 2, p[0], p[1]))
    else:
        black_moves = list(black_pool)

    sr, sb = simulate_fast(n, red_moves, black_moves)
    if force_win and sr <= sb:
        for alt in (
            sorted(black_pool),
            sorted(black_pool, reverse=True),
            sorted(black_pool, key=lambda p: (p[1], p[0])),
            sorted(black_pool, key=lambda p: (p[0] % 2, p[1] % 2, p[0], p[1])),
            list(reversed(black_moves)),
        ):
            cr, cb = simulate_fast(n, red_moves, alt)
            if cr > cb:
                black_moves, sr, sb = alt, cr, cb
                break
        if sr <= sb:
            for _ in range(32):
                alt = list(black_pool)
                rng.shuffle(alt)
                cr, cb = simulate_fast(n, red_moves, alt)
                if cr > cb:
                    black_moves, sr, sb = alt, cr, cb
                    break
        if sr <= sb:
            for _ in range(128):
                alt_all = list(coords)
                rng.shuffle(alt_all)
                alt_r = alt_all[:red_len]
                alt_b = alt_all[red_len:]
                cr, cb = simulate_fast(n, alt_r, alt_b)
                if cr > cb:
                    red_moves, black_moves, sr, sb = alt_r, alt_b, cr, cb
                    break
        assert 0 <= sb < sr, f"failed to make winning game n={n} rm={red_mode} bm={black_mode} got=({sr},{sb})"
    return (n, sr, sb, red_moves), black_moves


def make_winning_game_batch(n_list: list[int], rng: random.Random, modes=None):
    games = []
    answers = []
    if modes is None:
        modes = [("rand", "rand"), ("rand", "row"), ("rand", "rev_row"), ("rand", "col"), ("rand", "parity")]
    for idx, n in enumerate(n_list):
        rm, bm = modes[idx % len(modes)]
        game, bmoves = make_game(n, rng, rm, bm, force_win=True)
        games.append(game)
        answers.append((idx + 1, bmoves))
    return format_batch(games), format_answer(answers)


def exact_n3_solver(red_moves: list[tuple[int, int]], sr: int, sb: int):
    red_set = set(red_moves)
    black_pool = [(r, c) for r in range(1, 4) for c in range(1, 4) if (r, c) not in red_set]
    for perm in itertools.permutations(black_pool):
        if simulate_fast(3, red_moves, list(perm)) == (sr, sb):
            return list(perm)
    return None


def oracle_placeholder(_text: str) -> str:
    return ""


def build_suite(root: pathlib.Path) -> dict:
    max_in_target = 22_000_000
    max_out_target = 22_000_000
    suite = Suite(
        "CROSSES",
        oracle_placeholder,
        root,
        min_random_seeds=32,
        max_total_bytes=320 * 1024 * 1024,
        level=2,
        max_input_bytes=max_in_target,
        max_output_bytes=max_out_target,
    )

    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUTPUT)

    rng = random.Random(20261222)
    for ci, n in enumerate((3, 3, 4, 4, 5, 5), start=1):
        g, b = make_game(n, rng, "rand", "rand", force_win=True)
        suite.add("02_tiny", f"n{n}_c{ci}", format_batch([g]), expected=format_answer([(1, b)]))

    n3_reds = [(1, 1), (2, 3), (2, 2), (3, 3), (1, 2)]
    all_n3_scores = set()
    n3_pool = [(r, c) for r in range(1, 4) for c in range(1, 4) if (r, c) not in set(n3_reds)]
    for perm in itertools.permutations(n3_pool):
        all_n3_scores.add(simulate_fast(3, n3_reds, list(perm)))
    exh_games = []
    exh_ans = []
    ci = 1
    for sr in range(1, 6):
        for sb in range(0, sr):
            sol = exact_n3_solver(n3_reds, sr, sb)
            exh_games.append((3, sr, sb, n3_reds))
            exh_ans.append((ci, sol))
            ci += 1
    suite.add("07_exhaustive", "n3_all_scores", format_batch(exh_games), expected=format_answer(exh_ans))

    n3_alt_reds = [(1, 1), (1, 3), (3, 1), (3, 3), (2, 2)]
    exh2_games = []
    exh2_ans = []
    ci = 1
    for sr in range(1, 6):
        for sb in range(0, sr):
            sol = exact_n3_solver(n3_alt_reds, sr, sb)
            exh2_games.append((3, sr, sb, n3_alt_reds))
            exh2_ans.append((ci, sol))
            ci += 1
    suite.add("07_exhaustive", "n3_corners_all_scores", format_batch(exh2_games), expected=format_answer(exh2_ans))

    bnd_games = []
    bnd_ans = []
    g_min, b_min = make_game(3, rng, "row", "row", force_win=True)
    bnd_games.append(g_min); bnd_ans.append((1, b_min))
    g_max, b_max = make_game(250, rng, "rand", "row", force_win=True)
    bnd_games.append(g_max); bnd_ans.append((2, b_max))
    bnd_games.append((3, 5, 4, n3_reds)); bnd_ans.append((3, None))
    bnd_games.append((250, 31250, 31249, g_max[3])); bnd_ans.append((4, None))
    bnd_games.append((5, 13, 12, make_game(5, rng)[0][3])); bnd_ans.append((5, None))
    zero_found = None
    for s_try in range(200):
        tr = random.Random(9000 + s_try)
        gg, bb = make_game(5, tr, "rand", "rand", force_win=False)
        if gg[2] == 0 and gg[1] > 0:
            zero_found = (gg, bb)
            break
    if zero_found is not None:
        bnd_games.append(zero_found[0]); bnd_ans.append((6, zero_found[1]))
    suite.add("03_boundary", "min_max_impossible_sb0", format_batch(bnd_games), expected=format_answer(bnd_ans))

    struct_specs = [
        (10, "row", "row"),
        (12, "rev_row", "rev_row"),
        (15, "col", "col"),
        (18, "checker", "parity"),
        (20, "stripes", "row"),
        (25, "diag", "rev_row"),
        (30, "spiral", "parity"),
        (40, "row", "rev_row"),
    ]
    for ci, (n, rm, bm) in enumerate(struct_specs, start=1):
        g, b = make_game(n, rng, rm, bm, force_win=True)
        suite.add("04_structured", f"n{n}_{rm}_{bm}", format_batch([g]), expected=format_answer([(1, b)]))

    adv_specs = [
        (15, "checker", "row"),
        (25, "row", "row"),
        (35, "stripes", "rev_row"),
        (50, "rand", "row"),
        (60, "rand", "rev_row"),
        (80, "checker", "parity"),
        (100, "diag", "row"),
    ]
    for ci, (n, rm, bm) in enumerate(adv_specs, start=1):
        g, b = make_game(n, rng, rm, bm, force_win=True)
        suite.add("05_adversarial", f"n{n}_{rm}_{bm}", format_batch([g]), expected=format_answer([(1, b)]))

    for seed in range(36):
        srng = random.Random(20260000 + seed * 7919)
        sizes = [srng.randint(3, 24) for _ in range(8)]
        inp_txt, out_txt = make_winning_game_batch(sizes, srng)
        suite.add("06_random", f"s{seed:02d}", inp_txt, seed=seed, expected=out_txt)

    max_in_rng = random.Random(108001)
    in_max, out_max = make_winning_game_batch([250] * 100, max_in_rng, modes=[("rand", "row"), ("rand", "rev_row"), ("rand", "col"), ("checker", "row")])
    suite.add("08_max_input", "t100_n250", in_max, expected=out_max)

    max_out_rng = random.Random(109002)
    in_out, out_out = make_winning_game_batch([250] * 99, max_out_rng, modes=[("rand", "col"), ("rand", "row"), ("checker", "parity"), ("rand", "rev_row")])
    suite.add("09_max_output", "t99_n250", in_out, expected=out_out)

    fmt_games = []
    fmt_ans = []
    g1, b1 = make_game(3, rng, "rand", "rand", force_win=True)
    g2, b2 = make_game(4, rng, "rand", "rand", force_win=True)
    fmt_games.extend([g1, g2])
    fmt_ans.extend([(1, b1), (2, b2)])
    fmt_text = (
        "\n  2   \r\n\r\n"
        + f"  {g1[0]}   {g1[1]}  {g1[2]}  \r\n"
        + "".join(f" {x}   {y} \r\n" for x, y in g1[3])
        + "\r\n"
        + f"{g2[0]} {g2[1]} {g2[2]}\r\n"
        + "".join(f"{x} {y}\r\n" for x, y in g2[3])
        + "\r\n"
    )
    suite.add("10_format", "blanks_spaces_crlf", fmt_text, expected=format_answer(fmt_ans), raw=True)

    st_same_g, st_same_b = make_game(12, rng, "rand", "row", force_win=True)
    st_mix_g, st_mix_b = make_game(7, rng, "checker", "rand", force_win=True)
    state_games = [st_same_g, st_same_g, st_mix_g, st_same_g, st_mix_g]
    state_ans = [(1, st_same_b), (2, st_same_b), (3, st_mix_b), (4, st_same_b), (5, st_mix_b)]
    suite.add("11_state", "repeated_mixed", format_batch(state_games), expected=format_answer(state_ans))

    num_games = []
    num_ans = []
    num_games.append((250, 31250, 0, g_max[3])); num_ans.append((1, None))
    num_games.append((250, 31249, 0, g_max[3])); num_ans.append((2, None))
    num_games.append((250, 31247, 0, g_max[3])); num_ans.append((3, None))
    gn, bn = make_game(250, random.Random(112004), "rand", "rev_row", force_win=True)
    num_games.append(gn); num_ans.append((4, bn))
    suite.add("12_numeric", "score_bounds_max_n", format_batch(num_games), expected=format_answer(num_ans))

    lr_rng = random.Random(113005)
    lr_modes = [("rand", "row"), ("rand", "rev_row"), ("rand", "col"), ("checker", "row"), ("checker", "parity")]
    lr_in, lr_out = make_winning_game_batch([250] * 100, lr_rng, modes=lr_modes)
    suite.add("13_long_run", "t100_n250_structured", lr_in, expected=lr_out)

    ex_rng = random.Random(114006)
    ex_modes = [("row", "parity"), ("col", "parity"), ("diag", "parity"), ("rand", "rev_row"), ("checker", "col")]
    ex_in, ex_out = make_winning_game_batch([250] * 100, ex_rng, modes=ex_modes)
    suite.add("14_extreme", "t100_n250_extremes", ex_in, expected=ex_out)

    e1, eb1 = make_game(3, random.Random(115007), "rand", "rand", force_win=True)
    e2, eb2 = make_game(4, random.Random(115008), "rand", "rand", force_win=True)
    env_text = (
        f"002\t\r\n"
        f"\t00{e1[0]}\t0{e1[1]}   00{e1[2]} \r\n"
        + "".join(f"0{x}\t0{y} \r\n" for x, y in e1[3])
        + "\t   \r\n"
        + f"0{e2[0]} {e2[1]} 0{e2[2]}\r\n"
        + "".join(f"{x}\t{y}" + ("\r\n" if k + 1 < len(e2[3]) else "") for k, (x, y) in enumerate(e2[3]))
    )
    suite.add("15_envelope", "no_eof_nl_zeros_tabs", env_text, expected=format_answer([(1, eb1), (2, eb2)]), raw=True)

    mem_rng = random.Random(117009)
    mem_in, mem_out = make_winning_game_batch([250, 250, 250, 249], mem_rng)
    suite.add("17_memory", "max_board_alloc", mem_in, expected=mem_out)

    trap_specs = [
        (3, "rand", "rand"),
        (4, "rand", "rand"),
        (4, "checker", "row"),
        (6, "row", "rev_row"),
        (10, "rand", "rev_row"),
        (20, "checker", "parity"),
        (40, "rand", "row"),
    ]
    for ci, (n, rm, bm) in enumerate(trap_specs, start=1):
        g, b = make_game(n, random.Random(120000 + ci * 31), rm, bm, force_win=True)
        suite.add("20_heuristic_trap", f"n{n}_{rm}_{bm}", format_batch([g]), expected=format_answer([(1, b)]))

    suite.skip("16_recursion", SKIP_RECURSION)
    suite.skip("18_precision", SKIP_PRECISION)
    suite.skip("19_collision", SKIP_COLLISION)

    return suite.write()


if __name__ == "__main__":
    report = build_suite(ROOT)
    print(f"wrote {report['case_count']} cases level={report['suite_level']}")
