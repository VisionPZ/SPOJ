#!/usr/bin/env python3
from pathlib import Path
import random
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 10007
MAX_N = 100
MAX_M = 2147483647
MAX_INPUT_BYTES = 2215
MAX_OUTPUT_BYTES = 600


def invert_matrix_mod(rows):
    n = len(rows)
    aug = [[rows[r][c] % MOD for c in range(n)] + [1 if r == c else 0 for c in range(n)] for r in range(n)]
    for col in range(n):
        pivot = -1
        for r in range(col, n):
            if aug[r][col] != 0:
                pivot = r
                break
        if pivot == -1:
            return None
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
        inv_p = pow(aug[col][col], MOD - 2, MOD)
        prow = aug[col]
        for c in range(col, 2 * n):
            prow[c] = (prow[c] * inv_p) % MOD
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if factor == 0:
                continue
            rrow = aug[r]
            for c in range(col, 2 * n):
                rrow[c] = (rrow[c] - factor * prow[c]) % MOD
    return [row[n:] for row in aug]


def build_matrix(edges):
    n = len(edges)
    mat = [[0] * n for _ in range(n)]
    for r, row_edges in enumerate(edges):
        for idx in row_edges:
            mat[r][idx - 1] = 1
    return mat


def mat_vec_power_mod(mat_list, vec_list, exponent):
    cur_mat = np.array(mat_list, dtype=np.int64) % MOD
    cur_vec = np.array(vec_list, dtype=np.int64) % MOD
    exp_left = exponent
    while exp_left > 0:
        if exp_left & 1:
            cur_vec = (cur_mat @ cur_vec) % MOD
        exp_left >>= 1
        if exp_left > 0:
            cur_mat = (cur_mat @ cur_mat) % MOD
    return [int(v) for v in cur_vec]


def forward_naive(edges, start_vec, steps):
    cur = [v % MOD for v in start_vec]
    for _ in range(steps):
        cur = [sum(cur[idx - 1] for idx in row_edges) % MOD for row_edges in edges]
    return cur


