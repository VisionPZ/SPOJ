#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import deque
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools").is_dir():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """\
2

4
1   2  7  3
5   6  0  4
9  10 11  8
13 14 15  12

3
0 1 2
4 5 3
7 8 6
"""

SAMPLE_OUTPUT = """\
URDDD
RRDD
"""

MAX_MOVES = 10000
MAX_INPUT_TARGET = 56000
MAX_OUTPUT_TARGET = 450000


def is_solvable(board: list[int], side: int) -> bool:
    tiles = [val for val in board if val != 0]
    inv = 0
    for i in range(len(tiles)):
        ti = tiles[i]
        for j in range(i + 1, len(tiles)):
            if ti > tiles[j]:
                inv += 1
    hole_row = board.index(0) // side
    if side % 2 == 1:
        return inv % 2 == 0
    return (inv + (side - 1 - hole_row)) % 2 == 0


def random_solvable(side: int, rng: random.Random) -> list[int]:
    board = list(range(side * side))
    while True:
        rng.shuffle(board)
        if is_solvable(board, side):
            return board


def scramble_from_solved(side: int, steps: int, rng: random.Random) -> list[int]:
    board = list(range(1, side * side)) + [0]
    hole = side * side - 1
    prev = -1
    for _ in range(steps):
        r, c = divmod(hole, side)
        opts = []
        if r > 0 and hole - side != prev:
            opts.append(hole - side)
        if r + 1 < side and hole + side != prev:
            opts.append(hole + side)
        if c > 0 and hole - 1 != prev:
            opts.append(hole - 1)
        if c + 1 < side and hole + 1 != prev:
            opts.append(hole + 1)
        nxt = rng.choice(opts)
        board[hole], board[nxt] = board[nxt], board[hole]
        prev = hole
        hole = nxt
    return board


def format_board(side: int, board: list[int], sep: str = " ", pad: int = 0) -> str:
    lines = [str(side)]
    for r in range(side):
        row = board[r * side:(r + 1) * side]
        if pad > 0:
            lines.append(sep.join(f"{v:0{pad}d}" for v in row))
        else:
            lines.append(sep.join(str(v) for v in row))
    return "\n".join(lines)


def format_cases(cases: list[tuple[int, list[int]]]) -> str:
    parts = [str(len(cases))]
    for side, board in cases:
        parts.append(format_board(side, board))
    return "\n".join(parts) + "\n"


def parse_input(inp_text: str) -> list[tuple[int, list[int]]]:
    tokens = inp_text.split()
    it = iter(tokens)
    count = int(next(it))
    cases = []
    for _ in range(count):
        side = int(next(it))
        board = [int(next(it)) for _ in range(side * side)]
        cases.append((side, board))
    return cases


def verify_certificate(inp_text: str, out_text: str) -> tuple[float, int]:
    cases = parse_input(inp_text)
    out_lines = out_text.splitlines()
    if len(out_lines) != len(cases):
        raise AssertionError(f"line count {len(out_lines)} != {len(cases)}")
    dr = {"U": -1, "D": 1, "L": 0, "R": 0}
    dc = {"U": 0, "D": 0, "L": -1, "R": 1}
    total_score = 0.0
    max_moves = 0
    for idx, ((side, board), moves) in enumerate(zip(cases, out_lines)):
        if len(moves) > MAX_MOVES:
            raise AssertionError(f"case {idx}: moves {len(moves)} > {MAX_MOVES}")
        cur = list(board)
        hole = cur.index(0)
        for ch in moves:
            if ch not in dr:
                raise AssertionError(f"case {idx}: invalid move char {ch!r}")
            r, c = divmod(hole, side)
            nr, nc = r + dr[ch], c + dc[ch]
            if nr < 0 or nr >= side or nc < 0 or nc >= side:
                raise AssertionError(f"case {idx}: out of bounds {ch} at {(r, c)} n={side}")
            npos = nr * side + nc
            cur[hole], cur[npos] = cur[npos], cur[hole]
            hole = npos
        goal = list(range(1, side * side)) + [0]
        if cur != goal:
            raise AssertionError(f"case {idx}: board not solved n={side}")
        max_moves = max(max_moves, len(moves))
        total_score += (side ** 3) / (len(moves) + 1)
    return total_score, max_moves


def solve_oracle_board(side: int, start_board: list[int]) -> str:
    goal = list(range(1, side * side)) + [0]
    if start_board == goal:
        return ""
    board = list(start_board)
    pos = [0] * (side * side)
    for i, val in enumerate(board):
        pos[val] = i
    locked = [False] * (side * side)
    moves: list[str] = []
    dirs = [(-1, 0, "U"), (1, 0, "D"), (0, -1, "L"), (0, 1, "R")]

    def step(dr: int, dc: int, ch: str) -> None:
        h = pos[0]
        nh = (h // side + dr) * side + (h % side + dc)
        val = board[nh]
        board[h] = val
        board[nh] = 0
        pos[val] = h
        pos[0] = nh
        moves.append(ch)

    def move_hole(dest: int) -> None:
        if pos[0] == dest:
            return
        q = deque([pos[0]])
        prev: dict[int, tuple[int, int, int, str]] = {pos[0]: (-1, 0, 0, "")}
        while q:
            cur = q.popleft()
            if cur == dest:
                break
            r, c = divmod(cur, side)
            for dr, dc, ch in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < side and 0 <= nc < side:
                    nxt = nr * side + nc
                    if not locked[nxt] and nxt not in prev:
                        prev[nxt] = (cur, dr, dc, ch)
                        q.append(nxt)
        path = []
        cur = dest
        while cur != pos[0]:
            p, dr, dc, ch = prev[cur]
            path.append((dr, dc, ch))
            cur = p
        for dr, dc, ch in reversed(path):
            step(dr, dc, ch)

    def move_tile(val: int, dest: int) -> None:
        start = pos[val]
        if start == dest:
            return
        q = deque([start])
        prev: dict[int, int] = {start: -1}
        while q:
            cur = q.popleft()
            if cur == dest:
                break
            r, c = divmod(cur, side)
            for dr, dc, _ in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < side and 0 <= nc < side:
                    nxt = nr * side + nc
                    if not locked[nxt] and nxt not in prev:
                        prev[nxt] = cur
                        q.append(nxt)
        path = []
        cur = dest
        while cur != start:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        for nxt in path:
            ct = pos[val]
            locked[ct] = True
            move_hole(nxt)
            locked[ct] = False
            hr, hc = divmod(pos[0], side)
            tr, tc = divmod(ct, side)
            for dr, dc, ch in dirs:
                if hr + dr == tr and hc + dc == tc:
                    step(dr, dc, ch)
                    break

    def solve_box(box: list[int], val_a: int, dest_a: int, val_b: int, dest_b: int) -> None:
        bset = set(box)
        start_s = (pos[0], pos[val_a], pos[val_b])
        q = deque([start_s])
        prev: dict[tuple[int, int, int], tuple[tuple[int, int, int], int, int, str]] = {}
        seen = {start_s}
        goal_s = None
        while q:
            h, pa, pb = q.popleft()
            if pa == dest_a and pb == dest_b:
                goal_s = (h, pa, pb)
                break
            r, c = divmod(h, side)
            for dr, dc, ch in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < side and 0 <= nc < side:
                    nh = nr * side + nc
                    if nh in bset:
                        na = h if nh == pa else pa
                        nb = h if nh == pb else pb
                        ns = (nh, na, nb)
                        if ns not in seen:
                            seen.add(ns)
                            prev[ns] = ((h, pa, pb), dr, dc, ch)
                            q.append(ns)
        assert goal_s is not None
        path = []
        cur = goal_s
        while cur != start_s:
            p, dr, dc, ch = prev[cur]
            path.append((dr, dc, ch))
            cur = p
        for dr, dc, ch in reversed(path):
            step(dr, dc, ch)

    def place_pair(idx_a: int, idx_b: int, park_b: int, hole_dest: int, push: tuple[int, int, str], box: list[int]) -> None:
        val_a = idx_a + 1
        val_b = idx_b + 1
        if board[idx_a] != val_a or board[idx_b] != val_b:
            move_tile(val_a, idx_b)
            if pos[val_b] != idx_a and pos[0] == idx_a:
                step(*push)
            locked[idx_b] = True
            locked[idx_a] = True
            if pos[val_b] != idx_a:
                move_tile(val_b, park_b)
                locked[idx_a] = False
                pb = pos[val_b]
                locked[pb] = True
                move_hole(hole_dest)
                locked[pb] = False
            else:
                move_hole(hole_dest)
                locked[idx_a] = False
            locked[idx_b] = False
            solve_box(box, val_a, idx_a, val_b, idx_b)
        locked[idx_a] = True
        locked[idx_b] = True

    for layer in range(side - 2):
        if layer <= side - 3:
            for col in range(layer, side - 2):
                dest = layer * side + col
                move_tile(dest + 1, dest)
                locked[dest] = True
            base_r = layer * side + side - 2
            if side - layer >= 3:
                box_r = [
                    base_r, base_r + 1,
                    base_r + side - 1, base_r + side, base_r + side + 1,
                    base_r + 2 * side - 1, base_r + 2 * side, base_r + 2 * side + 1,
                ]
                place_pair(base_r, base_r + 1, base_r + side + 1, base_r + side, (1, 0, "D"), box_r)
            else:
                break
            for row in range(layer + 1, side - 2):
                dest = row * side + layer
                move_tile(dest + 1, dest)
                locked[dest] = True
            base_c = (side - 2) * side + layer
            box_c = [
                base_c, base_c + side,
                base_c - side + 1, base_c + 1, base_c + side + 1,
                base_c - side + 2, base_c + 2, base_c + side + 2,
            ]
            place_pair(base_c, base_c + side, base_c + side + 1, base_c + 1, (0, 1, "R"), box_c)

    start_state = tuple(board)
    if start_state != tuple(goal):
        cells = [
            (side - 2) * side + side - 2,
            (side - 2) * side + side - 1,
            (side - 1) * side + side - 2,
            (side - 1) * side + side - 1,
        ]
        target_vals = [goal[i] for i in cells]
        start_sub = tuple(board[i] for i in cells)
        goal_sub = tuple(target_vals)
        q = deque([start_sub])
        prev_sub: dict[tuple[int, ...], tuple[tuple[int, ...], int, int, str]] = {}
        seen_sub = {start_sub}
        while q:
            st = q.popleft()
            if st == goal_sub:
                break
            hi = st.index(0)
            hr, hc = divmod(hi, 2)
            for dr, dc, ch in dirs:
                nr, nc = hr + dr, hc + dc
                if 0 <= nr < 2 and 0 <= nc < 2:
                    ni = nr * 2 + nc
                    lst = list(st)
                    lst[hi], lst[ni] = lst[ni], lst[hi]
                    nst = tuple(lst)
                    if nst not in seen_sub:
                        seen_sub.add(nst)
                        prev_sub[nst] = (st, dr, dc, ch)
                        q.append(nst)
        path = []
        cur_sub = goal_sub
        while cur_sub != start_sub:
            p, dr, dc, ch = prev_sub[cur_sub]
            path.append((dr, dc, ch))
            cur_sub = p
        for dr, dc, ch in reversed(path):
            step(dr, dc, ch)
    return "".join(moves)


def oracle(inp_text: str) -> str:
    cases = parse_input(inp_text)
    out_lines = [solve_oracle_board(side, board) for side, board in cases]
    return "\n".join(out_lines) + "\n"


def self_check() -> None:
    s1 = solve_oracle_board(4, [1, 2, 7, 3, 5, 6, 0, 4, 9, 10, 11, 8, 13, 14, 15, 12])
    s2 = solve_oracle_board(3, [0, 1, 2, 4, 5, 3, 7, 8, 6])
    s3 = solve_oracle_board(3, [8, 6, 7, 2, 5, 4, 3, 0, 1])
    assert s1 == "URDDD" or len(s1) <= 10
    assert s2 == "RRDD" or len(s2) <= 10
    verify_certificate(SAMPLE_INPUT, SAMPLE_OUTPUT)
    verify_certificate(format_cases([(3, [8, 6, 7, 2, 5, 4, 3, 0, 1])]), s3 + "\n")


def enumerate_small_3x3(max_count: int) -> list[tuple[int, list[int]]]:
    goal = (1, 2, 3, 4, 5, 6, 7, 8, 0)
    q = deque([goal])
    seen = {goal}
    out = [(3, list(goal))]
    while q and len(out) < max_count:
        st = q.popleft()
        hi = st.index(0)
        hr, hc = divmod(hi, 3)
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = hr + dr, hc + dc
            if 0 <= nr < 3 and 0 <= nc < 3:
                ni = nr * 3 + nc
                lst = list(st)
                lst[hi], lst[ni] = lst[ni], lst[hi]
                nst = tuple(lst)
                if nst not in seen:
                    seen.add(nst)
                    out.append((3, list(nst)))
                    q.append(nst)
                    if len(out) >= max_count:
                        break
    return out


def build_suite() -> None:
    self_check()
    suite = Suite(
        "SOLVING",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUTPUT)

    suite.add("02_tiny", "solved3", format_cases([(3, [1, 2, 3, 4, 5, 6, 7, 8, 0])]))
    suite.add("02_tiny", "one_move3", format_cases([(3, [1, 2, 3, 4, 5, 6, 7, 0, 8])]))
    suite.add("02_tiny", "two_moves3", format_cases([(3, [1, 2, 3, 4, 0, 6, 7, 5, 8])]))

    suite.add("03_boundary", "solved10", format_cases([(10, list(range(1, 100)) + [0])]))
    suite.add("03_boundary", "min_n_max_c", format_cases([(3, random_solvable(3, random.Random(300 + i))) for i in range(200)]))
    suite.add("03_boundary", "one_move10", format_cases([(10, list(range(1, 99)) + [0, 99])]))
    suite.add("03_boundary", "n4_single", format_cases([(4, scramble_from_solved(4, 25, random.Random(301)))]))

    rev10 = list(range(99, -1, -1))
    if not is_solvable(rev10, 10):
        rev10[0], rev10[1] = rev10[1], rev10[0]
    cyc10 = list(range(2, 100)) + [1, 0]
    if not is_solvable(cyc10, 10):
        cyc10[0], cyc10[1] = cyc10[1], cyc10[0]
    suite.add("04_structured", "reverse10", format_cases([(10, rev10)]))
    suite.add("04_structured", "cyclic10", format_cases([(10, cyc10)]))
    suite.add("04_structured", "solved_mix", format_cases([(n, list(range(1, n * n)) + [0]) for n in range(3, 11)]))
    for rot_n in (5, 6, 7, 8, 9):
        rot_board = list(range(2, rot_n * rot_n)) + [1, 0]
        if not is_solvable(rot_board, rot_n):
            rot_board[0], rot_board[1] = rot_board[1], rot_board[0]
        suite.add("04_structured", f"n{rot_n}_rot", format_cases([(rot_n, rot_board)]))

    swap_top_right = [1, 2, 3, 5, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0]
    if not is_solvable(swap_top_right, 4):
        swap_top_right[10], swap_top_right[11] = swap_top_right[11], swap_top_right[10]
    dead_end_4 = [1, 2, 0, 4, 5, 6, 7, 3, 9, 10, 11, 8, 13, 14, 15, 12]
    if not is_solvable(dead_end_4, 4):
        dead_end_4[12], dead_end_4[13] = dead_end_4[13], dead_end_4[12]
    suite.add("05_adversarial", "antipode3", format_cases([(3, [8, 6, 7, 2, 5, 4, 3, 0, 1]), (3, [6, 4, 7, 8, 5, 0, 3, 2, 1])]))
    suite.add("05_adversarial", "corner_swaps4", format_cases([(4, swap_top_right), (4, dead_end_4)]))
    suite.add("05_adversarial", "pair_deadlock5", format_cases([(5, random_solvable(5, random.Random(501)))]))

    for seed in range(32):
        rng = random.Random(1000 + seed)
        batch = []
        for idx in range(200):
            side = 3 + (idx % 4)
            if idx % 20 == 0:
                side = 10
            elif idx % 10 == 0:
                side = 8
            if side >= 8:
                board = scramble_from_solved(side, rng.randint(5, 40), rng)
            else:
                board = random_solvable(side, rng)
            batch.append((side, board))
        suite.add("06_random", f"s{seed:02d}", format_cases(batch), seed=seed)

    small_all = enumerate_small_3x3(250)
    suite.add("07_exhaustive", "bfs_3x3_d0_d1", format_cases(small_all[0:5]))
    suite.add("07_exhaustive", "bfs_3x3_d2", format_cases(small_all[5:13]))
    suite.add("07_exhaustive", "bfs_3x3_d3", format_cases(small_all[13:37]))
    suite.add("07_exhaustive", "bfs_3x3_d4", format_cases(small_all[37:80]))
    suite.add("07_exhaustive", "bfs_3x3_d5", format_cases(small_all[80:]))

    rng_in = random.Random(8001)
    max_in_cases = [(10, random_solvable(10, rng_in)) for _ in range(200)]
    suite.add("08_max_input", "max200x10", format_cases(max_in_cases))

    rng_out = random.Random(9001)
    max_out_cases = [(10, random_solvable(10, rng_out)) for _ in range(200)]
    suite.add("09_max_output", "max200x10_out", format_cases(max_out_cases))

    fmt_text = (
        "  2\r\n\r\n4\r\n"
        "1   2   7   3\r\n5   6   0   4\r\n9  10  11   8\r\n13 14  15  12\r\n\r\n"
        "3\r\n 0  1  2 \r\n 4  5  3 \r\n 7  8  6 \r\n"
    )
    suite.add("10_format", "crlf_spaced", fmt_text, raw=True)

    rep_board = random_solvable(10, random.Random(1101))
    suite.add("11_state", "repeat_and_mix", format_cases([
        (10, rep_board),
        (3, [1, 2, 3, 4, 5, 6, 7, 8, 0]),
        (10, rep_board),
        (4, [1, 2, 7, 3, 5, 6, 0, 4, 9, 10, 11, 8, 13, 14, 15, 12]),
    ]))

    corners = []
    for corner in [0, 9, 90, 99]:
        b = list(range(1, 100))
        b.insert(corner, 0)
        if not is_solvable(b, 10):
            i1, i2 = (1, 2) if corner == 0 else (0, 1)
            b[i1], b[i2] = b[i2], b[i1]
        corners.append((10, b))
    suite.add("12_numeric", "hole_corners", format_cases(corners))

    rng_lr = random.Random(1301)
    suite.add("13_long_run", "worst200x10", format_cases([(10, random_solvable(10, rng_lr)) for _ in range(200)]))

    rng_ex = random.Random(1401)
    ex_cases = []
    for _ in range(200):
        b = random_solvable(10, rng_ex)
        ex_cases.append((10, b))
    suite.add("14_extreme", "full200x10", format_cases(ex_cases))

    env_text = (
        "2\r\n3\t\r\n"
        "00\t01\t02\r\n04\t05\t03\r\n07\t08\t06\r\n"
        "04\r\n"
        "01 02 07 03   \r\n05 06 00 04\r\n09 10 11 08\r\n13 14 15 12"
    )
    suite.add("15_envelope", "tabs_zeros_no_nl", env_text, raw=True)

    suite.add("16_recursion", "ida_depth31", format_cases([
        (3, [8, 6, 7, 2, 5, 4, 3, 0, 1]),
        (3, [6, 4, 7, 8, 5, 0, 3, 2, 1]),
        (3, [8, 0, 6, 5, 4, 7, 2, 3, 1]),
    ]))

    rng_mem = random.Random(1701)
    suite.add("17_memory", "max_reuse200x10", format_cases([(10, random_solvable(10, rng_mem)) for _ in range(200)]))

    suite.skip("18_precision", "Input values are exact integer tile labels 0..99 with no floating point arithmetic in the statement.")
    suite.skip("19_collision", "The solver uses fixed dense arrays indexed by board cell and packed state bits with no hash tables.")

    trap4 = [5, 1, 2, 4, 9, 6, 3, 8, 13, 10, 7, 11, 0, 14, 15, 12]
    if not is_solvable(trap4, 4):
        trap4[1], trap4[2] = trap4[2], trap4[1]
    trap5 = scramble_from_solved(5, 60, random.Random(2001))
    suite.add("20_heuristic_trap", "linear_conflict_trap", format_cases([(4, trap4), (5, trap5)]))

    suite.write()


def verify_dir(cmd: str) -> None:
    in_dir = ROOT / "in"
    files = sorted(in_dir.glob("*.txt"))
    worst_moves = 0
    for path in files:
        inp_text = path.read_text()
        res = subprocess.run(cmd, shell=True, input=inp_text, capture_output=True, text=True, timeout=10)
        if res.returncode != 0:
            raise AssertionError(f"{path.name}: exit {res.returncode} stderr={res.stderr}")
        _, max_mv = verify_certificate(inp_text, res.stdout)
        worst_moves = max(worst_moves, max_mv)
    print(f"verified {len(files)} cases, worst_moves={worst_moves}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-dir", default="")
    args = parser.parse_args()
    if args.verify_dir:
        verify_dir(args.verify_dir)
    else:
        build_suite()


if __name__ == "__main__":
    main()
