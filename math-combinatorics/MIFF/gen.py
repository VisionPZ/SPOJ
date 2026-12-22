#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = (
    "4 2\n"
    "1 1 1 1 \n"
    "1 1 0 1 \n"
    "0 0 0 1 \n"
    "0 1 0 1 \n"
    "\n"
    "3 7\n"
    "3 5 0 \n"
    "0 5 1 \n"
    "6 6 6 \n"
    "\n"
    "2 2\n"
    "1 1 \n"
    "1 0 \n"
    "\n"
    "3 5\n"
    "4 0 0 \n"
    "2 4 1 \n"
    "0 2 3 \n"
    "\n"
    "3 7\n"
    "0 1 4 \n"
    "6 1 2 \n"
    "2 1 1 \n"
    "\n"
    "0 0\n"
)

SAMPLE_OUTPUT = (
    "0 1 0 1 \n"
    "0 0 1 1 \n"
    "1 1 0 0 \n"
    "0 0 1 0 \n"
    "\n"
    "6 3 3 \n"
    "5 1 1 \n"
    "3 3 2 \n"
    "\n"
    "0 1 \n"
    "1 1 \n"
    "\n"
    "singular\n"
    "\n"
    "singular\n"
)

SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 29, 97, 257, 1009, 65521]
LARGE_PRIMES = [999983, 1000000007, 1000000009, 2147483647]
BELOW_DIRECT = 2999999929
ABOVE_DIRECT = 3000000019
HUGE_PRIME_1 = 1000000000039
MERSENNE_61 = (1 << 61) - 1

MAX_INPUT_TARGET = 250000
MAX_OUTPUT_TARGET = 250000


def invert_binary_oracle(dim, rows):
    left = [0] * dim
    right = [0] * dim
    for r in range(dim):
        mask = 0
        row = rows[r]
        for c in range(dim):
            if row[c] & 1:
                mask |= 1 << c
        left[r] = mask
        right[r] = 1 << r
    for col in range(dim):
        bit = 1 << col
        pivot = -1
        for r in range(col, dim):
            if left[r] & bit:
                pivot = r
                break
        if pivot == -1:
            return None
        if pivot != col:
            left[col], left[pivot] = left[pivot], left[col]
            right[col], right[pivot] = right[pivot], right[col]
        p_left = left[col]
        p_right = right[col]
        for r in range(col + 1, dim):
            if left[r] & bit:
                left[r] ^= p_left
                right[r] ^= p_right
    for col in range(dim - 1, -1, -1):
        bit = 1 << col
        p_right = right[col]
        for r in range(col):
            if left[r] & bit:
                left[r] ^= bit
                right[r] ^= p_right
    return [[(right[r] >> c) & 1 for c in range(dim)] for r in range(dim)]


def invert_prime_oracle(dim, prime, rows):
    aug_left = [[val % prime for val in row] for row in rows]
    aug_right = [[1 if r == c else 0 for c in range(dim)] for r in range(dim)]
    for col in range(dim):
        pivot = -1
        for r in range(col, dim):
            if aug_left[r][col] != 0:
                pivot = r
                break
        if pivot == -1:
            return None
        if pivot != col:
            aug_left[col], aug_left[pivot] = aug_left[pivot], aug_left[col]
            aug_right[col], aug_right[pivot] = aug_right[pivot], aug_right[col]
        inv_piv = pow(aug_left[col][col], prime - 2, prime)
        piv_left = aug_left[col]
        piv_right = aug_right[col]
        for c in range(col, dim):
            piv_left[c] = (piv_left[c] * inv_piv) % prime
        for c in range(dim):
            piv_right[c] = (piv_right[c] * inv_piv) % prime
        for r in range(col + 1, dim):
            factor = aug_left[r][col]
            if factor == 0:
                continue
            cur_left = aug_left[r]
            cur_right = aug_right[r]
            cur_left[col] = 0
            for c in range(col + 1, dim):
                cur_left[c] = (cur_left[c] - factor * piv_left[c]) % prime
            for c in range(dim):
                cur_right[c] = (cur_right[c] - factor * piv_right[c]) % prime
    for col in range(dim - 1, -1, -1):
        piv_right = aug_right[col]
        for r in range(col):
            factor = aug_left[r][col]
            if factor == 0:
                continue
            cur_right = aug_right[r]
            for c in range(dim):
                cur_right[c] = (cur_right[c] - factor * piv_right[c]) % prime
    return aug_right


