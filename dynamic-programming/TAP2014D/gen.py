#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import random
import sys
from decimal import Decimal, ROUND_HALF_EVEN, getcontext
from functools import lru_cache

getcontext().prec = 80

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = len("200\n") + 200 * (len("8 1000000000\n") + 8 * len("0 0 0 0 0 0 0 0\n"))
MAX_OUTPUT_BYTES = 200 * len("0.00000\n")
FIVE_PLACES = Decimal("0.00001")
ZERO = Decimal(0)
ONE = Decimal(1)


def _row_transitions(row_bits, occ_mask, col_count):
    out = []

    def dfs(col_idx, next_mask, horiz_count, vert_count):
        if col_idx == col_count:
            out.append((next_mask, horiz_count, vert_count))
            return
        bit = 1 << col_idx
        if (row_bits & bit) or (occ_mask & bit):
            dfs(col_idx + 1, next_mask, horiz_count, vert_count)
            return
        if col_idx + 1 < col_count:
            next_bit = 1 << (col_idx + 1)
            if not (row_bits & next_bit) and not (occ_mask & next_bit):
                dfs(col_idx + 2, next_mask, horiz_count + 1, vert_count)
        dfs(col_idx + 1, next_mask | bit, horiz_count, vert_count + 1)

    dfs(0, 0, 0, 0)
    return out


def solve_board_row_transfer(grid):
    row_count = len(grid)
    col_count = len(grid[0])
    dp = {0: (1, 0)}
    for r in range(row_count):
        occ_mask = 0
        for c in range(col_count):
            if grid[r][c]:
                occ_mask |= 1 << c
        next_occ = (1 << col_count) - 1
        if r + 1 < row_count:
            next_occ = 0
            for c in range(col_count):
                if grid[r + 1][c]:
                    next_occ |= 1 << c
        ndp = {}
        for row_bits, (ways, vsum) in dp.items():
            if row_bits & occ_mask:
                continue
            for nmask, _hc, vc in _row_transitions(row_bits, occ_mask, col_count):
                if nmask & next_occ:
                    continue
                prev = ndp.get(nmask)
                add_v = vsum + ways * vc
                if prev is None:
                    ndp[nmask] = (ways, add_v)
                else:
                    ndp[nmask] = (prev[0] + ways, prev[1] + add_v)
        dp = ndp
    return dp.get(0, (0, 0))


def solve_board_backtrack(grid):
    row_count = len(grid)
    col_count = len(grid[0])
    used = [[grid[r][c] != 0 for c in range(col_count)] for r in range(row_count)]

    def dfs(pos, vert_used):
        while pos < row_count * col_count:
            r, c = divmod(pos, col_count)
            if not used[r][c]:
                break
            pos += 1
        if pos == row_count * col_count:
            return 1, vert_used
        r, c = divmod(pos, col_count)
        ways = 0
        vsum = 0
        used[r][c] = True
        if c + 1 < col_count and not used[r][c + 1]:
            used[r][c + 1] = True
            w, v = dfs(pos + 1, vert_used)
            ways += w
            vsum += v
            used[r][c + 1] = False
        if r + 1 < row_count and not used[r + 1][c]:
            used[r + 1][c] = True
            w, v = dfs(pos + 1, vert_used + 1)
            ways += w
            vsum += v
            used[r + 1][c] = False
        used[r][c] = False
        return ways, vsum

    return dfs(0, 0)


