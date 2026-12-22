#!/usr/bin/env python3
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite
from check import verify


def parse_board(text):
    tokens = text.split()
    rows = int(tokens[0])
    cols = int(tokens[1])
    cells = []
    for tok in tokens[2:]:
        for ch in tok:
            if ch in "012":
                cells.append(int(ch))
    assert len(cells) == rows * cols
    grid = [cells[r * cols : (r + 1) * cols] for r in range(rows)]
    return rows, cols, grid


def build_segments(rows, cols, grid):
    row_seg = [[-1] * cols for _ in range(rows)]
    col_seg = [[-1] * cols for _ in range(rows)]
    h_len = []
    h_par = []
    for r in range(rows):
        c = 0
        while c < cols:
            if grid[r][c] == 2:
                c += 1
                continue
            sid = len(h_len)
            length = 0
            parity = 0
            while c < cols and grid[r][c] != 2:
                row_seg[r][c] = sid
                length += 1
                parity ^= grid[r][c]
                c += 1
            h_len.append(length)
            h_par.append(parity)
    v_len = []
    v_par = []
    for c in range(cols):
        r = 0
        while r < rows:
            if grid[r][c] == 2:
                r += 1
                continue
            sid = len(v_len)
            length = 0
            parity = 0
            while r < rows and grid[r][c] != 2:
                col_seg[r][c] = sid
                length += 1
                parity ^= grid[r][c]
                r += 1
            v_len.append(length)
            v_par.append(parity)
    return row_seg, col_seg, h_len, h_par, v_len, v_par


def solve_gf2_rows(num_vars, eq_rows):
    pivots = []
    rank = 0
    rhs_mask = 1 << num_vars
    for col in range(num_vars):
        bit = 1 << col
        found = -1
        for r in range(rank, len(eq_rows)):
            if eq_rows[r] & bit:
                found = r
                break
        if found == -1:
            continue
        eq_rows[rank], eq_rows[found] = eq_rows[found], eq_rows[rank]
        pivot_row = eq_rows[rank]
        for r in range(rank + 1, len(eq_rows)):
            if eq_rows[r] & bit:
                eq_rows[r] ^= pivot_row
        pivots.append((rank, col))
        rank += 1
        if rank == num_vars:
            break
    for r in range(rank, len(eq_rows)):
        if eq_rows[r] & rhs_mask:
            raise AssertionError("unsolvable board encountered")
    sol = 0
    for r, col in reversed(pivots):
        row = eq_rows[r]
        rhs = 1 if (row & rhs_mask) else 0
        acc = (row & sol).bit_count() & 1
        if acc ^ rhs:
            sol |= 1 << col
    return sol


def solve_segment(rows, cols, grid):
    row_seg, col_seg, h_len, h_par, v_len, v_par = build_segments(rows, cols, grid)
    h_count = len(h_len)
    v_count = len(v_len)
    total = h_count + v_count
    eq_rows = [0] * total
    rhs_mask = 1 << total
    for h in range(h_count):
        if (h_len[h] & 1) == 0:
            eq_rows[h] |= 1 << h
        if h_par[h]:
            eq_rows[h] |= rhs_mask
    for v in range(v_count):
        idx = h_count + v
        if (v_len[v] & 1) == 0:
            eq_rows[idx] |= 1 << idx
        if v_par[v]:
            eq_rows[idx] |= rhs_mask
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 2:
                continue
            h = row_seg[r][c]
            v = h_count + col_seg[r][c]
            eq_rows[h] |= 1 << v
            eq_rows[v] |= 1 << h
    sol = solve_gf2_rows(total, eq_rows) if total > 0 else 0
    lines = []
    for r in range(rows):
        chars = []
        for c in range(cols):
            if grid[r][c] == 2:
                chars.append("0")
            else:
                h = row_seg[r][c]
                v = h_count + col_seg[r][c]
                flip = grid[r][c] ^ ((sol >> h) & 1) ^ ((sol >> v) & 1)
                chars.append("1" if flip else "0")
        lines.append("".join(chars))
    return "\n".join(lines) + "\n"


