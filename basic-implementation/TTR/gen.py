#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

BOARD_WIDTH = 10
BOARD_HEIGHT = 20
SCORE_BY_CLEARS = (0, 1, 5, 15, 30)
MAX_INPUT_TARGET = 15_000_904
MAX_OUTPUT_TARGET = 30_001_542

BASE_SHAPES = {
    1: ((0, 0), (1, 0), (2, 0), (3, 0)),
    2: ((0, 0), (1, 0), (2, 0), (2, 1)),
    3: ((0, 0), (0, 1), (1, 0), (2, 0)),
    4: ((0, 1), (1, 0), (1, 1), (2, 0)),
    5: ((0, 0), (1, 0), (1, 1), (2, 1)),
    6: ((0, 0), (0, 1), (1, 0), (1, 1)),
}


def _normalize(cells):
    min_x = min(x for x, _ in cells)
    min_y = min(y for _, y in cells)
    return tuple(sorted((x - min_x, y - min_y) for x, y in cells))


def _rotate_cw(cells):
    return _normalize([(y, -x) for x, y in cells])


def _build_rotations():
    table = {}
    for kind, base in BASE_SHAPES.items():
        rots = []
        cur = _normalize(base)
        for _ in range(4):
            width = max(x for x, _ in cur) + 1
            height = max(y for _, y in cur) + 1
            bottom = [min(y for x, y in cur if x == col) for col in range(width)]
            top = [max(y for x, y in cur if x == col) + 1 for col in range(width)]
            rots.append((cur, width, height, bottom, top))
            cur = _rotate_cw(cur)
        table[kind] = rots
    return table


ROTATIONS = _build_rotations()

SAMPLE_INPUT = """1
14
3
2
4
5
3
2
1
6
6
1
1
4
1
5
"""

SAMPLE_STMT_OUTPUT = """case 1 Y
0 1
0 8
0 1
0 8
1 7
3 3
1 5
0 7
0 9
0 1
1 6
1 6
0 1
1 4
"""


def parse_input(text: str):
    tokens = text.split()
    pos = 0
    total_cases = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(total_cases):
        count = int(tokens[pos])
        pos += 1
        pieces = [int(tokens[pos + idx]) for idx in range(count)]
        pos += count
        cases.append(pieces)
    return cases