def parse_input(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    pos = 2
    edges = []
    for _ in range(n):
        edges.append([int(tokens[pos + k]) for k in range(5)])
        pos += 5
    belt = [int(tokens[pos + k]) for k in range(n)]
    return n, m, edges, belt


def oracle(text):
    n, m, edges, belt = parse_input(text)
    assert 5 <= n <= MAX_N
    assert 1 <= m <= MAX_M
    for row_edges in edges:
        assert len(row_edges) == 5
        assert len(set(row_edges)) == 5
        assert all(1 <= idx <= n for idx in row_edges)
    if m == 1:
        ans = [v % MOD for v in belt]
    else:
        inv_mat = invert_matrix_mod(build_matrix(edges))
        assert inv_mat is not None, "matrix must be invertible"
        ans = mat_vec_power_mod(inv_mat, belt, m - 1)
    return " ".join(str(v) for v in ans) + "\n"


def fmt_case(n, m, edges, belt):
    lines = [f"{n} {m}"]
    for row_edges in edges:
        lines.append(" ".join(str(v) for v in row_edges))
    lines.append(" ".join(str(v) for v in belt))
    return "\n".join(lines) + "\n"


def make_j_minus_i(n):
    return [[c + 1 for c in range(n) if c != r] for r in range(n)]


def make_invertible_edges(n, rng, prefer_high=False):
    while True:
        edges = []
        if prefer_high and n >= 15:
            high_pool = list(range(10, n + 1))
            for r in range(n):
                if r < 9:
                    pick = [r + 1] + rng.sample(high_pool, 4)
                    rng.shuffle(pick)
                    edges.append(pick)
                else:
                    pick = list(rng.sample(high_pool, 5))
                    if r + 1 not in pick:
                        pick[0] = r + 1
                    rng.shuffle(pick)
                    edges.append(pick)
        else:
            all_cells = list(range(1, n + 1))
            for r in range(n):
                pick = rng.sample(all_cells, 5)
                if rng.random() < 0.7 and (r + 1) not in pick:
                    pick[0] = r + 1
                rng.shuffle(pick)
                edges.append(pick)
        if invert_matrix_mod(build_matrix(edges)) is not None:
            return edges


def make_circulant_edges(n, offsets):
    return [[((r + off) % n) + 1 for off in offsets] for r in range(n)]


def make_zero_diag_invertible(n, rng):
    while True:
        edges = []
        for r in range(n):
            pool = [c + 1 for c in range(n) if c != r]
            pick = rng.sample(pool, 5)
            edges.append(pick)
        if invert_matrix_mod(build_matrix(edges)) is not None:
            return edges


def make_belt_from_start(edges, start_vec, m):
    if m <= 1:
        return [v % MOD for v in start_vec]
    return mat_vec_power_mod(build_matrix(edges), start_vec, m - 1)


def run_self_checks():
    sample_edges = [
        [1, 2, 3, 4, 5],
        [1, 2, 3, 4, 6],
        [1, 2, 3, 5, 6],
        [1, 2, 4, 5, 6],
        [1, 3, 4, 5, 6],
        [2, 3, 4, 5, 6],
    ]
    sample_start = [1, 0, 0, 0, 2, 0]
    sample_end = [13, 12, 12, 12, 14, 12]
    assert forward_naive(sample_edges, sample_start, 2) == sample_end
    sample_text = fmt_case(6, 3, sample_edges, sample_end)
    assert oracle(sample_text).strip() == "1 0 0 0 2 0"
    rng = random.Random(12345)
    check_edges = make_invertible_edges(12, rng)
    check_start = [rng.randrange(MOD) for _ in range(12)]
    check_end = forward_naive(check_edges, check_start, 17)
    check_got = oracle(fmt_case(12, 18, check_edges, check_end)).strip()
    assert check_got == " ".join(str(v) for v in check_start)
    check_m1 = oracle(fmt_case(5, 1, [[1, 2, 3, 4, 5]] * 5, [0, 1, 500, 10006, 42])).strip()
    assert check_m1 == "0 1 500 10006 42"


def build_suite():
    run_self_checks()
    suite = Suite(
        "CHARLIE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "6 3\n"
        "1 2 3 4 5\n"
        "1 2 3 4 6\n"
        "1 2 3 5 6\n"
        "1 2 4 5 6\n"
        "1 3 4 5 6\n"
        "2 3 4 5 6\n"
        "13 12 12 12 14 12\n"
    )
    suite.sample(sample_text)

    j6 = make_j_minus_i(6)
    suite.add("02_tiny", "n5_m1_singular_ok", fmt_case(5, 1, [[1, 2, 3, 4, 5]] * 5, [1, 2, 3, 4, 5]))
    suite.add("02_tiny", "n5_m1_zeros", fmt_case(5, 1, [[5, 4, 3, 2, 1]] * 5, [0, 0, 0, 0, 0]))
    suite.add("02_tiny", "n6_m1", fmt_case(6, 1, j6, [10006, 0, 1, 5003, 9999, 42]))
    suite.add("02_tiny", "n6_m2_zeros", fmt_case(6, 2, j6, [0, 0, 0, 0, 0, 0]))
    suite.add("02_tiny", "n6_m2_unit", fmt_case(6, 2, j6, make_belt_from_start(j6, [1, 0, 0, 0, 0, 0], 2)))

    r_bnd = random.Random(30001)
    edges_100_a = make_invertible_edges(100, r_bnd)
    suite.add("03_boundary", "n6_m_max", fmt_case(6, MAX_M, j6, make_belt_from_start(j6, [0, 1, 10006, 5003, 2, 10005], MAX_M)))
    suite.add("03_boundary", "n100_m1", fmt_case(100, 1, edges_100_a, [k * 100 % MOD for k in range(100)]))
    suite.add("03_boundary", "n100_m2", fmt_case(100, 2, edges_100_a, [(k * 137 + 99) % MOD for k in range(100)]))
    suite.add("03_boundary", "n100_m_pow2_30", fmt_case(100, 1 << 30, edges_100_a, [k % MOD for k in range(100)]))
    suite.add("03_boundary", "n100_m_pow2_30_p1", fmt_case(100, (1 << 30) + 1, edges_100_a, [(10006 - k) % MOD for k in range(100)]))
    suite.add("03_boundary", "n100_m_max_m1", fmt_case(100, MAX_M - 1, edges_100_a, [(k * k) % MOD for k in range(100)]))
    suite.add("03_boundary", "n100_m_max", fmt_case(100, MAX_M, edges_100_a, [MOD - 1] * 100))

    r_str = random.Random(40001)
    for offsets in ([0, 1, 2, 3, 5], [0, 1, 3, 7, 13], [0, 2, 5, 11, 23]):
        circ = make_circulant_edges(99, offsets)
        if invert_matrix_mod(build_matrix(circ)) is not None:
            suite.add("04_structured", f"circ99_{offsets[4]}", fmt_case(99, 1000003, circ, [(k * 73) % MOD for k in range(99)]))
            break
    for offsets in ([0, 1, 2, 4, 8], [0, 1, 3, 6, 10], [0, 1, 2, 3, 7]):
        circ = make_circulant_edges(100, offsets)
        if invert_matrix_mod(build_matrix(circ)) is not None:
            suite.add("04_structured", f"circ100_{offsets[4]}", fmt_case(100, MAX_M, circ, [1 if k % 2 == 0 else MOD - 1 for k in range(100)]))
            break
    edges_rev = [list(reversed(sorted(row))) for row in edges_100_a]
    suite.add("04_structured", "reverse_row_indices", fmt_case(100, 999983, edges_rev, [0] * 100))
    suite.add("04_structured", "all_equal_belt", fmt_case(100, 123456789, edges_100_a, [5003] * 100))
    suite.add("04_structured", "alternating_belt", fmt_case(100, 987654321, edges_100_a, [0 if k % 2 == 0 else MOD - 1 for k in range(100)]))
    spike = [0] * 100
    spike[99] = 1
    suite.add("04_structured", "single_spike", fmt_case(100, 7777777, edges_100_a, spike))
    perm = list(range(100))
    r_str.shuffle(perm)
    edges_perm = [edges_100_a[idx] for idx in perm]
    suite.add("04_structured", "shuffled_rows", fmt_case(100, 555555555, edges_perm, [(k * 99) % MOD for k in range(100)]))

    r_adv = random.Random(50001)
    edges_zdiag = make_zero_diag_invertible(100, r_adv)
    suite.add("05_adversarial", "zero_diag_m2", fmt_case(100, 2, edges_zdiag, [r_adv.randrange(MOD) for _ in range(100)]))
    suite.add("05_adversarial", "zero_diag_m_max", fmt_case(100, MAX_M, edges_zdiag, [r_adv.randrange(MOD) for _ in range(100)]))
    edges_dense_adv = make_invertible_edges(100, r_adv)
    shift_edges = [[((idx) % 100) + 1 for idx in row] for row in edges_dense_adv]
    suite.add("05_adversarial", "shifted_zero_pivot_max_m", fmt_case(100, MAX_M, shift_edges, [r_adv.randrange(MOD) for _ in range(100)]))
    suite.add("05_adversarial", "max_bits_dense", fmt_case(100, MAX_M, make_invertible_edges(100, r_adv), [r_adv.randrange(MOD) for _ in range(100)]))

    def make_random(rng, per_seed):
        acc = 0
        for _ in range(per_seed):
            acc = (acc + rng.randrange(1, 1000)) % MOD
        n = rng.randint(6, 100)
        if rng.random() < 0.35:
            n = rng.randint(60, 100)
        mode = rng.randrange(4)
        if mode == 0:
            m = rng.randint(1, 20)
        elif mode == 1:
            m = rng.randint(21, 100000)
        elif mode == 2:
            m = rng.randint(100001, 100000000)
        else:
            m = rng.randint(100000001, MAX_M)
        edges = make_invertible_edges(n, rng)
        start = [rng.randrange(MOD) for _ in range(n)]
        belt = make_belt_from_start(edges, start, m)
        belt[0] = (belt[0] + acc - acc) % MOD
        return fmt_case(n, m, edges, belt)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    for m_val in range(1, 10):
        start = [(k * m_val + 1) % MOD for k in range(6)]
        suite.add("07_exhaustive", f"j6_m{m_val}", fmt_case(6, m_val, j6, make_belt_from_start(j6, start, m_val)))
    for pos in range(6):
        unit = [0] * 6
        unit[pos] = 1
        suite.add("07_exhaustive", f"j6_basis{pos}", fmt_case(6, 2, j6, unit))

    r_max = random.Random(80001)
    edges_high = make_invertible_edges(100, r_max, prefer_high=True)
    start_five_digits = [10000 + (k % 7) for k in range(100)]
    belt_max_in = [10000 + (k % 7) for k in range(100)]
    suite.add("08_max_input", "max_width_high_indices", fmt_case(100, MAX_M, edges_high, belt_max_in))

    r_out = random.Random(90001)
    edges_out = make_invertible_edges(100, r_out)
    belt_for_max_out = make_belt_from_start(edges_out, start_five_digits, MAX_M)
    suite.add("09_max_output", "all_five_digit_solution", fmt_case(100, MAX_M, edges_out, belt_for_max_out))

    blank_lines = (
        "\n\n  6   3  \n\n"
        "  1  2  3  4  5 \n"
        "\n"
        "1 2   3 4 6\n"
        " 1 2 3 5 6  \n"
        "1 2 4 5 6\n"
        "1 3 4 5 6\n"
        "2 3 4 5 6\n\n"
        "  13   12 12  12 14   12  \n\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", blank_lines)

    block_edges = []
    for block in range(16):
        base = block * 6
        for r in range(6):
            block_edges.append([base + c + 1 for c in range(6) if c != r])
    block_start = [10, 20, 30, 40, 50, 60] * 16
    block_belt = make_belt_from_start(block_edges, block_start, 500003)
    suite.add("11_state", "repeated_6x6_blocks", fmt_case(96, 500003, block_edges, block_belt))

    r_num = random.Random(120001)
    edges_num = make_invertible_edges(100, r_num)
    start_max = [MOD - 1] * 100
    suite.add("12_numeric", "start_all_mod_minus_1", fmt_case(100, MAX_M, edges_num, make_belt_from_start(edges_num, start_max, MAX_M)))
    start_alt = [1 if k % 2 == 0 else MOD - 1 for k in range(100)]
    suite.add("12_numeric", "start_alt_1_modm1", fmt_case(100, MAX_M, edges_num, make_belt_from_start(edges_num, start_alt, MAX_M)))

    r_long = random.Random(130001)
    suite.add("13_long_run", "dense_n100_m_max_1", fmt_case(100, MAX_M, make_invertible_edges(100, r_long), [r_long.randrange(MOD) for _ in range(100)]))
    suite.add("13_long_run", "dense_n100_m_max_2", fmt_case(100, MAX_M - 2, make_invertible_edges(100, r_long), [r_long.randrange(MOD) for _ in range(100)]))
    suite.add("13_long_run", "dense_n100_m_max_3", fmt_case(100, MAX_M - 16, make_invertible_edges(100, r_long), [r_long.randrange(MOD) for _ in range(100)]))

    r_ext = random.Random(140001)
    edges_ext = make_invertible_edges(100, r_ext, prefer_high=True)
    start_ext = [10006 - (k % 7) for k in range(100)]
    belt_ext = make_belt_from_start(edges_ext, start_ext, MAX_M)
    suite.add("14_extreme", "max_n_m_input_output", fmt_case(100, MAX_M, edges_ext, belt_ext))

    crlf_no_nl = (
        "006\t000003  \r\n"
        "01\t02\t03\t04\t05 \r\n"
        "1 2 3 4 6\r\n"
        "1 2 3 5 6\t\r\n"
        "\r\n"
        "1 2 4 5 6\r\n"
        "1 3 4 5 6\r\n"
        "2 3 4 5 6\r\n"
        "0013\t012 12 00012 14 12  "
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", crlf_no_nl, expected="1 0 0 0 2 0\n", raw=True)

    r_mem = random.Random(170001)
    edges_mem = make_invertible_edges(100, r_mem)
    suite.add("17_memory", "full_100x100_dense", fmt_case(100, MAX_M, edges_mem, [r_mem.randrange(MOD) for _ in range(100)]))

    suite.skip("16_recursion", "The problem uses fixed-size N <= 100 iterative matrix exponentiation and Gauss-Jordan elimination modulo 10007 with no tree, graph, or recursive traversal.")
    suite.skip("18_precision", "All arithmetic in the statement is exact integer congruence modulo 10007 with no floating-point values, division rounding, or real-valued tolerances.")
    suite.skip("19_collision", "Cells are densely indexed from 1 to N with N <= 100 in fixed arrays, so no hash table, dictionary, or key collision exists.")
    suite.skip("20_heuristic_trap", "The statement guarantees a unique exact linear-algebra solution over GF(10007), leaving no greedy, approximate, or heuristic choice.")

    return suite


if __name__ == "__main__":
    suite = build_suite()
    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")