def solve_direct(rows, cols, grid):
    row_seg, col_seg, _, _, _, _ = build_segments(rows, cols, grid)
    cells = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] != 2]
    k = len(cells)
    if k == 0:
        return "\n".join("0" * cols for _ in range(rows)) + "\n"
    by_h = {}
    by_v = {}
    for idx, (r, c) in enumerate(cells):
        by_h.setdefault(row_seg[r][c], []).append(idx)
        by_v.setdefault(col_seg[r][c], []).append(idx)
    eq_rows = [0] * k
    rhs_mask = 1 << k
    for idx, (r, c) in enumerate(cells):
        mask = 1 << idx
        for other in by_h[row_seg[r][c]]:
            mask |= 1 << other
        for other in by_v[col_seg[r][c]]:
            mask |= 1 << other
        if grid[r][c] == 1:
            mask |= rhs_mask
        eq_rows[idx] = mask
    sol = solve_gf2_rows(k, eq_rows)
    out = [["0"] * cols for _ in range(rows)]
    for idx, (r, c) in enumerate(cells):
        if (sol >> idx) & 1:
            out[r][c] = "1"
    return "\n".join("".join(row) for row in out) + "\n"


def oracle(text):
    rows, cols, grid = parse_board(text)
    assert 1 <= rows <= 300 and 1 <= cols <= 300
    blocks = sum(1 for r in range(rows) for c in range(cols) if grid[r][c] == 2)
    assert blocks <= max(rows, cols)
    ans = solve_segment(rows, cols, grid)
    ok, msg = verify(rows, cols, grid, ans)
    assert ok, msg
    if rows * cols - blocks <= 120:
        direct_ans = solve_direct(rows, cols, grid)
        ok_d, msg_d = verify(rows, cols, grid, direct_ans)
        assert ok_d, msg_d
    return ans


def apply_flips(rows, cols, grid, flips):
    row_xor = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        c = 0
        while c < cols:
            if grid[r][c] == 2:
                c += 1
                continue
            start = c
            acc = 0
            while c < cols and grid[r][c] != 2:
                acc ^= flips[r][c]
                c += 1
            for k in range(start, c):
                row_xor[r][k] = acc
    col_xor = [[0] * cols for _ in range(rows)]
    for c in range(cols):
        r = 0
        while r < rows:
            if grid[r][c] == 2:
                r += 1
                continue
            start = r
            acc = 0
            while r < rows and grid[r][c] != 2:
                acc ^= flips[r][c]
                r += 1
            for k in range(start, r):
                col_xor[k][c] = acc
    board = [[2 if grid[r][c] == 2 else (row_xor[r][c] ^ col_xor[r][c] ^ flips[r][c]) for c in range(cols)] for r in range(rows)]
    return board


def make_solvable(rows, cols, block_set, rng, density=0.5):
    grid = [[2 if (r, c) in block_set else 0 for c in range(cols)] for r in range(rows)]
    flips = [[0 if (r, c) in block_set else (1 if rng.random() < density else 0) for c in range(cols)] for r in range(rows)]
    board = apply_flips(rows, cols, grid, flips)
    return board


def fmt(rows, cols, board, sep=" ", line_end="\n", row_suffix="", header_prefix="", header_suffix="", trailing_nl=True):
    header = f"{header_prefix}{rows}{sep}{cols}{header_suffix}{line_end}"
    body = line_end.join("".join(str(x) for x in row) + row_suffix for row in board)
    if trailing_nl:
        return header + body + line_end
    return header + body


def make_max_segment_blocks(rows, cols):
    blocks = set()
    limit = min(rows, cols) - 2
    for i in range(1, limit + 1):
        blocks.add((i, i))
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            if len(blocks) >= max(rows, cols):
                break
            if (r, c) in blocks:
                continue
            if (r - 1, c) in blocks or (r + 1, c) in blocks or (r, c - 1) in blocks or (r, c + 1) in blocks:
                continue
            blocks.add((r, c))
        if len(blocks) >= max(rows, cols):
            break
    return blocks