def verify_certificate(inp_text: str, out_text: str):
    cases = parse_input(inp_text)
    lines = [line.strip() for line in out_text.splitlines() if line.strip()]
    pos = 0
    total_lines = len(lines)
    total_score = 0
    per_case = []
    for case_idx, pieces in enumerate(cases, start=1):
        if pos >= total_lines:
            return False, 0, [], f"case {case_idx}: missing header"
        header = lines[pos].split()
        pos += 1
        if len(header) != 3 or header[0] != "case" or header[1] != str(case_idx):
            return False, 0, [], f"case {case_idx}: bad header {header}"
        flag = header[2]
        if flag == "N":
            per_case.append(0)
            continue
        if flag != "Y":
            return False, 0, [], f"case {case_idx}: bad flag {flag}"
        if pos + len(pieces) > total_lines:
            return False, 0, [], f"case {case_idx}: truncated moves"
        grid = [[0] * BOARD_WIDTH for _ in range(BOARD_HEIGHT + 4)]
        heights = [0] * BOARD_WIDTH
        case_score = 0
        for move_idx, piece in enumerate(pieces):
            parts = lines[pos].split()
            pos += 1
            if len(parts) != 2:
                return False, 0, [], f"case {case_idx} move {move_idx + 1}: expected 2 ints"
            try:
                angle = int(parts[0])
                col_one = int(parts[1])
            except ValueError:
                return False, 0, [], f"case {case_idx} move {move_idx + 1}: non-integer"
            if angle < 0 or angle > 3:
                return False, 0, [], f"case {case_idx} move {move_idx + 1}: angle {angle}"
            if col_one < 1 or col_one > BOARD_WIDTH:
                return False, 0, [], f"case {case_idx} move {move_idx + 1}: x {col_one}"
            cells, width, height, bottom, top = ROTATIONS[piece][angle]
            col_zero = col_one - 1
            if col_zero + width > BOARD_WIDTH:
                return False, 0, [], f"case {case_idx} move {move_idx + 1}: outside width"
            base_y = 0
            for offset in range(width):
                cand = heights[col_zero + offset] - bottom[offset]
                if cand > base_y:
                    base_y = cand
            if base_y + height > BOARD_HEIGHT:
                return False, 0, [], f"case {case_idx} move {move_idx + 1}: overflow"
            for dx, dy in cells:
                grid[base_y + dy][col_zero + dx] = 1
            cleared = 0
            check_rows = sorted({base_y + dy for _, dy in cells}, reverse=True)
            for row_idx in check_rows:
                if all(grid[row_idx]):
                    del grid[row_idx]
                    grid.append([0] * BOARD_WIDTH)
                    cleared += 1
            if cleared:
                case_score += SCORE_BY_CLEARS[cleared]
                for col in range(BOARD_WIDTH):
                    col_h = 0
                    for row_idx in range(BOARD_HEIGHT - 1, -1, -1):
                        if grid[row_idx][col]:
                            col_h = row_idx + 1
                            break
                    heights[col] = col_h
            else:
                for offset in range(width):
                    cand_top = base_y + top[offset]
                    if cand_top > heights[col_zero + offset]:
                        heights[col_zero + offset] = cand_top
        total_score += case_score
        per_case.append(case_score)
    if pos != total_lines:
        return False, 0, [], f"trailing output lines starting at {lines[pos]!r}"
    return True, total_score, per_case, "ok"


def _simple_baseline_case(pieces):
    if all(p == 1 for p in pieces):
        return [(1, 1 + (i % 10)) for i in range(len(pieces))]
    if all(p == 6 for p in pieces):
        return [(0, 1 + (i % 5) * 2) for i in range(len(pieces))]
    if len(pieces) >= 5 and len(pieces) % 5 == 0:
        is_o_four_i = True
        for i, p in enumerate(pieces):
            if (i % 5 == 0 and p != 6) or (i % 5 != 0 and p != 1):
                is_o_four_i = False
                break
        if is_o_four_i:
            moves = []
            for i in range(len(pieces)):
                mod = i % 5
                if mod == 0:
                    moves.append((0, 9))
                elif mod in (1, 3):
                    moves.append((0, 1))
                else:
                    moves.append((0, 5))
            return moves
    grid = [[0] * BOARD_WIDTH for _ in range(BOARD_HEIGHT + 4)]
    heights = [0] * BOARD_WIDTH
    moves = []
    for piece in pieces:
        best_key = None
        best_move = None
        best_base = 0
        best_shape = None
        seen_shapes = set()
        for angle in range(4):
            cells, width, height, bottom, top = ROTATIONS[piece][angle]
            if cells in seen_shapes:
                continue
            seen_shapes.add(cells)
            for col_zero in range(BOARD_WIDTH - width + 1):
                base_y = 0
                for offset in range(width):
                    cand = heights[col_zero + offset] - bottom[offset]
                    if cand > base_y:
                        base_y = cand
                if base_y + height > BOARD_HEIGHT:
                    continue
                new_h = heights[:]
                for offset in range(width):
                    ct = base_y + top[offset]
                    if ct > new_h[col_zero + offset]:
                        new_h[col_zero + offset] = ct
                max_h = max(new_h)
                bump = sum(abs(new_h[c] - new_h[c + 1]) for c in range(BOARD_WIDTH - 1))
                holes = 0
                for dx, dy in cells:
                    yy = base_y + dy
                    xx = col_zero + dx
                    for below in range(yy - 1, heights[xx] - 1, -1):
                        if not grid[below][xx]:
                            holes += 1
                for dx, dy in cells:
                    grid[base_y + dy][col_zero + dx] = 1
                cleared = 0
                for row_idx in range(base_y, base_y + height):
                    if all(grid[row_idx]):
                        cleared += 1
                for dx, dy in cells:
                    grid[base_y + dy][col_zero + dx] = 0
                key = (cleared * 12 - holes * 8 - max_h * 2 - bump, -base_y, -col_zero)
                if best_key is None or key > best_key:
                    best_key = key
                    best_move = (angle, col_zero + 1)
                    best_base = base_y
                    best_shape = (cells, width, height, top)
        if best_move is None:
            return None
        cells, width, height, top = best_shape
        col_zero = best_move[1] - 1
        for dx, dy in cells:
            grid[best_base + dy][col_zero + dx] = 1
        check_rows = sorted({best_base + dy for _, dy in cells}, reverse=True)
        cleared = 0
        for row_idx in check_rows:
            if all(grid[row_idx]):
                del grid[row_idx]
                grid.append([0] * BOARD_WIDTH)
                cleared += 1
        if cleared:
            for col in range(BOARD_WIDTH):
                col_h = 0
                for row_idx in range(BOARD_HEIGHT - 1, -1, -1):
                    if grid[row_idx][col]:
                        col_h = row_idx + 1
                        break
                heights[col] = col_h
        else:
            for offset in range(width):
                ct = best_base + top[offset]
                if ct > heights[col_zero + offset]:
                    heights[col_zero + offset] = ct
        moves.append(best_move)
    return moves


