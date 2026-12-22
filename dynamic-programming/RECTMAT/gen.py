#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, "/home/pingz/Code/SPOJ/skills/spoj/tools")
from spoj_hardcases import Suite

MOD = 1000000007
MAX_K = 6
MAX_DIM = 2 * MAX_K - 1
MAX_N = 1000


def build_comb(max_r, max_c):
    table = [[0] * (max_c + 1) for _ in range(max_r + 1)]
    for i in range(max_r + 1):
        table[i][0] = 1
        lim = i if i < max_c else max_c
        for j in range(1, lim + 1):
            val = table[i - 1][j - 1] + table[i - 1][j]
            if val >= MOD:
                val -= MOD
            table[i][j] = val
    return table


COMB = build_comb(MAX_N + 1, MAX_DIM + 1)


def compute_coefficients():
    ways = [[[0] * (MAX_DIM + 1) for _ in range(MAX_DIM + 1)] for _ in range(MAX_K + 1)]
    for width in range(1, MAX_DIM + 1):
        mask_w = (1 << width) - 1
        shift_occ = width + 4
        dp = {0: 1}
        for row in range(1, MAX_DIM + 1):
            for col in range(width):
                bit = 1 << col
                ndp = {}
                ndp_get = ndp.get
                for key, val in dp.items():
                    ext = key & 1
                    cnt = (key >> 1) & 7
                    start = (key >> 4) & mask_w
                    occ = key >> shift_occ
                    base_os = key >> 4
                    if (occ & bit) == 0:
                        nk = (base_os << 4) | (cnt << 1)
                        ndp[nk] = (ndp_get(nk, 0) + val) % MOD
                        if cnt < MAX_K:
                            nk_start = (((occ | bit) << width | (start | bit)) << 4) | ((cnt + 1) << 1) | 1
                            ndp[nk_start] = (ndp_get(nk_start, 0) + val) % MOD
                        if ext:
                            nk_ext = (((occ | bit) << width | start) << 4) | (cnt << 1) | 1
                            ndp[nk_ext] = (ndp_get(nk_ext, 0) + val) % MOD
                    elif start & bit:
                        nk_keep = (base_os << 4) | (cnt << 1)
                        ndp[nk_keep] = (ndp_get(nk_keep, 0) + val) % MOD
                        clear = bit
                        scan = col + 1
                        while scan < width and (occ & (1 << scan)) and not (start & (1 << scan)):
                            clear |= 1 << scan
                            scan += 1
                        nocc = occ ^ clear
                        nstart = start ^ bit
                        nk_drop = (((nocc << width) | nstart) << 4) | (cnt << 1)
                        ndp[nk_drop] = (ndp_get(nk_drop, 0) + val) % MOD
                        if cnt < MAX_K:
                            nk_start = ((((nocc | bit) << width) | (nstart | bit)) << 4) | ((cnt + 1) << 1) | 1
                            ndp[nk_start] = (ndp_get(nk_start, 0) + val) % MOD
                        if ext:
                            nk_ext = ((((nocc | bit) << width) | nstart) << 4) | (cnt << 1) | 1
                            ndp[nk_ext] = (ndp_get(nk_ext, 0) + val) % MOD
                    else:
                        nk_cont = (base_os << 4) | (cnt << 1)
                        ndp[nk_cont] = (ndp_get(nk_cont, 0) + val) % MOD
                dp = ndp
            end_dp = {}
            end_get = end_dp.get
            for key, val in dp.items():
                cnt = (key >> 1) & 7
                if 1 <= cnt <= MAX_K:
                    ways[cnt][row][width] = (ways[cnt][row][width] + val) % MOD
                ek = key & ~1
                end_dp[ek] = (end_get(ek, 0) + val) % MOD
            dp = end_dp

    coef = [[[0] * (MAX_DIM + 1) for _ in range(MAX_DIM + 1)] for _ in range(MAX_K + 1)]
    for k in range(1, MAX_K + 1):
        mid = [[0] * (MAX_DIM + 1) for _ in range(MAX_DIM + 1)]
        for row in range(1, MAX_DIM + 1):
            for col_span in range(1, MAX_DIM + 1):
                val = ways[k][row][col_span]
                for j in range(1, col_span):
                    val = (val - mid[row][j] * COMB[col_span + 1][j + 1]) % MOD
                mid[row][col_span] = val
        for row_span in range(1, MAX_DIM + 1):
            for col_span in range(1, MAX_DIM + 1):
                val = mid[row_span][col_span]
                for i in range(1, row_span):
                    val = (val - coef[k][i][col_span] * COMB[row_span + 1][i + 1]) % MOD
                coef[k][row_span][col_span] = val
    return coef