def trace_sample():
    sample = "2 3\n011\n121\n"
    rows, cols, grid = parse_board(sample)
    row_seg, col_seg, h_len, h_par, v_len, v_par = build_segments(rows, cols, grid)
    print(f"Grid: {rows}x{cols}")
    for r in range(rows):
        print(f"  row {r}: {''.join(str(x) for x in grid[r])}")
    print("Horizontal segments:")
    for h in range(len(h_len)):
        cells = [(r, c) for r in range(rows) for c in range(cols) if row_seg[r][c] == h]
        diag = (h_len[h] & 1) ^ 1
        print(f"  h{h}: cells={cells} len={h_len[h]} diag={diag} rhs={h_par[h]}")
    print("Vertical segments:")
    for v in range(len(v_len)):
        cells = [(r, c) for r in range(rows) for c in range(cols) if col_seg[r][c] == v]
        diag = (v_len[v] & 1) ^ 1
        print(f"  v{v}: cells={cells} len={v_len[v]} diag={diag} rhs={v_par[v]}")
    h_count = len(h_len)
    v_count = len(v_len)
    total = h_count + v_count
    eq_rows = [0] * total
    rhs_mask = 1 << total
    for h in range(h_count):
        if (h_len[h] & 1) == 0:
            eq_rows[h] |= 1 << h
        if h_par[h]:
            eq_rows[h] |= rhs_mask
    for v in range(v_count):
        idx = h_count + v
        if (v_len[v] & 1) == 0:
            eq_rows[idx] |= 1 << idx
        if v_par[v]:
            eq_rows[idx] |= rhs_mask
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 2:
                continue
            h = row_seg[r][c]
            v = h_count + col_seg[r][c]
            eq_rows[h] |= 1 << v
            eq_rows[v] |= 1 << h
    sol = solve_gf2_rows(total, eq_rows)
    r_bits = [(sol >> h) & 1 for h in range(h_count)]
    c_bits = [(sol >> (h_count + v)) & 1 for v in range(v_count)]
    print(f"Solved R = {r_bits}, C = {c_bits}")
    ans = solve_segment(rows, cols, grid)
    print("Reconstructed flips:")
    for line in ans.splitlines():
        print(f"  {line}")
    ok, msg = verify(rows, cols, grid, ans)
    print(f"Verify: {ok} ({msg})")