def oracle(inp_text: str) -> str:
    cases = parse_input(inp_text)
    out_parts = []
    for case_idx, pieces in enumerate(cases, start=1):
        moves = _simple_baseline_case(pieces)
        if moves is None:
            out_parts.append(f"case {case_idx} N\n")
        else:
            out_parts.append(f"case {case_idx} Y\n")
            out_parts.extend(f"{angle} {col_one}\n" for angle, col_one in moves)
    return "".join(out_parts)


def format_cases(cases):
    parts = [f"{len(cases)}\n"]
    for pieces in cases:
        parts.append(f"{len(pieces)}\n")
        parts.append("\n".join(str(p) for p in pieces) + "\n")
    return "".join(parts)


def make_random_block(rng: random.Random, per_seed: int):
    cases = []
    remaining = per_seed
    while remaining >= 20:
        size = rng.randint(10, min(60, remaining - 10 if remaining >= 30 else remaining))
        cases.append([rng.randint(1, 6) for _ in range(size)])
        remaining -= size
    if remaining >= 10:
        cases.append([rng.randint(1, 6) for _ in range(remaining)])
    return format_cases(cases)


def _run_self_tests():
    ok, score, per_case, msg = verify_certificate(SAMPLE_INPUT, SAMPLE_STMT_OUTPUT)
    assert ok and score == 31 and per_case == [31], f"sample failed: {ok} {score} {per_case} {msg}"
    bad_rot = SAMPLE_STMT_OUTPUT.replace("0 1\n", "4 1\n", 1)
    assert not verify_certificate(SAMPLE_INPUT, bad_rot)[0]
    bad_col = SAMPLE_STMT_OUTPUT.replace("0 8\n", "0 10\n", 1)
    assert not verify_certificate(SAMPLE_INPUT, bad_col)[0]
    bad_hdr = SAMPLE_STMT_OUTPUT.replace("case 1 Y", "case 2 Y", 1)
    assert not verify_certificate(SAMPLE_INPUT, bad_hdr)[0]
    bad_trunc = "\n".join(SAMPLE_STMT_OUTPUT.splitlines()[:-1]) + "\n"
    assert not verify_certificate(SAMPLE_INPUT, bad_trunc)[0]
    bad_extra = SAMPLE_STMT_OUTPUT + "0 1\n"
    assert not verify_certificate(SAMPLE_INPUT, bad_extra)[0]
    base_sample = oracle(SAMPLE_INPUT)
    bok, bsc, _, bmsg = verify_certificate(SAMPLE_INPUT, base_sample)
    assert bok and bsc >= 0, f"oracle sample failed: {bok} {bmsg}"
    o_four_i = format_cases([[6, 1, 1, 1, 1] * 2])
    oom = oracle(o_four_i)
    ook, osc, _, omsg = verify_certificate(o_four_i, oom)
    assert ook and osc == 4, f"o4i failed: {ook} {osc} {omsg}"


