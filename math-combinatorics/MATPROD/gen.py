import itertools
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 1000000007


def parse_case(text):
    tokens = text.split()
    size = int(tokens[0])
    tuple_len = int(tokens[1])
    values = [int(tok) for tok in tokens[2:]]
    assert len(values) == size * size
    mat = [values[row * size:(row + 1) * size] for row in range(size)]
    return size, tuple_len, mat


def brute_force(mat, tuple_len):
    size = len(mat)
    total = 0
    for tup in itertools.product(range(size), repeat=tuple_len):
        prod = 1
        for first in range(tuple_len):
            for second in range(first + 1, tuple_len):
                prod *= mat[tup[first]][tup[second]]
        total += prod
    return total % MOD


def oracle_matrix(mat, tuple_len):
    size = len(mat)
    arr = np.array(mat, dtype=np.float64)
    if tuple_len == 2:
        return int(round(float(arr.sum()))) % MOD
    if tuple_len == 3:
        sq = arr @ arr
        return int(round(float((arr * sq).sum()))) % MOD
    if tuple_len == 4:
        total = 0
        for row_a in range(size):
            vec_a = arr[row_a]
            for row_b in range(row_a, size):
                weight = 1 if row_a == row_b else 2
                prod_ab = vec_a * arr[row_b]
                quad = int(round(float(prod_ab @ (arr @ prod_ab))))
                total += weight * int(mat[row_a][row_b]) * quad
        return total % MOD
    total = 0
    for row_a in range(size):
        vec_a = arr[row_a]
        for row_b in range(row_a, size):
            weight = 1 if row_a == row_b else 2
            prod_ab = vec_a * arr[row_b]
            scaled = arr * prod_ab[None, :]
            mul_res = scaled @ arr
            row_sums = (mul_res * scaled).sum(axis=1)
            row_ints = np.rint(row_sums).astype(np.int64)
            prod_ints = np.rint(prod_ab).astype(np.int64)
            total += weight * int(mat[row_a][row_b]) * int((prod_ints * row_ints).sum())
    return total % MOD


def oracle(text):
    size, tuple_len, mat = parse_case(text)
    if size <= 4 and tuple_len <= 5:
        ans = brute_force(mat, tuple_len)
        assert ans == oracle_matrix(mat, tuple_len)
    else:
        ans = oracle_matrix(mat, tuple_len)
    return f"{ans}\n"


def format_case(tuple_len, mat):
    size = len(mat)
    lines = [f"{size} {tuple_len}"]
    for row in mat:
        lines.append(" ".join(str(val) for val in row))
    return "\n".join(lines) + "\n"


def make_const(size, val):
    return [[val for _ in range(size)] for _ in range(size)]


def make_random_sym(rng, size, lo=-10, hi=10, nonzero=False):
    mat = [[0 for _ in range(size)] for _ in range(size)]
    for row in range(size):
        for col in range(row, size):
            val = rng.randint(lo, hi)
            if nonzero and val == 0:
                val = 1 if rng.random() < 0.5 else -1
            mat[row][col] = val
            mat[col][row] = val
    return mat


def make_checker(size, hi=10, lo=-10):
    return [[hi if (row + col) % 2 == 0 else lo for col in range(size)] for row in range(size)]


def make_diagonal(size, diag_val, off_val):
    return [[diag_val if row == col else off_val for col in range(size)] for row in range(size)]


def make_antidiagonal(size, anti_val, off_val):
    return [[anti_val if row + col == size - 1 else off_val for col in range(size)] for row in range(size)]


def make_rank_one(vec):
    size = len(vec)
    return [[vec[row] * vec[col] for col in range(size)] for row in range(size)]


def make_banded(size, bandwidth, val_in, val_out):
    return [[val_in if abs(row - col) <= bandwidth else val_out for col in range(size)] for row in range(size)]


def make_block_diag(size, split, val_a, val_b, val_off):
    mat = []
    for row in range(size):
        line = []
        for col in range(size):
            if row < split and col < split:
                line.append(val_a)
            elif row >= split and col >= split:
                line.append(val_b)
            else:
                line.append(val_off)
        mat.append(line)
    return mat


def verify_oracle_constants():
    sample_mat = [
        [-4, -3, -4, 2],
        [-3, -6, 1, -8],
        [-4, 1, -10, -6],
        [2, -8, -6, 0],
    ]
    assert oracle_matrix(sample_mat, 5) == 308822466
    assert brute_force(sample_mat, 5) == 308822466
    assert oracle_matrix([[0, 0], [0, -1]], 2) == 1000000006
    assert oracle_matrix(make_const(100, 10), 3) == 1000000000
    assert oracle_matrix(make_diagonal(5, 2, 0), 5) == 5 * (2 ** 10)