def main():
    if "--trace" in sys.argv:
        trace_sample()
        return

    rng = random.Random(20261222)
    suite = Suite(
        "JZPLIT2",
        oracle,
        HERE,
        level=2,
        min_random_seeds=36,
        max_input_bytes=90308,
        max_output_bytes=90300,
    )

    suite.sample("2 3\n011\n121\n")

    suite.add("02_tiny", "1x1_on", "1 1\n0\n")
    suite.add("02_tiny", "1x1_off", "1 1\n1\n")
    suite.add("02_tiny", "1x1_block", "1 1\n2\n")
    suite.add("02_tiny", "1x2_open_off", "1 2\n11\n")
    suite.add("02_tiny", "1x2_one_block", "1 2\n21\n")
    suite.add("02_tiny", "2x1_one_block", "2 1\n1\n2\n")
    suite.add("02_tiny", "2x2_zeros", "2 2\n00\n00\n")
    suite.add("02_tiny", "2x2_ones", "2 2\n11\n11\n")
    suite.add("02_tiny", "2x2_diag_blocks", "2 2\n21\n12\n")

    suite.add("03_boundary", "1x300_open", fmt(1, 300, make_solvable(1, 300, set(), rng, 0.5)))
    suite.add("03_boundary", "1x300_all_blocks", fmt(1, 300, [[2] * 300]))
    alt_blocks_1x300 = {(0, c) for c in range(0, 300, 2)}
    suite.add("03_boundary", "1x300_alt_blocks", fmt(1, 300, make_solvable(1, 300, alt_blocks_1x300, rng, 0.6)))
    suite.add("03_boundary", "300x1_open", fmt(300, 1, make_solvable(300, 1, set(), rng, 0.4)))
    almost_all = {(r, 0) for r in range(299)}
    suite.add("03_boundary", "300x1_one_light", fmt(300, 1, make_solvable(300, 1, almost_all, rng, 1.0)))
    alt_blocks_300x1 = {(r, 0) for r in range(1, 300, 2)}
    suite.add("03_boundary", "300x1_alt_blocks", fmt(300, 1, make_solvable(300, 1, alt_blocks_300x1, rng, 0.5)))
    b_2x300 = {(0, c) for c in range(0, 300, 2)} | {(1, c) for c in range(1, 300, 2)}
    suite.add("03_boundary", "2x300_max_blocks", fmt(2, 300, make_solvable(2, 300, b_2x300, rng, 0.5)))
    b_300x2 = {(r, 0) for r in range(0, 300, 2)} | {(r, 1) for r in range(1, 300, 2)}
    suite.add("03_boundary", "300x2_max_blocks", fmt(300, 2, make_solvable(300, 2, b_300x2, rng, 0.5)))
    suite.add("03_boundary", "3x3_rank_deficient", "3 3\n111\n111\n111\n")

    suite.add("04_structured", "10x10_zeros", fmt(10, 10, [[0] * 10 for _ in range(10)]))
    checker = [[(r + c) & 1 for c in range(10)] for r in range(10)]
    suite.add("04_structured", "10x10_checker", fmt(10, 10, checker))
    diag12 = {(i, i) for i in range(12)}
    suite.add("04_structured", "12x12_diag_blocks", fmt(12, 12, make_solvable(12, 12, diag12, rng, 0.5)))
    anti12 = {(i, 11 - i) for i in range(12)}
    suite.add("04_structured", "12x12_antidiag_blocks", fmt(12, 12, make_solvable(12, 12, anti12, rng, 0.5)))
    full_row = {(5, c) for c in range(12)}
    suite.add("04_structured", "12x12_split_row", fmt(12, 12, make_solvable(12, 12, full_row, rng, 0.45)))
    full_col = {(r, 6) for r in range(12)}
    suite.add("04_structured", "12x12_split_col", fmt(12, 12, make_solvable(12, 12, full_col, rng, 0.55)))
    corner_iso = {(0, 2), (1, 2), (2, 0), (2, 1), (2, 2)}
    suite.add("04_structured", "15x15_corner_iso", fmt(15, 15, make_solvable(15, 15, corner_iso, rng, 0.5)))

    suite.add("05_adversarial", "300x300_open_dense", fmt(300, 300, make_solvable(300, 300, set(), rng, 0.5)))
    suite.add("05_adversarial", "299x299_open_odd", fmt(299, 299, make_solvable(299, 299, set(), rng, 0.5)))
    max_seg_blocks = make_max_segment_blocks(300, 300)
    assert len(max_seg_blocks) == 300
    suite.add("05_adversarial", "300x300_max_segments", fmt(300, 300, make_solvable(300, 300, max_seg_blocks, rng, 0.5)))
    cross_blocks = {(150, c) for c in range(150)} | {(r, 150) for r in range(150)}
    suite.add("05_adversarial", "300x300_cross_split", fmt(300, 300, make_solvable(300, 300, cross_blocks, rng, 0.4)))
    odd_rect_blocks = make_max_segment_blocks(299, 300)
    suite.add("05_adversarial", "299x300_odd_even", fmt(299, 300, make_solvable(299, 300, odd_rect_blocks, rng, 0.5)))
    cluster_blocks = {(100, c) for c in range(100, 200)} | {(r, 100) for r in range(100, 200)} | {(r, 199) for r in range(100, 200)}
    suite.add("05_adversarial", "300x300_box_blocks", fmt(300, 300, make_solvable(300, 300, cluster_blocks, rng, 0.5)))

    def make_random(local_rng, _per_seed):
        if local_rng.random() < 0.55:
            rows = local_rng.randint(3, 15)
            cols = local_rng.randint(3, 15)
        else:
            rows = local_rng.randint(16, 40)
            cols = local_rng.randint(16, 40)
        max_b = max(rows, cols)
        b_count = local_rng.randint(0, max_b)
        b_count = min(b_count, rows * cols)
        positions = [(r, c) for r in range(rows) for c in range(cols)]
        blocks = set(local_rng.sample(positions, b_count))
        density = local_rng.choice([0.1, 0.25, 0.5, 0.75, 0.9])
        return fmt(rows, cols, make_solvable(rows, cols, blocks, local_rng, density))

    suite.random_cases(make_random, seeds=36, per_seed=1)

    def make_exhaustive():
        for label_prefix, block_pos in [("b00", (0, 0)), ("b01", (0, 1))]:
            open_cells = [(r, c) for r in range(2) for c in range(2) if (r, c) != block_pos]
            for mask in range(8):
                grid = [[0, 0], [0, 0]]
                grid[block_pos[0]][block_pos[1]] = 2
                for bit_idx, (r, c) in enumerate(open_cells):
                    grid[r][c] = (mask >> bit_idx) & 1
                yield f"{label_prefix}_m{mask}", fmt(2, 2, grid)

    suite.exhaustive_cases(make_exhaustive)

    max_in_blocks = set()
    for i in range(1, 299):
        max_in_blocks.add((i, i))
    max_in_blocks.add((1, 297))
    max_in_blocks.add((297, 1))
    suite.add("08_max_input", "300x300_300blocks", fmt(300, 300, make_solvable(300, 300, max_in_blocks, rng, 0.5)))

    suite.add("09_max_output", "300x300_dense_out", fmt(300, 300, make_solvable(300, 300, set(), rng, 0.7)))

    fmt_board = make_solvable(5, 6, {(1, 2), (3, 4)}, rng, 0.5)
    suite.add("10_format", "spare_spaces", fmt(5, 6, fmt_board, sep="   ", header_prefix="  ", header_suffix="  ", row_suffix="  "))
    suite.add("10_format", "blank_lines", "\n\n" + fmt(5, 6, fmt_board, line_end="\n\n"))

    suite.add("11_state", "300x300_all_ones", fmt(300, 300, [[1] * 300 for _ in range(300)]))
    suite.add("11_state", "300x300_all_zeros", fmt(300, 300, [[0] * 300 for _ in range(300)]))
    one_center = [[0] * 300 for _ in range(300)]
    one_center[150][150] = 1
    suite.add("11_state", "300x300_single_one", fmt(300, 300, one_center))

    corners_only = [[0] * 300 for _ in range(300)]
    corners_only[0][0] = 1
    corners_only[0][299] = 1
    corners_only[299][0] = 1
    corners_only[299][299] = 1
    suite.add("12_numeric", "300x300_corners", fmt(300, 300, corners_only))
    iso_center_blocks = {(149, 150), (151, 150), (150, 149), (150, 151)}
    iso_board = [[2 if (r, c) in iso_center_blocks else 0 for c in range(300)] for r in range(300)]
    iso_board[150][150] = 1
    suite.add("12_numeric", "300x300_isolated_one", fmt(300, 300, iso_board))
    suite.add("12_numeric", "299x299_all_ones", fmt(299, 299, [[1] * 299 for _ in range(299)]))

    row0_blocks = {(0, c) for c in range(300)}
    suite.add("13_long_run", "300x300_row0_blocked", fmt(300, 300, make_solvable(300, 300, row0_blocks, rng, 0.5)))
    col0_blocks = {(r, 0) for r in range(300)}
    suite.add("13_long_run", "300x300_col0_blocked", fmt(300, 300, make_solvable(300, 300, col0_blocks, rng, 0.5)))

    ext_blocks = {(i, i) for i in range(1, 299)} | {(1, 3), (3, 1)}
    ext_board = make_solvable(300, 300, ext_blocks, rng, 0.5)
    _, _, h_l, _, v_l, _ = build_segments(300, 300, ext_board)
    assert len(h_l) == 600 and len(v_l) == 600, f"expected 600+600, got {len(h_l)}+{len(v_l)}"
    suite.add("14_extreme", "300x300_1200_segs", fmt(300, 300, ext_board))

    env_board = make_solvable(4, 5, {(1, 1), (2, 3)}, rng, 0.5)
    suite.add("15_envelope", "crlf_tabs_spaces", fmt(4, 5, env_board, sep="\t", line_end="\r\n", row_suffix=" \t"))
    suite.add("15_envelope", "leading_zeros", fmt(4, 5, env_board, header_prefix="00", sep=" 00"))
    suite.add("15_envelope", "no_trailing_nl", fmt(4, 5, env_board, trailing_nl=False), expected=oracle(fmt(4, 5, env_board)), raw=True)

    suite.skip("16_recursion", "Grid puzzle has no tree, graph depth, or recursive structure; solver is iterative.")

    mem_blocks = {(i, i) for i in range(1, 299)} | {(2, 5), (5, 2)}
    mem_board = make_solvable(300, 300, mem_blocks, rng, 0.5)
    _, _, h_m, _, v_m, _ = build_segments(300, 300, mem_board)
    assert len(h_m) + len(v_m) == 1200
    suite.add("17_memory", "300x300_max_matrix", fmt(300, 300, mem_board))

    suite.skip("18_precision", "Statement uses binary states modulo two only, with no floats or rounding.")
    suite.skip("19_collision", "Matrix indexing uses dense integer segment IDs with no hashing or key lookups.")

    trap1 = [[0, 1, 0, 0], [1, 1, 0, 1], [0, 0, 1, 1], [1, 0, 1, 0]]
    trap1_flips = [[1 if trap1[r][c] == 1 else 0 for c in range(4)] for r in range(4)]
    trap1_board = apply_flips(4, 4, [[0] * 4 for _ in range(4)], trap1_flips)
    ok_naive, _ = verify(4, 4, trap1_board, "\n".join("".join("1" if trap1_board[r][c] == 1 else "0" for c in range(4)) for r in range(4)) + "\n")
    assert not ok_naive
    suite.add("20_heuristic_trap", "naive_flip_ones_fails", fmt(4, 4, trap1_board))

    trap2_blocks = {(1, 1), (2, 2)}
    trap2_board = make_solvable(6, 6, trap2_blocks, random.Random(77), 0.5)
    ok_naive2, _ = verify(6, 6, trap2_board, "\n".join("".join("1" if trap2_board[r][c] == 1 else "0" for c in range(6)) for r in range(6)) + "\n")
    assert not ok_naive2
    suite.add("20_heuristic_trap", "greedy_blocks_fail", fmt(6, 6, trap2_board))

    report = suite.write()
    print(f"generated {report['case_count']} cases, unique={report['unique_inputs']}, seeds={report['random_seed_count']}")


if __name__ == "__main__":
    main()