def oracle(text):
    tokens = text.split()
    idx = 0
    total = len(tokens)
    blocks = []
    while idx + 1 < total:
        dim = int(tokens[idx])
        prime = int(tokens[idx + 1])
        idx += 2
        if dim == 0 and prime == 0:
            break
        rows = []
        for _ in range(dim):
            rows.append([int(tokens[idx + c]) for c in range(dim)])
            idx += dim
        if prime == 2:
            inv = invert_binary_oracle(dim, rows)
        else:
            inv = invert_prime_oracle(dim, prime, rows)
        if inv is None:
            blocks.append("singular\n")
        else:
            lines = [" ".join(str(val) for val in row) + " \n" for row in inv]
            blocks.append("".join(lines))
    if not blocks:
        return ""
    return "\n".join(blocks)


def verify_oracle_product(dim, prime, rows, inv):
    for r in range(dim):
        for c in range(dim):
            acc = 0
            for k in range(dim):
                acc = (acc + rows[r][k] * inv[k][c]) % prime
            expected = 1 if r == c else 0
            assert acc == expected


def invert_by_adjugate_2x2(prime, rows):
    det = (rows[0][0] * rows[1][1] - rows[0][1] * rows[1][0]) % prime
    if det == 0:
        return None
    inv_det = pow(det, prime - 2, prime)
    return [
        [(rows[1][1] * inv_det) % prime, ((-rows[0][1]) * inv_det) % prime],
        [((-rows[1][0]) * inv_det) % prime, (rows[0][0] * inv_det) % prime],
    ]


def check_oracle_asserts():
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    mat_2 = [[3, 5], [2, 6]]
    assert invert_prime_oracle(2, 11, mat_2) == invert_by_adjugate_2x2(11, mat_2)
    mat_big = [[1234567890123, 987654321098], [456789123456, 789123456789]]
    inv_big = invert_prime_oracle(2, MERSENNE_61, mat_big)
    assert inv_big is not None
    verify_oracle_product(2, MERSENNE_61, mat_big, inv_big)
    assert oracle("0 0\n") == ""


def fmt_block(dim, prime, rows):
    lines = [f"{dim} {prime}"]
    for row in rows:
        lines.append(" ".join(str(val) for val in row))
    return "\n".join(lines)


def fmt_case(blocks, separator="\n\n"):
    parts = [fmt_block(dim, prime, rows) for dim, prime, rows in blocks]
    parts.append("0 0")
    return separator.join(parts) + "\n"


def identity_matrix(dim):
    return [[1 if r == c else 0 for c in range(dim)] for r in range(dim)]


def anti_diag_matrix(dim, prime, scale=1):
    return [[(scale % prime) if r + c == dim - 1 else 0 for c in range(dim)] for r in range(dim)]


def random_matrix(rng, dim, prime):
    return [[rng.randrange(prime) for _ in range(dim)] for _ in range(dim)]


def random_invertible_matrix(rng, dim, prime):
    rows = [[0] * dim for _ in range(dim)]
    for r in range(dim):
        rows[r][r] = rng.randrange(1, prime)
        for c in range(r + 1, dim):
            rows[r][c] = rng.randrange(prime)
    for _ in range(dim * 3):
        src = rng.randrange(dim)
        dst = rng.randrange(dim)
        if src == dst:
            continue
        factor = rng.randrange(1, prime)
        src_row = rows[src]
        dst_row = rows[dst]
        for c in range(dim):
            dst_row[c] = (dst_row[c] + factor * src_row[c]) % prime
    rng.shuffle(rows)
    return rows


def random_singular_matrix(rng, dim, prime):
    rows = random_matrix(rng, dim, prime)
    if dim == 1:
        return [[0]]
    dst = rng.randrange(dim)
    src = (dst + 1 + rng.randrange(dim - 1)) % dim
    factor = rng.randrange(prime)
    rows[dst] = [(rows[src][c] * factor) % prime for c in range(dim)]
    return rows


def upper_triangular(rng, dim, prime):
    rows = [[0] * dim for _ in range(dim)]
    for r in range(dim):
        rows[r][r] = rng.randrange(1, prime)
        for c in range(r + 1, dim):
            rows[r][c] = rng.randrange(prime)
    return rows


def lower_triangular(rng, dim, prime):
    rows = [[0] * dim for _ in range(dim)]
    for r in range(dim):
        rows[r][r] = rng.randrange(1, prime)
        for c in range(r):
            rows[r][c] = rng.randrange(prime)
    return rows