def main():
    verify_oracle_constants()
    suite = Suite(
        "MATPROD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=40006,
        max_output_bytes=11,
    )

    sample_text = (
        "4 5\n"
        "-4 -3 -4 2\n"
        "-3 -6 1 -8\n"
        "-4 1 -10 -6\n"
        "2 -8 -6 0\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "n2_k2_zero", format_case(2, make_const(2, 0)))
    suite.add("02_tiny", "n2_k2_neg", format_case(2, [[-2, 0], [0, 1]]))
    suite.add("02_tiny", "n2_k3_twos", format_case(3, make_const(2, 2)))
    suite.add("02_tiny", "n2_k4_twos", format_case(4, make_const(2, 2)))
    suite.add("02_tiny", "n2_k5_twos", format_case(5, make_const(2, 2)))
    suite.add("02_tiny", "n2_k5_neg10", format_case(5, make_const(2, -10)))
    suite.add("02_tiny", "n3_k5_mixed", format_case(5, [[1, -2, 3], [-2, 0, -4], [3, -4, 5]]))

    suite.add("03_boundary", "n2_k2_max10", format_case(2, make_const(2, 10)))
    suite.add("03_boundary", "n100_k2_all10", format_case(2, make_const(100, 10)))
    suite.add("03_boundary", "n100_k3_all10", format_case(3, make_const(100, 10)))
    suite.add("03_boundary", "n100_k4_all10", format_case(4, make_const(100, 10)))
    suite.add("03_boundary", "n100_k5_all10", format_case(5, make_const(100, 10)))
    suite.add("03_boundary", "n100_k5_all0", format_case(5, make_const(100, 0)))

    suite.add("04_structured", "identity_n20_k5", format_case(5, make_diagonal(20, 1, 0)))
    suite.add("04_structured", "diag_n40_k5", format_case(5, make_diagonal(40, 7, 0)))
    suite.add("04_structured", "anti_n30_k5", format_case(5, make_antidiagonal(30, -9, 0)))
    suite.add("04_structured", "checker_n50_k4", format_case(4, make_checker(50, 10, -10)))
    suite.add("04_structured", "checker_n50_k5", format_case(5, make_checker(50, 10, -10)))
    rank_vec = [((idx % 5) - 2) for idx in range(40)]
    suite.add("04_structured", "rank1_n40_k5", format_case(5, make_rank_one(rank_vec)))
    suite.add("04_structured", "banded_n60_k5", format_case(5, make_banded(60, 2, -5, 1)))
    suite.add("04_structured", "zero_diag_n45_k5", format_case(5, make_diagonal(45, 0, 10)))

    adv_rng = random.Random(20261231)
    suite.add("05_adversarial", "dense_nz_n100_k5_a", format_case(5, make_random_sym(adv_rng, 100, -10, 10, nonzero=True)))
    suite.add("05_adversarial", "dense_nz_n100_k4", format_case(4, make_random_sym(adv_rng, 100, -10, 10, nonzero=True)))
    prime_flip = [
        [
            -10 if ((row * 37 + col * 17 + row * col) % 7 == 0) else 10
            for col in range(100)
        ]
        for row in range(100)
    ]
    for row in range(100):
        for col in range(row, 100):
            prime_flip[col][row] = prime_flip[row][col]
    suite.add("05_adversarial", "prime_flip_n100_k5", format_case(5, prime_flip))

    def make_random_case(rng, per_seed):
        idx = per_seed
        choice = rng.randrange(4)
        tuple_len = (2, 3, 4, 5)[choice]
        if tuple_len == 5:
            size = rng.choice([5, 8, 12, 20, 35, 60, 100])
        elif tuple_len == 4:
            size = rng.choice([4, 10, 25, 50, 100])
        else:
            size = rng.randint(2, 100)
        lo, hi = (-10, 10) if rng.random() < 0.7 else (-3, 3)
        mat = make_random_sym(rng, size, lo, hi, nonzero=(idx % 2 == 0 and rng.random() < 0.5))
        return format_case(tuple_len, mat)

    suite.random_cases(make_random_case, seeds=32, per_seed=1)

    def make_exhaustive():
        items = []
        idx = 0
        for diag_a in (-1, 0, 1):
            for off in (-1, 0, 1):
                for diag_b in (-1, 0, 1):
                    mat = [[diag_a, off], [off, diag_b]]
                    tuple_len = 2 + (idx % 4)
                    items.append((f"m{idx:02d}_k{tuple_len}", format_case(tuple_len, mat)))
                    idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "n100_k5_all_neg10", format_case(5, make_const(100, -10)))

    suite.add("09_max_output", "max_mod_minus_one", format_case(2, [[-3, 1], [1, 0]]))

    suite.add(
        "10_format",
        "blank_and_spaces",
        "\n  4   5  \n\n  -4  -3  -4  2  \n  -3  -6   1 -8 \n\n  -4   1 -10 -6 \n   2  -8  -6  0 \n\n",
    )

    suite.add("11_state", "block_pos_neg", format_case(5, make_block_diag(30, 15, 10, -10, 0)))
    suite.add("11_state", "block_neg_pos", format_case(5, make_block_diag(30, 15, -10, 10, 0)))

    suite.add("12_numeric", "n100_k2_all_neg10", format_case(2, make_const(100, -10)))
    suite.add("12_numeric", "n100_k3_all_neg10", format_case(3, make_const(100, -10)))
    suite.add("12_numeric", "n100_k4_all_neg10", format_case(4, make_const(100, -10)))
    suite.add("12_numeric", "n100_k5_neg_total", format_case(5, make_diagonal(100, 10, -10)))
    suite.add("12_numeric", "n2_k5_neg_mod", format_case(5, [[-1, 1], [1, -1]]))
    suite.add("12_numeric", "n100_k5_int16_edge", format_case(5, make_checker(100, 10, -10)))

    long_rng = random.Random(20269999)
    suite.add("13_long_run", "n100_k5_full_a", format_case(5, make_random_sym(long_rng, 100, -10, 10, nonzero=True)))
    suite.add("13_long_run", "n100_k5_full_b", format_case(5, make_random_sym(long_rng, 100, -10, 10, nonzero=True)))
    suite.add("13_long_run", "n100_k5_full_c", format_case(5, make_random_sym(long_rng, 100, -10, 10, nonzero=True)))

    ext_rng = random.Random(20267777)
    extreme_mat = [
        [10 if ext_rng.random() < 0.5 else -10 for _ in range(100)]
        for _ in range(100)
    ]
    for row in range(100):
        for col in range(row, 100):
            extreme_mat[col][row] = extreme_mat[row][col]
    suite.add("14_extreme", "n100_k5_pm10", format_case(5, extreme_mat))

    crlf_body = "4\t5\r\n-4\t-3\t-4\t2\r\n-3\t-6\t1\t-8\r\n-4\t1\t-10\t-6\r\n2\t-8\t-6\t0"
    suite.add("15_envelope", "crlf_tabs_no_eol", crlf_body, raw=True)
    lead_zeros = "004 +05\n-004 -003 -004 +002\n-003 -006 +001 -008\n-004 +001 -010 -006\n+002 -008 -006 -0\n"
    suite.add("15_envelope", "leading_zeros_plus", lead_zeros, raw=True)

    suite.skip(
        "16_recursion",
        "MATPROD has fixed loop depth K <= 5 and N <= 100 with no graph traversal, tree structure, or recursive decomposition.",
    )

    mem_rng = random.Random(20265555)
    suite.add("17_memory", "n100_k5_dense", format_case(5, make_random_sym(mem_rng, 100, -10, 10)))

    suite.skip(
        "18_precision",
        "MATPROD takes only integers in [-10, 10] and outputs an exact integer remainder modulo 1000000007 with no floating point math.",
    )

    suite.skip(
        "19_collision",
        "MATPROD indexes a dense N x N array directly by row and column with no hash table, dictionary, or key hashing.",
    )

    suite.add("20_heuristic_trap", "diag_only_n25_k5", format_case(5, make_diagonal(25, 10, 0)))
    suite.add("20_heuristic_trap", "neg_diag_pos_off_n25_k5", format_case(5, make_diagonal(25, -10, 1)))
    suite.add("20_heuristic_trap", "zero_diag_unit_off_n25_k5", format_case(5, make_diagonal(25, 0, 1)))
    suite.add("20_heuristic_trap", "one_hot_corner_n20_k5", format_case(5, make_block_diag(20, 1, 10, -1, 1)))

    suite.write()


if __name__ == "__main__":
    main()