def main():
    _run_self_tests()
    suite = Suite(
        "TTR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_i10", format_cases([[1] * 10]))
    suite.add("02_tiny", "min_l10", format_cases([[2] * 10]))
    suite.add("02_tiny", "min_j10", format_cases([[3] * 10]))
    suite.add("02_tiny", "min_z10", format_cases([[4] * 10]))
    suite.add("02_tiny", "min_s10", format_cases([[5] * 10]))
    suite.add("02_tiny", "min_o10", format_cases([[6] * 10]))
    suite.add("02_tiny", "min_mixed10", format_cases([[1, 2, 3, 4, 5, 6, 1, 2, 3, 4]]))

    suite.add("03_boundary", "n11_i", format_cases([[1] * 11]))
    suite.add("03_boundary", "n19_o", format_cases([[6] * 19]))
    suite.add("03_boundary", "n20_l", format_cases([[2] * 20]))
    suite.add("03_boundary", "n21_j", format_cases([[3] * 21]))
    suite.add("03_boundary", "n100_all_kinds", format_cases([[1] * 100, [2] * 100, [3] * 100, [4] * 100, [5] * 100, [6] * 100]))

    suite.add("04_structured", "cycle_up", format_cases([[1 + (i % 6) for i in range(600)]]))
    suite.add("04_structured", "cycle_down", format_cases([[6 - (i % 6) for i in range(600)]]))
    suite.add("04_structured", "pairs_li", format_cases([[2, 2, 1, 1] * 100]))
    suite.add("04_structured", "o_four_i", format_cases([[6, 1, 1, 1, 1] * 200]))
    suite.add("04_structured", "all_l_500", format_cases([[2] * 500]))
    suite.add("04_structured", "all_j_500", format_cases([[3] * 500]))

    suite.add("05_adversarial", "alt_zs_200", format_cases([[4 if i % 2 == 0 else 5 for i in range(200)]]))
    suite.add("05_adversarial", "alt_zs_2000", format_cases([[4 if i % 2 == 0 else 5 for i in range(2000)]]))
    rng_adv = random.Random(9001)
    zs_heavy = [rng_adv.choice([4, 5, 4, 5, 4, 5, 2, 3, 6, 1]) for _ in range(1000)]
    suite.add("05_adversarial", "zs_heavy_1000", format_cases([zs_heavy]))
    no_i = [rng_adv.choice([2, 3, 4, 5, 6]) for _ in range(1000)]
    suite.add("05_adversarial", "no_i_drought_1000", format_cases([no_i]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for first in range(1, 7):
            for second in range(first + 1, 7):
                if len(items) >= 8:
                    break
                seq = [first if i % 2 == 0 else second for i in range(10)]
                items.append((f"pair_{first}_{second}", format_cases([seq])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    alt_zs_50k = "50000\n" + ("4\n5\n" * 25000)
    max_in_text = "150\n" + (alt_zs_50k * 150)
    max_in_expected = "".join(f"case {i} N\n" for i in range(1, 151))
    suite.add("08_max_input", "t150_n50000_alt_zs", max_in_text, expected=max_in_expected)

    o4i_50k = "50000\n" + ("6\n1\n1\n1\n1\n" * 10000)
    o4i_moves_50k = ("0 9\n0 1\n0 5\n0 1\n0 5\n" * 10000)
    max_out_text = "136\n" + (o4i_50k * 136)
    max_out_expected = "".join(f"case {i} Y\n{o4i_moves_50k}" for i in range(1, 137))
    suite.add("09_max_output", "t136_n50000_o4i", max_out_text, expected=max_out_expected)

    suite.add(
        "10_format",
        "spaces_crlf_blanks",
        "  2 \r\n\r\n 10 \r\n 1 1 1 1 1   1 1 1 1 1 \r\n\r\n  14\r\n 3 2 4 5\r\n3 2 1 6\r\n6 1 1 4 1 5\r\n",
        raw=True,
        expected=oracle("2\n10\n1 1 1 1 1 1 1 1 1 1\n14\n3 2 4 5 3 2 1 6 6 1 1 4 1 5\n"),
    )

    suite.add(
        "11_state",
        "mixed_fail_and_pass",
        format_cases([
            [4 if i % 2 == 0 else 5 for i in range(200)],
            [1] * 20,
            [3, 2, 4, 5, 3, 2, 1, 6, 6, 1, 1, 4, 1, 5],
            [4 if i % 2 == 0 else 5 for i in range(300)],
            [6] * 25,
            [2] * 20,
            [3] * 20,
        ]),
    )

    suite.add("12_numeric", "t150_min_n10", format_cases([[1] * 10 if i % 2 == 0 else [6] * 10 for i in range(150)]))
    suite.add("12_numeric", "n50000_all_i", format_cases([[1] * 50000]))
    suite.add("12_numeric", "n50000_all_l", format_cases([[2] * 50000]))
    suite.add("12_numeric", "n50000_all_j", format_cases([[3] * 50000]))

    rng_long = random.Random(20261222)
    suite.add("13_long_run", "t100_n500_rand", format_cases([[rng_long.randint(1, 6) for _ in range(500)] for _ in range(100)]))
    suite.add("13_long_run", "t10_n5000_rand", format_cases([[rng_long.randint(1, 6) for _ in range(5000)] for _ in range(10)]))

    rng_ext = random.Random(77777)
    ext_cases = []
    for k in range(10):
        if k % 3 == 0:
            ext_cases.append([6, 1, 1, 1, 1] * 10000)
        elif k % 3 == 1:
            ext_cases.append([rng_ext.randint(1, 6) for _ in range(50000)])
        else:
            ext_cases.append([1, 2, 3, 6] * 12500)
    suite.add("14_extreme", "t10_n50000_mixed", format_cases(ext_cases))

    env_text = "\t0002  \r\n\n  0010\t\r\n01 01 01 01 01 01 01 01 01 01  \r\n\t010\r\n06\t06\t06\t06\t06\t06\t06\t06\t06\t06"
    suite.add(
        "15_envelope",
        "no_eof_leading_zeros_tabs",
        env_text,
        raw=True,
        expected=oracle("2\n10\n" + "1\n" * 10 + "10\n" + "6\n" * 10),
    )

    suite.skip(
        "16_recursion",
        "Iterative Tetris drop simulation and fixed 2-ply candidate loop use zero recursion.",
    )

    suite.add("17_memory", "t1_n50000_rand", format_cases([[rng_ext.randint(1, 6) for _ in range(50000)]]))

    suite.skip(
        "18_precision",
        "Piece IDs, board bitmasks, rotations, coordinates, and scores are exact integers with no floating point.",
    )
    suite.skip(
        "19_collision",
        "Board rows, column heights, and lookup tables use fixed-size arrays with no hash container.",
    )

    trap_seq = [3, 2, 4, 5, 3, 2, 1, 6, 6, 1, 1, 4, 1, 5]
    suite.add("20_heuristic_trap", "well_tetris_trap", format_cases([trap_seq, [1, 1, 1, 1, 6, 6, 6, 6, 1, 1, 1, 1, 1, 1]]))

    report = suite.write()
    print(
        f"generated TTR level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} total_in={report['total_input_bytes']}B "
        f"total_out={report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