COEF = compute_coefficients()


def solve_one(rows, cols, rects):
    if rows * cols < rects:
        return 0
    max_r = rows if rows < 2 * rects - 1 else 2 * rects - 1
    max_c = cols if cols < 2 * rects - 1 else 2 * rects - 1
    total = 0
    table = COEF[rects]
    row_comb = COMB[rows + 1]
    col_comb = COMB[cols + 1]
    for r in range(1, max_r + 1):
        inner = 0
        row_coef = table[r]
        for c in range(1, max_c + 1):
            cv = row_coef[c]
            if cv:
                inner = (inner + cv * col_comb[c + 1]) % MOD
        total = (total + row_comb[r + 1] * inner) % MOD
    return total


def brute_small(rows, cols, rects):
    masks = []
    for r0 in range(rows):
        for r1 in range(r0 + 1, rows + 1):
            for c0 in range(cols):
                for c1 in range(c0 + 1, cols + 1):
                    mask = 0
                    for r in range(r0, r1):
                        for c in range(c0, c1):
                            mask |= 1 << (r * cols + c)
                    masks.append(mask)
    total = 0
    count = len(masks)

    def dfs(idx, used, left):
        nonlocal total
        if left == 0:
            total += 1
            return
        if count - idx < left:
            return
        for i in range(idx, count):
            if (masks[i] & used) == 0:
                dfs(i + 1, used | masks[i], left - 1)

    dfs(0, 0, rects)
    return total


def closed_form_k2(rows, cols):
    a = COMB[rows + 1][2]
    b = COMB[cols + 1][2]
    ha = (COMB[rows + 1][4] + COMB[rows + 1][3]) % MOD
    hb = (COMB[cols + 1][4] + COMB[cols + 1][3]) % MOD
    return (ha * b * b + hb * a * a - 2 * ha * hb) % MOD


def verify_oracle():
    assert solve_one(2, 2, 4) == 1
    assert solve_one(10, 10, 1) == 3025
    for rows, cols, rects in [(1, 1, 1), (1, 4, 2), (2, 3, 3), (2, 3, 5), (3, 3, 4), (3, 3, 6)]:
        assert solve_one(rows, cols, rects) == brute_small(rows, cols, rects)
    for rows in [1, 2, 3, 7, 25, 1000]:
        for cols in [1, 2, 4, 19, 999, 1000]:
            assert solve_one(rows, cols, 2) == closed_form_k2(rows, cols)
            assert solve_one(rows, cols, 6) == solve_one(cols, rows, 6)


def oracle(text):
    tokens = text.split()
    out = []
    for i in range(0, len(tokens) - 2, 3):
        rows = int(tokens[i])
        cols = int(tokens[i + 1])
        rects = int(tokens[i + 2])
        out.append(str(solve_one(rows, cols, rects)))
    return "\n".join(out) + ("\n" if out else "")


def fmt_lines(triples):
    return "".join(f"{r} {c} {k}\n" for r, c, k in triples)