@lru_cache(maxsize=None)
def board_stats(grid_key):
    grid = [list(row) for row in grid_key]
    size = len(grid)
    free_cells = sum(1 - grid[r][c] for r in range(size) for c in range(size))
    cb, vb = solve_board_row_transfer(grid)
    vt = grid + grid
    cv, vv = solve_board_row_transfer(vt)
    trans = [[grid[c][r] for c in range(size)] for r in range(size)]
    ht = trans + trans
    ch, vh_trans = solve_board_row_transfer(ht)
    tot_b = cb * (free_cells // 2)
    tot_v = cv * free_cells
    tot_h = ch * free_cells
    vh = tot_h - vh_trans
    return (cb, vb, tot_b, cv, vv, tot_v, ch, vh, tot_h)


def mat_pow_decimal(h_h, v_h, h_v, v_v, order_k):
    r00, r01, r10, r11 = ONE, ZERO, ZERO, ONE
    b00, b01, b10, b11 = h_h, v_h, h_v, v_v
    while order_k > 0:
        if order_k & 1:
            t00 = r00 * b00 + r01 * b10
            t01 = r00 * b01 + r01 * b11
            t10 = r10 * b00 + r11 * b10
            t11 = r10 * b01 + r11 * b11
            r00, r01, r10, r11 = t00, t01, t10, t11
        order_k >>= 1
        if order_k > 0:
            t00 = b00 * b00 + b01 * b10
            t01 = b00 * b01 + b01 * b11
            t10 = b10 * b00 + b11 * b10
            t11 = b10 * b01 + b11 * b11
            b00, b01, b10, b11 = t00, t01, t10, t11
    return r01, r11


def solve_case(grid_key, order_k):
    _cb, vb, tot_b, _cv, vv, tot_v, _ch, vh, tot_h = board_stats(grid_key)
    p_b = Decimal(vb) / Decimal(tot_b)
    q_b = Decimal(tot_b - vb) / Decimal(tot_b)
    if order_k == 0:
        ans = p_b
    else:
        v_h = Decimal(vh) / Decimal(tot_h)
        h_h = Decimal(tot_h - vh) / Decimal(tot_h)
        v_v = Decimal(vv) / Decimal(tot_v)
        h_v = Decimal(tot_v - vv) / Decimal(tot_v)
        hk, vk = mat_pow_decimal(h_h, v_h, h_v, v_v, order_k)
        ans = q_b * hk + p_b * vk
    return str(ans.quantize(FIVE_PLACES, rounding=ROUND_HALF_EVEN))


def oracle(text):
    tokens = text.split()
    idx = 0
    t_count = int(tokens[idx])
    idx += 1
    lines = []
    for _ in range(t_count):
        size = int(tokens[idx])
        order_k = int(tokens[idx + 1])
        idx += 2
        grid = []
        for _r in range(size):
            row = tuple(int(tokens[idx + c]) for c in range(size))
            idx += size
            grid.append(row)
        lines.append(solve_case(tuple(grid), order_k))
    return "\n".join(lines) + "\n"


def fmt_case(grid, order_k):
    size = len(grid)
    header = f"{size} {order_k}"
    rows = [" ".join(str(v) for v in row) for row in grid]
    return "\n".join([header] + rows)


def fmt_suite(cases, sep="\n"):
    return f"{len(cases)}\n" + sep.join(fmt_case(g, k) for g, k in cases) + "\n"


def make_empty(size):
    return [[0] * size for _ in range(size)]


def make_occupied(size):
    return [[1] * size for _ in range(size)]


def make_center_occ(size):
    g = make_empty(size)
    g[size // 2][size // 2] = 1
    return g


def make_single_domino(size, r, c, horiz):
    g = make_occupied(size)
    g[r][c] = 0
    if horiz:
        g[r][c + 1] = 0
    else:
        g[r + 1][c] = 0
    return g


def make_border(size):
    return [[0 if (r in (0, size - 1) or c in (0, size - 1)) else 1 for c in range(size)] for r in range(size)]


def make_lr_cols(size):
    return [[0 if c in (0, size - 1) else 1 for c in range(size)] for r in range(size)]


def make_tb_rows(size):
    return [[0 if r in (0, size - 1) else 1 for c in range(size)] for r in range(size)]


def make_h_stripes(size):
    return [[0 if (r % 2 == 0) else 1 for c in range(size)] for r in range(size)]


def make_v_stripes(size):
    return [[0 if (c % 2 == 0) else 1 for c in range(size)] for r in range(size)]


def make_islands_2x2(size):
    return [[0 if (r % 3 < 2 and c % 3 < 2) else 1 for c in range(size)] for r in range(size)]


def make_cross(size):
    g = make_occupied(size)
    mid = size // 2
    for i in range(size):
        g[mid][i] = 0
        g[i][mid] = 0
        if size % 2 == 0:
            g[mid - 1][i] = 0
            g[i][mid - 1] = 0
    return g


def make_coverable_random(rng, size, density=None):
    if density is None:
        density = rng.uniform(0.15, 0.98)
    target_dominoes = max(1, int((size * size * density) / 2))
    g = make_occupied(size)
    edges = []
    for r in range(size):
        for c in range(size):
            if c + 1 < size:
                edges.append((r, c, r, c + 1))
            if r + 1 < size:
                edges.append((r, c, r + 1, c))
    rng.shuffle(edges)
    placed = 0
    for r1, c1, r2, c2 in edges:
        if g[r1][c1] == 1 and g[r2][c2] == 1:
            g[r1][c1] = 0
            g[r2][c2] = 0
            placed += 1
            if placed >= target_dominoes:
                break
    return g


def pick_k(rng):
    bucket = rng.random()
    if bucket < 0.25:
        return rng.randint(0, 6)
    if bucket < 0.5:
        return rng.randint(7, 50)
    if bucket < 0.75:
        return rng.randint(1000, 100000)
    return rng.choice([999999998, 999999999, 1000000000]) if rng.random() < 0.3 else rng.randint(100000000, 1000000000)


def check_oracle_asserts():
    sample_grid = [
        [0, 0, 0, 0],
        [0, 1, 1, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    assert solve_board_row_transfer(make_empty(8))[0] == 12988816
    assert solve_board_row_transfer(make_center_occ(3))[0] == 2
    assert solve_board_row_transfer(make_center_occ(7))[0] == 75272
    assert solve_board_backtrack(make_empty(2)) == solve_board_row_transfer(make_empty(2))
    assert solve_board_backtrack(make_center_occ(3)) == solve_board_row_transfer(make_center_occ(3))
    assert solve_board_backtrack(sample_grid) == solve_board_row_transfer(sample_grid)
    sample_stats = board_stats(tuple(tuple(r) for r in sample_grid))
    assert sample_stats[6] == 89
    assert sample_stats[3] == 52
    assert solve_case(tuple(tuple(r) for r in sample_grid), 2) == "0.50750"


def enumerate_small_coverable(size):
    found = []
    seen = set()
    total = size * size
    for mask in range(1, 1 << total):
        g = [[0 if ((mask >> (r * size + c)) & 1) else 1 for c in range(size)] for r in range(size)]
        free = sum(1 - g[r][c] for r in range(size) for c in range(size))
        if free % 2 != 0:
            continue
        key = tuple(tuple(r) for r in g)
        if key in seen:
            continue
        cb, _ = solve_board_row_transfer(g)
        if cb > 0:
            seen.add(key)
            found.append(g)
    return found


def main():
    check_oracle_asserts()
    suite = Suite(
        "TAP2014D",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_grid = [
        [0, 0, 0, 0],
        [0, 1, 1, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    suite.sample(fmt_suite([(sample_grid, 2)]))

    suite.add("02_tiny", "min_empty_k0", fmt_suite([(make_empty(2), 0)]))
    suite.add("02_tiny", "min_empty_k1_2_max", fmt_suite([
        (make_empty(2), 1),
        (make_empty(2), 2),
        (make_empty(2), 1000000000),
    ]))
    suite.add("02_tiny", "min_single_domino", fmt_suite([
        (make_single_domino(2, 0, 0, True), 0),
        (make_single_domino(2, 0, 0, True), 1000000000),
        (make_single_domino(2, 0, 0, False), 0),
        (make_single_domino(2, 0, 0, False), 1000000000),
    ]))
    suite.add("02_tiny", "center_3x3", fmt_suite([
        (make_center_occ(3), 0),
        (make_center_occ(3), 1),
        (make_center_occ(3), 5),
        (make_center_occ(3), 1000000000),
    ]))

    suite.add("03_boundary", "k_edges_n2_n8", fmt_suite([
        (make_empty(2), 0),
        (make_empty(2), 1),
        (make_empty(2), 2),
        (make_empty(2), 999999999),
        (make_empty(2), 1000000000),
        (make_empty(8), 0),
        (make_empty(8), 1),
        (make_empty(8), 2),
        (make_empty(8), 999999999),
        (make_empty(8), 1000000000),
    ]))
    suite.add("03_boundary", "single_domino_8x8", fmt_suite([
        (make_single_domino(8, 0, 0, True), 0),
        (make_single_domino(8, 0, 0, True), 1),
        (make_single_domino(8, 0, 0, True), 1000000000),
        (make_single_domino(8, 7, 6, True), 1000000000),
        (make_single_domino(8, 0, 0, False), 0),
        (make_single_domino(8, 0, 0, False), 1),
        (make_single_domino(8, 0, 0, False), 1000000000),
        (make_single_domino(8, 6, 7, False), 1000000000),
    ]))
    suite.add("03_boundary", "two_domino_ends_8x8", fmt_suite([
        ([[0 if ((r == 0 and c in (0, 7)) or (r == 1 and c in (0, 7))) else 1 for c in range(8)] for r in range(8)], 0),
        ([[0 if ((r == 0 and c in (0, 7)) or (r == 1 and c in (0, 7))) else 1 for c in range(8)] for r in range(8)], 1),
        ([[0 if ((r == 0 and c in (0, 7)) or (r == 1 and c in (0, 7))) else 1 for c in range(8)] for r in range(8)], 1000000000),
        ([[0 if ((c == 0 and r in (0, 7)) or (c == 1 and r in (0, 7))) else 1 for c in range(8)] for r in range(8)], 0),
        ([[0 if ((c == 0 and r in (0, 7)) or (c == 1 and r in (0, 7))) else 1 for c in range(8)] for r in range(8)], 1),
        ([[0 if ((c == 0 and r in (0, 7)) or (c == 1 and r in (0, 7))) else 1 for c in range(8)] for r in range(8)], 1000000000),
    ]))

    suite.add("04_structured", "empty_even_and_center_odd", fmt_suite([
        (make_empty(2), 3),
        (make_center_occ(3), 4),
        (make_empty(4), 5),
        (make_center_occ(5), 6),
        (make_empty(6), 7),
        (make_center_occ(7), 8),
        (make_empty(8), 9),
    ]))
    suite.add("04_structured", "stripes_border_cross", fmt_suite([
        (make_h_stripes(8), 0),
        (make_h_stripes(8), 1),
        (make_h_stripes(8), 1000000000),
        (make_v_stripes(8), 0),
        (make_v_stripes(8), 1),
        (make_v_stripes(8), 1000000000),
        (make_border(8), 0),
        (make_border(8), 2),
        (make_border(8), 1000000000),
        (make_cross(8), 3),
        (make_islands_2x2(8), 5),
        (make_lr_cols(8), 10),
        (make_tb_rows(8), 10),
    ]))
    suite.add("04_structured", "odd_corner_occupied", fmt_suite([
        ([[1 if (r == 0 and c == 0) else 0 for c in range(3)] for r in range(3)], 2),
        ([[1 if (r == 0 and c == 0) else 0 for c in range(5)] for r in range(5)], 10),
        ([[1 if (r == 0 and c == 0) else 0 for c in range(7)] for r in range(7)], 1000000000),
        ([[1 if (r == 6 and c == 6) else 0 for c in range(7)] for r in range(7)], 999999999),
    ]))

    l_shape = [
        [0, 0, 1, 1],
        [0, 0, 1, 1],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    asym_seam = [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1, 1, 1, 0],
        [0, 1, 0, 0, 0, 0, 1, 0],
        [0, 1, 0, 1, 1, 0, 1, 0],
        [0, 1, 0, 1, 1, 0, 1, 0],
        [0, 1, 0, 0, 0, 0, 1, 0],
        [0, 1, 1, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]
    alternating_seam = [
        [0, 0, 1, 0, 0, 1, 0, 0],
        [1, 0, 0, 0, 1, 0, 0, 1],
        [0, 0, 1, 0, 0, 0, 1, 0],
        [0, 1, 0, 0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0, 0, 1, 0],
        [1, 0, 0, 0, 1, 0, 0, 1],
        [0, 0, 1, 0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]
    suite.add("05_adversarial", "seam_coupled_shapes", fmt_suite([
        (l_shape, 1),
        (l_shape, 2),
        (l_shape, 1000000000),
        (asym_seam, 0),
        (asym_seam, 1),
        (asym_seam, 2),
        (asym_seam, 999999999),
        (asym_seam, 1000000000),
        (make_lr_cols(8), 0),
        (make_lr_cols(8), 1),
        (make_lr_cols(8), 1000000000),
        (make_tb_rows(8), 0),
        (make_tb_rows(8), 1),
        (make_tb_rows(8), 1000000000),
    ]))
    adv_rng = random.Random(20261234)
    adv_cases = []
    for _ in range(100):
        g = make_empty(8)
        if adv_rng.random() < 0.7:
            r = adv_rng.randint(1, 6)
            c = adv_rng.randint(1, 6)
            g[r][c] = 1
            if adv_rng.random() < 0.5:
                g[r][c + 1] = 1
            else:
                g[r + 1][c] = 1
        adv_cases.append((g, pick_k(adv_rng)))
    suite.add("05_adversarial", "dense_8x8_mix", fmt_suite(adv_cases))
    alt_ok, _ = solve_board_row_transfer(alternating_seam)
    if alt_ok > 0:
        suite.add("05_adversarial", "alternating_seam_8x8", fmt_suite([(alternating_seam, 1000000000)]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            size = rng.randint(2, 8)
            if idx < 10:
                size = 8
            g = make_coverable_random(rng, size)
            cases.append((g, pick_k(rng)))
        return fmt_suite(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        boards_2x2 = enumerate_small_coverable(2)
        assert len(boards_2x2) == 5
        for k in (0, 1, 2, 3, 1000000000):
            yield (f"all_2x2_k{k}", fmt_suite([(g, k) for g in boards_2x2]))
        boards_3x3 = enumerate_small_coverable(3)
        chunk_size = 150
        for start in range(0, len(boards_3x3), chunk_size):
            batch = boards_3x3[start:start + chunk_size]
            yield (f"all_3x3_p{start // chunk_size:02d}", fmt_suite([(g, (start + i) % 5) for i, g in enumerate(batch)]))

    suite.exhaustive_cases(make_exhaustive)

    max_input_cases = []
    for i in range(200):
        g = make_empty(8)
        if i % 5 == 1:
            g[3][3] = 1
            g[3][4] = 1
        elif i % 5 == 2:
            g[0][0] = 1
            g[7][6] = 1
        elif i % 5 == 3:
            g = make_border(8)
        elif i % 5 == 4:
            g = make_h_stripes(8)
        max_input_cases.append((g, 1000000000))
    suite.add("08_max_input", "t200_n8_k1e9", fmt_suite(max_input_cases))

    max_output_cases = [(make_empty(8) if i % 2 == 0 else make_border(8), 999999999 + (i & 1)) for i in range(200)]
    suite.add("09_max_output", "t200_full_output", fmt_suite(max_output_cases))

    format_text = (
        "\n  2  \n\n"
        "  4   2  \n"
        "0   0  0 0\n"
        " 0  1 1  0 \n"
        "0 0   0 0\n"
        "0 0 0   0\n\n"
        "2  0\n"
        "0 0\n"
        "0 0\n\n"
    )
    suite.add("10_format", "blanks_and_spaces", format_text)
    suite.add("10_format", "crlf_lines", fmt_suite([(sample_grid, 2), (make_empty(8), 1000000000)]).replace("\n", "\r\n"), expected=oracle(fmt_suite([(sample_grid, 2), (make_empty(8), 1000000000)])), raw=True)

    state_seq = [
        (make_empty(8), 1000000000),
        (make_single_domino(2, 0, 0, False), 0),
        (make_border(8), 1),
        (make_single_domino(2, 0, 0, True), 1000000000),
        (make_empty(8), 1000000000),
        (sample_grid, 2),
        (make_center_occ(7), 3),
        (sample_grid, 2),
        (make_lr_cols(8), 5),
        (make_tb_rows(8), 5),
    ]
    suite.add("11_state", "mixed_interleaved", fmt_suite(state_seq))

    suite.add("12_numeric", "int64_overflow_guard", fmt_suite([
        (make_empty(8), 0),
        (make_empty(8), 1),
        (make_empty(8), 999999999),
        (make_empty(8), 1000000000),
        (make_empty(6), 1000000000),
        (make_h_stripes(8), 1000000000),
        (make_v_stripes(8), 1000000000),
        (make_border(8), 1000000000),
        (make_lr_cols(8), 1000000000),
        (make_tb_rows(8), 1000000000),
    ]))

    long_run_cases = [(make_empty(8), 1000000000) for _ in range(200)]
    suite.add("13_long_run", "t200_all_empty_8x8", fmt_suite(long_run_cases))

    extreme_cases = []
    for i in range(200):
        if i % 4 == 0:
            extreme_cases.append((make_empty(8), 1000000000))
        elif i % 4 == 1:
            extreme_cases.append((make_border(8), 1000000000))
        elif i % 4 == 2:
            extreme_cases.append((make_lr_cols(8), 999999999))
        else:
            extreme_cases.append((make_tb_rows(8), 1000000000))
    suite.add("14_extreme", "t200_max_combined", fmt_suite(extreme_cases))

    env_text = (
        "002\r\n"
        "\t\r\n"
        "04\t0000000002   \r\n"
        "0\t0 0\t0  \r\n"
        "0 1\t1 0\r\n"
        "0 0 0 0\t\r\n"
        "0 0 0 0\r\n"
        "   \r\n"
        "08\t1000000000\r\n"
        + "\r\n".join("0\t0 0 0 0 0 0 0  " for _ in range(8))
    )
    suite.add(
        "15_envelope",
        "no_eof_nl_leading_zeros_tabs_crlf",
        env_text,
        expected=oracle(fmt_suite([(sample_grid, 2), (make_empty(8), 1000000000)])),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "No recursion is used: the statement bounds N <= 8 and K <= 10^9, solved iteratively by broken-profile DP and closed-form exponentiation.",
    )

    suite.add("17_memory", "max_8x8_table_200_cases", fmt_suite([(make_empty(8), i) for i in range(200)]))

    prec_cases = [
        (sample_grid, 0),
        (sample_grid, 1),
        (sample_grid, 2),
        (sample_grid, 3),
        (sample_grid, 999999999),
        (sample_grid, 1000000000),
        (make_border(8), 0),
        (make_border(8), 1),
        (make_border(8), 2),
        (make_border(8), 999999999),
        (make_border(8), 1000000000),
        (make_lr_cols(8), 1),
        (make_lr_cols(8), 2),
        (make_lr_cols(8), 1000000000),
        (make_tb_rows(8), 1),
        (make_tb_rows(8), 2),
        (make_tb_rows(8), 1000000000),
        (make_empty(2), 0),
        (make_single_domino(2, 0, 0, True), 1000000000),
        (make_single_domino(2, 0, 0, False), 1000000000),
    ]
    prec_rng = random.Random(20269999)
    for _ in range(80):
        sz = prec_rng.choice([4, 6, 8])
        g = make_coverable_random(prec_rng, sz, density=prec_rng.uniform(0.5, 0.95))
        prec_cases.append((g, prec_rng.choice([0, 1, 2, 3, 999999999, 1000000000])))
    suite.add("18_precision", "rounding_and_extreme_k", fmt_suite(prec_cases))

    suite.skip(
        "19_collision",
        "No hash container is used: board size N <= 8 has at most 256 bitmask states indexed directly in fixed-size arrays.",
    )

    trap_cases = [
        (sample_grid, 1),
        (sample_grid, 2),
        (sample_grid, 10),
        (sample_grid, 1000000000),
        (make_border(8), 0),
        (make_border(8), 1),
        (make_border(8), 2),
        (make_border(8), 1000000000),
        (l_shape, 0),
        (l_shape, 1),
        (l_shape, 2),
        (l_shape, 1000000000),
        (asym_seam, 0),
        (asym_seam, 1),
        (asym_seam, 1000000000),
    ]
    suite.add("20_heuristic_trap", "naive_base_ratio_fails", fmt_suite(trap_cases))

    suite.write()
    print(f"generated {len(suite.cases)} cases")


if __name__ == "__main__":
    main()