def main():
    check_oracle_asserts()
    suite = Suite(
        "MIFF",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "empty_stream", "0 0\n")
    suite.add("02_tiny", "one_by_one_p2_inv", fmt_case([(1, 2, [[1]])]))
    suite.add("02_tiny", "one_by_one_p2_sing", fmt_case([(1, 2, [[0]])]))
    suite.add("02_tiny", "one_by_one_small_primes", fmt_case([
        (1, 3, [[2]]),
        (1, 5, [[3]]),
        (1, 7, [[0]]),
        (1, 1000000007, [[1000000006]]),
        (1, MERSENNE_61, [[MERSENNE_61 - 2]]),
    ]))
    suite.add("02_tiny", "two_by_two_zeros", fmt_case([
        (2, 2, [[0, 0], [0, 0]]),
        (2, 5, [[0, 0], [0, 0]]),
        (2, 7, [[1, 0], [0, 1]]),
    ]))
    suite.add("02_tiny", "one_by_one_identities", fmt_case([
        (1, 2, [[1]]),
        (1, 3, [[1]]),
        (1, 13, [[1]]),
        (1, BELOW_DIRECT, [[1]]),
        (1, ABOVE_DIRECT, [[1]]),
        (1, MERSENNE_61, [[1]]),
    ]))

    suite.add("03_boundary", "prime_thresholds", fmt_case([
        (5, 2, anti_diag_matrix(5, 2)),
        (5, 3, anti_diag_matrix(5, 3, 2)),
        (6, 2147483647, [[(2147483646 if r != c else 2147483645) for c in range(6)] for r in range(6)]),
        (5, BELOW_DIRECT, [[(BELOW_DIRECT - 1 - (r * 3 + c) % 7) for c in range(5)] for r in range(5)]),
        (5, ABOVE_DIRECT, [[(ABOVE_DIRECT - 1 - (r * 5 + c) % 11) for c in range(5)] for r in range(5)]),
        (4, HUGE_PRIME_1, [[(HUGE_PRIME_1 - 1 - r - c * 2) for c in range(4)] for r in range(4)]),
        (4, MERSENNE_61, [[(MERSENNE_61 - 1 - (r * 7 + c * 3)) for c in range(4)] for r in range(4)]),
    ]))
    rng_b = random.Random(3003)
    suite.add("03_boundary", "bin_word_edges", fmt_case([
        (63, 2, random_invertible_matrix(rng_b, 63, 2)),
        (64, 2, random_invertible_matrix(rng_b, 64, 2)),
        (65, 2, random_invertible_matrix(rng_b, 65, 2)),
        (128, 2, random_invertible_matrix(rng_b, 128, 2)),
    ]))

    rng_s = random.Random(4004)
    suite.add("04_structured", "identities_diags", fmt_case([
        (12, 2, identity_matrix(12)),
        (12, 1009, identity_matrix(12)),
        (10, 999983, [[(r + 1) * 1000 if r == c else 0 for c in range(10)] for r in range(10)]),
        (10, 17, [[1 if c == (r + 1) % 10 else 0 for c in range(10)] for r in range(10)]),
        (10, 2, [[1 if c == (r + 1) % 10 else 0 for c in range(10)] for r in range(10)]),
    ]))
    suite.add("04_structured", "triangular_and_sing", fmt_case([
        (15, 97, upper_triangular(rng_s, 15, 97)),
        (15, 97, lower_triangular(rng_s, 15, 97)),
        (12, 1000000007, [[1 for _ in range(12)] for _ in range(12)]),
        (12, 1000000007, [[(r + c) % 1000000007 for c in range(12)] for r in range(12)]),
        (10, 11, [[pow(r + 1, c, 11) for c in range(10)] for r in range(10)]),
    ]))
    suite.add("04_structured", "cauchy_and_hilbert", fmt_case([
        (8, 1000000007, [[pow(r + c + 1, 1000000005, 1000000007) for c in range(8)] for r in range(8)]),
        (12, 257, [[1 if r == c else (2 if r + 1 == c or c + 1 == r else 0) for c in range(12)] for r in range(12)]),
    ]))

    rng_a = random.Random(5005)
    shift_swap = [[1 if c == (r + 1) % 40 else 0 for c in range(40)] for r in range(40)]
    last_sing = identity_matrix(30)
    last_sing[29][29] = 0
    last_sing_bin = identity_matrix(70)
    last_sing_bin[69][69] = 0
    dense_chain = [[0] * 35 for _ in range(35)]
    for r in range(35):
        dense_chain[r][(r + 1) % 35] = rng_a.randrange(1, 1000000007)
        dense_chain[r][r] = rng_a.randrange(1, 1000000007) if r > 0 else 0
    suite.add("05_adversarial", "forced_swaps_and_last_pivot", fmt_case([
        (40, 1000000007, shift_swap),
        (40, 2, anti_diag_matrix(40, 2)),
        (30, 1000000007, last_sing),
        (70, 2, last_sing_bin),
        (35, 1000000007, dense_chain),
        (25, BELOW_DIRECT, random_invertible_matrix(rng_a, 25, BELOW_DIRECT)),
        (25, ABOVE_DIRECT, random_invertible_matrix(rng_a, 25, ABOVE_DIRECT)),
    ]))
    suite.add("05_adversarial", "dense_binary_swaps", fmt_case([
        (96, 2, random_invertible_matrix(rng_a, 96, 2)),
        (96, 2, random_singular_matrix(rng_a, 96, 2)),
    ]))

    def make_random_block(rng, per_seed):
        blocks = []
        items = 0
        while items < per_seed:
            choice = rng.randrange(10)
            if choice < 3:
                prime = 2
                dim = rng.randint(1, 18)
            elif choice < 7:
                prime = rng.choice(SMALL_PRIMES[1:])
                dim = rng.randint(1, 10)
            elif choice < 9:
                prime = rng.choice(LARGE_PRIMES)
                dim = rng.randint(1, 8)
            else:
                prime = rng.choice([BELOW_DIRECT, ABOVE_DIRECT, HUGE_PRIME_1, MERSENNE_61])
                dim = rng.randint(1, 5)
            kind = rng.randrange(4)
            if kind == 0:
                rows = random_singular_matrix(rng, dim, prime)
            elif kind == 1:
                rows = random_invertible_matrix(rng, dim, prime)
            else:
                rows = random_matrix(rng, dim, prime)
            blocks.append((dim, prime, rows))
            items += dim * dim
        return fmt_case(blocks)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        f2_blocks = []
        for mask in range(16):
            rows = [[(mask >> 0) & 1, (mask >> 1) & 1], [(mask >> 2) & 1, (mask >> 3) & 1]]
            f2_blocks.append((2, 2, rows))
        yield "all_2x2_f2", fmt_case(f2_blocks)
        f3_blocks = []
        for code in range(81):
            a = code % 3
            b = (code // 3) % 3
            c = (code // 9) % 3
            d = (code // 27) % 3
            f3_blocks.append((2, 3, [[a, b], [c, d]]))
        yield "all_2x2_f3", fmt_case(f3_blocks)
        f1_blocks = [(1, p, [[v]]) for p in (2, 3, 5, 7, 11) for v in range(p)]
        yield "all_1x1_small", fmt_case(f1_blocks)

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(8008)
    max_in_mat = random_invertible_matrix(rng_max, 160, 1000000007)
    suite.add("08_max_input", "dense_160_mod_1e9p7", fmt_case([(160, 1000000007, max_in_mat)]))

    rng_out = random.Random(9009)
    max_out_mat = random_invertible_matrix(rng_out, 165, 2147483647)
    suite.add("09_max_output", "dense_165_mod_2p31m1", fmt_case([(165, 2147483647, max_out_mat)]))

    suite.add("10_format", "extra_whitespace", (
        "\n\n   3   7   \n"
        "  3   5  0   \n\n"
        " 0  5   1\n"
        "6   6   6   \n\n\n"
        "2  2\n"
        "1 1\n"
        "1 0\n"
        "   0   0   \n"
    ))
    suite.add("10_format", "flattened_rows", "3 7 3 5 0 0 5 1 6 6 6 2 2 1 1 1 0 0 0\n")

    rng_st = random.Random(11011)
    suite.add("11_state", "mixed_sizes_and_primes", fmt_case([
        (20, 2, random_invertible_matrix(rng_st, 20, 2)),
        (5, 2, random_singular_matrix(rng_st, 5, 2)),
        (70, 2, random_invertible_matrix(rng_st, 70, 2)),
        (15, 7, random_invertible_matrix(rng_st, 15, 7)),
        (15, 7, random_singular_matrix(rng_st, 15, 7)),
        (30, 1000000007, random_invertible_matrix(rng_st, 30, 1000000007)),
        (8, 2, random_invertible_matrix(rng_st, 8, 2)),
        (6, MERSENNE_61, random_invertible_matrix(rng_st, 6, MERSENNE_61)),
        (12, 2, random_singular_matrix(rng_st, 12, 2)),
        (12, 2, identity_matrix(12)),
    ]))

    rng_num = random.Random(12012)
    suite.add("12_numeric", "large_primes_and_max_entries", fmt_case([
        (6, BELOW_DIRECT, [[BELOW_DIRECT - 1 if r != c else BELOW_DIRECT - 2 for c in range(6)] for r in range(6)]),
        (6, ABOVE_DIRECT, [[ABOVE_DIRECT - 1 if r != c else ABOVE_DIRECT - 2 for c in range(6)] for r in range(6)]),
        (8, HUGE_PRIME_1, random_invertible_matrix(rng_num, 8, HUGE_PRIME_1)),
        (8, MERSENNE_61, random_invertible_matrix(rng_num, 8, MERSENNE_61)),
        (5, MERSENNE_61, [[MERSENNE_61 - 1 for _ in range(5)] for _ in range(5)]),
        (4, 2147483647, [[2147483646 if r == c else 2147483645 for c in range(4)] for r in range(4)]),
    ]))
    suite.add("12_numeric", "dense_mersenne_61_and_above_direct", fmt_case([
        (20, ABOVE_DIRECT, random_invertible_matrix(rng_num, 20, ABOVE_DIRECT)),
        (18, MERSENNE_61, random_invertible_matrix(rng_num, 18, MERSENNE_61)),
        (12, MERSENNE_61, random_singular_matrix(rng_num, 12, MERSENNE_61)),
    ]))

    rng_lr = random.Random(13013)
    long_blocks = []
    for i in range(18):
        if i % 3 == 0:
            long_blocks.append((80, 2, random_invertible_matrix(rng_lr, 80, 2)))
        elif i % 3 == 1:
            long_blocks.append((45, 1000000007, random_invertible_matrix(rng_lr, 45, 1000000007)))
        else:
            long_blocks.append((40, 1000000007, random_singular_matrix(rng_lr, 40, 1000000007)))
    suite.add("13_long_run", "eighteen_mixed_dense", fmt_case(long_blocks))
    suite.add("13_long_run", "single_dense_170", fmt_case([
        (170, 1000000007, random_invertible_matrix(rng_lr, 170, 1000000007))
    ]))

    rng_ex = random.Random(14014)
    suite.add("14_extreme", "combined_high_cost", fmt_case([
        (140, 2147483647, random_invertible_matrix(rng_ex, 140, 2147483647)),
        (20, MERSENNE_61, random_invertible_matrix(rng_ex, 20, MERSENNE_61)),
        (180, 2, random_invertible_matrix(rng_ex, 180, 2)),
        (15, 2147483647, random_singular_matrix(rng_ex, 15, 2147483647)),
    ]))
    suite.add("14_extreme", "dense_130_above_direct", fmt_case([
        (130, ABOVE_DIRECT, random_invertible_matrix(rng_ex, 130, ABOVE_DIRECT)),
        (130, BELOW_DIRECT, random_invertible_matrix(rng_ex, 130, BELOW_DIRECT)),
    ]))

    env_text = (
        "0004\t0002   \r\n"
        "001\t1\t01\t0001   \r\n"
        "  \t  \r\n"
        "1 1 0 1\r\n"
        "0 0 0 1\r\n"
        "0 1 0 1 \r\n"
        "\r\n"
        "0003\t00007\r\n"
        "03 005 000\r\n"
        "00 5 01\r\n"
        "006 6 006\r\n"
        "0000\t0000"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", env_text, expected=oracle(env_text), raw=True)

    suite.skip(
        "16_recursion",
        "Gauss-Jordan elimination is purely iterative with zero recursion in the algorithm or input.",
    )

    rng_mem = random.Random(17017)
    suite.add("17_memory", "large_bin_and_prime", fmt_case([
        (240, 2, random_invertible_matrix(rng_mem, 240, 2)),
        (120, 1000000007, random_invertible_matrix(rng_mem, 120, 1000000007)),
    ]))

    suite.skip(
        "18_precision",
        "All matrix arithmetic is exact integer math modulo a prime with no floating point.",
    )
    suite.skip(
        "19_collision",
        "The solution stores matrices in flat dense arrays and bitsets with no hash tables.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Matrix inversion over a finite field is exact algebra with no greedy choice or heuristic.",
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