def main():
    verify_oracle()
    suite = Suite(
        "RECTMAT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=6000,
        max_output_bytes=4800,
    )

    suite.sample("2 2 4\n10 10 1\n")

    suite.add("02_tiny", "min_single", "1 1 1\n")
    suite.add("02_tiny", "impossible_all", fmt_lines([(1, 1, k) for k in range(2, 7)] + [(1, 2, 3), (2, 2, 5), (1, 5, 6)]))
    suite.add("02_tiny", "small_strips", fmt_lines([(1, c, k) for c in range(1, 7) for k in range(1, 7)]))
    suite.add("02_tiny", "small_rect_exact", fmt_lines([(2, 2, k) for k in range(1, 5)] + [(2, 3, k) for k in range(1, 7)]))

    suite.add("03_boundary", "ones_and_max", fmt_lines([
        (1, 1000, 1), (1000, 1, 1), (1, 1000, 6), (1000, 1, 6),
        (1000, 1000, 1), (1000, 1000, 2), (1000, 1000, 3),
        (1000, 1000, 4), (1000, 1000, 5), (1000, 1000, 6),
    ]))
    suite.add("03_boundary", "near_max", fmt_lines([
        (r, c, k) for r in (998, 999, 1000) for c in (998, 999, 1000) for k in (1, 6)
    ]))
    suite.add("03_boundary", "degree_crossover", fmt_lines([
        (d, d, k) for k in range(1, 7) for d in (2 * k - 2, 2 * k - 1, 2 * k) if d >= 1
    ]))
    suite.add("03_boundary", "area_equals_k", fmt_lines([
        (1, k, k) for k in range(1, 7)
    ] + [(k, 1, k) for k in range(2, 7)] + [(2, 2, 4), (2, 3, 6), (3, 2, 6)]))

    suite.add("04_structured", "squares_ascending", fmt_lines([(d, d, 6) for d in range(1, 51)]))
    suite.add("04_structured", "squares_descending", fmt_lines([(d, d, 5) for d in range(50, 0, -1)]))
    suite.add("04_structured", "all_equal_max", fmt_lines([(1000, 1000, 6)] * 25))
    suite.add("04_structured", "alternating_aspect", fmt_lines([
        (i, 1001 - i, (i % 6) + 1) if i % 2 == 0 else (1001 - i, i, (i % 6) + 1)
        for i in range(1, 101)
    ]))
    suite.add("04_structured", "symmetric_pairs", fmt_lines([
        pair for r, c in [(7, 13), (12, 40), (100, 333), (500, 999)] for k in range(1, 7)
        for pair in ((r, c, k), (c, r, k))
    ]))

    suite.add("05_adversarial", "mod_neighbors_and_large_k", fmt_lines([
        (r, c, 6) for r in range(970, 1001, 5) for c in range(970, 1001, 5)
    ]))
    suite.add("05_adversarial", "thin_long_all_k", fmt_lines([
        (r, c, k) for r in (1, 2, 3) for c in (995, 996, 997, 998, 999, 1000) for k in range(1, 7)
    ]))
    suite.add("05_adversarial", "max_k_grid", fmt_lines([
        (r, c, 6) for r in (1, 2, 3, 5, 11, 12, 50, 250, 500, 1000)
        for c in (1, 2, 3, 5, 11, 12, 50, 250, 500, 1000)
    ]))

    def make_random(rng, count):
        triples = []
        for _ in range(count):
            r = rng.randint(1, 1000)
            c = rng.randint(1, 1000)
            k = rng.randint(1, 6)
            triples.append((r, c, k))
        return fmt_lines(triples)

    suite.random_cases(make_random, seeds=32, per_seed=150)

    suite.add("07_exhaustive", "grid_1_to_4_all_k", fmt_lines([
        (r, c, k) for r in range(1, 5) for c in range(1, 5) for k in range(1, 7)
    ]))
    suite.add("07_exhaustive", "grid_1_to_6_all_k", fmt_lines([
        (r, c, k) for r in range(1, 7) for c in range(1, 7) for k in range(1, 7)
    ]))

    suite.add("08_max_input", "repeated_1000_1000_6_150", fmt_lines([(1000, 1000, 6)] * 150))
    suite.add("08_max_input", "mixed_max_500", fmt_lines([
        (1000 - (i % 3), 1000 - ((i // 3) % 3), 6) for i in range(500)
    ]))

    suite.add("09_max_output", "max_output_500", fmt_lines([
        (999 - (i % 10), 999 - ((i // 10) % 10), 6) for i in range(500)
    ]))
    suite.add("09_max_output", "high_mod_digits_150", fmt_lines([
        (950 + (i % 50), 900 + ((i * 7) % 100), 6) for i in range(150)
    ]))

    suite.add("10_format", "extra_spaces_and_blanks", "\n  2   2   4  \n\n\t10\t10\t1\n\n   1000    1000   6   \n\n")
    suite.add("10_format", "single_line_many_tokens", " ".join(f"{r} {c} {k}" for r, c, k in [(2, 2, 4), (10, 10, 1), (3, 3, 4), (1000, 1000, 6)]) + "\n")

    suite.add("11_state", "alternating_zero_and_max", fmt_lines([
        (1, 1, 6) if i % 2 == 0 else (1000, 1000, 6) for i in range(120)
    ]))
    suite.add("11_state", "descending_k_cycles", fmt_lines([
        (1000 - i, 900 + i, 6 - (i % 6)) for i in range(60)
    ]))

    suite.add("12_numeric", "mod_zero_and_large_products", fmt_lines([
        (1, 1, 2), (2, 2, 5), (3, 3, 6), (11, 11, 6), (12, 12, 6),
        (100, 100, 6), (500, 500, 6), (999, 999, 6), (1000, 1000, 6),
        (997, 991, 6), (983, 977, 5), (971, 967, 4),
    ]))
    suite.add("12_numeric", "near_mod_outputs", fmt_lines([
        (r, c, 6) for r in range(990, 1001) for c in range(990, 1001)
    ]))

    suite.add("13_long_run", "max_500_lines", fmt_lines([(1000, 1000, 6)] * 500))
    suite.add("13_long_run", "varied_500_lines", fmt_lines([
        (501 + i, 1000 - i, (i % 6) + 1) for i in range(500)
    ]))

    suite.add("14_extreme", "all_max_extremes", fmt_lines([
        (1000, 1000, 6), (1000, 1000, 5), (1000, 999, 6), (999, 1000, 6),
        (999, 999, 6), (1000, 1, 6), (1, 1000, 6), (1000, 2, 6), (2, 1000, 6),
        (1000, 3, 6), (3, 1000, 6),
    ]))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_final_nl",
        "  0002\t0002\t004\r\n\r\n0010   0010  01   \r\n01000\t01000\t06",
        raw=True,
        expected=oracle("2 2 4\n10 10 1\n1000 1000 6\n"),
    )
    suite.add(
        "15_envelope",
        "trailing_whitespace_only_after_last",
        "0003 0004 0004\r\n\t   \r\n",
        raw=True,
        expected=oracle("3 4 4\n"),
    )

    suite.skip("16_recursion", "Iterative frontier DP and binomial sum use zero recursion; inputs are bounded integer triples.")
    suite.add("17_memory", "max_dp_table_queries", fmt_lines([
        (1000 - i, 1000 - j, 6) for i in range(10) for j in range(10)
    ]))
    suite.skip("18_precision", "Exact integer counts modulo 1000000007 use no floating point arithmetic or rounding.")
    suite.skip("19_collision", "Input contains three bounded integers up to 1000 1000 6 with no hash keys or strings.")
    suite.add("20_heuristic_trap", "pinwheel_non_guillotine", fmt_lines([
        (3, 3, 4), (4, 4, 4), (5, 5, 4), (3, 4, 4), (4, 3, 4),
        (3, 3, 5), (3, 3, 6), (4, 4, 5), (4, 4, 6),
        (5, 5, 5), (5, 5, 6), (11, 11, 4), (11, 11, 5), (11, 11, 6),
        (1000, 1000, 4), (1000, 1000, 5), (1000, 1000, 6),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
