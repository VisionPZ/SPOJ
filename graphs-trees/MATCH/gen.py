#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 3 + 20 * (4 + 300 * 301)
MAX_OUTPUT_BYTES = 20 * 5


def permanent_parity_dp(rows):
    size = len(rows)
    full = 1 << size
    counts = [0] * full
    counts[0] = 1
    for mask in range(full - 1):
        current = counts[mask]
        if current == 0:
            continue
        row_index = mask.bit_count()
        row = rows[row_index]
        available = (~mask) & (full - 1)
        while available:
            bit = available & -available
            col_index = bit.bit_length() - 1
            if row[col_index] == "1":
                counts[mask | bit] += current
            available ^= bit
    return (counts[full - 1] & 1) == 1


def det_mod2_bigint(rows):
    size = len(rows)
    bit_rows = [int(row, 2) for row in rows]
    for col in range(size):
        bit = 1 << (size - 1 - col)
        pivot = -1
        for row_index in range(col, size):
            if bit_rows[row_index] & bit:
                pivot = row_index
                break
        if pivot == -1:
            return False
        if pivot != col:
            bit_rows[col], bit_rows[pivot] = bit_rows[pivot], bit_rows[col]
        pivot_val = bit_rows[col]
        for row_index in range(col + 1, size):
            if bit_rows[row_index] & bit:
                bit_rows[row_index] ^= pivot_val
    return True


def oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(test_count):
        size = int(tokens[pos])
        pos += 1
        rows = tokens[pos : pos + size]
        pos += size
        if len(rows) != size or any(len(row) != size for row in rows):
            raise ValueError("malformed matrix in input")
        if size <= 10:
            is_odd = permanent_parity_dp(rows)
        else:
            is_odd = det_mod2_bigint(rows)
        answers.append("Odd" if is_odd else "Even")
    return "\n".join(answers) + "\n"


def format_case(matrices):
    parts = [str(len(matrices))]
    for rows in matrices:
        parts.append(str(len(rows)))
        parts.extend(rows)
    return "\n".join(parts) + "\n"


def make_identity(size):
    return ["".join("1" if row == col else "0" for col in range(size)) for row in range(size)]


def make_antidiagonal(size):
    return ["".join("1" if row + col == size - 1 else "0" for col in range(size)) for row in range(size)]


def make_zero(size):
    line = "0" * size
    return [line for _ in range(size)]


def make_one(size):
    line = "1" * size
    return [line for _ in range(size)]


def make_upper_triangular(size, include_diag=True):
    rows = []
    for row in range(size):
        prefix = "0" * (row if include_diag else row + 1)
        suffix = "1" * (size - len(prefix))
        rows.append(prefix + suffix)
    return rows


def make_lower_triangular(size):
    rows = []
    for row in range(size):
        rows.append("1" * (row + 1) + "0" * (size - row - 1))
    return rows


def make_checkerboard(size, phase=0):
    rows = []
    for row in range(size):
        rows.append("".join("1" if ((row + col + phase) & 1) == 0 else "0" for col in range(size)))
    return rows


def make_derangement(size):
    return ["".join("0" if row == col else "1" for col in range(size)) for row in range(size)]


def make_cycle(size):
    if size == 1:
        return ["1"]
    rows = []
    for row in range(size):
        chars = ["0"] * size
        chars[row] = "1"
        chars[(row + 1) % size] = "1"
        rows.append("".join(chars))
    return rows


def make_block_diagonal(blocks):
    total = sum(len(block) for block in blocks)
    rows = []
    offset = 0
    for block in blocks:
        bsize = len(block)
        left = "0" * offset
        right = "0" * (total - offset - bsize)
        for line in block:
            rows.append(left + line + right)
        offset += bsize
    return rows


def make_random_matrix(rng, size, prob=0.5):
    if prob == 0.5:
        rows = []
        for _ in range(size):
            val = rng.getrandbits(size)
            rows.append(f"{val:0{size}b}")
        return rows
    return [
        "".join("1" if rng.random() < prob else "0" for _ in range(size))
        for _ in range(size)
    ]


def make_random_full_rank(rng, size, density=0.5):
    rows = []
    for row in range(size):
        chars = ["0"] * size
        chars[row] = "1"
        for col in range(row + 1, size):
            if rng.random() < density:
                chars[col] = "1"
        rows.append("".join(chars))
    row_order = list(range(size))
    col_order = list(range(size))
    rng.shuffle(row_order)
    rng.shuffle(col_order)
    permuted = []
    for row_index in row_order:
        src = rows[row_index]
        permuted.append("".join(src[col_index] for col_index in col_order))
    return permuted


def make_last_row_xor_combo(rng, size):
    base = make_random_full_rank(rng, size, 0.5)
    last_val = 0
    for row in base[:-1]:
        last_val ^= int(row, 2)
    base[-1] = f"{last_val:0{size}b}"
    return base


def make_last_col_fail(rng, size):
    rows = make_random_full_rank(rng, size, 0.5)
    if det_mod2_bigint(rows):
        xor_mask = 0
        for row_index in range(size - 1):
            xor_mask ^= int(rows[row_index], 2)
        rows[size - 1] = f"{xor_mask:0{size}b}"
    return rows


def make_late_pivot(size):
    rows = []
    for row in range(size - 1):
        chars = ["0"] * size
        chars[row + 1] = "1"
        rows.append("".join(chars))
    last = ["0"] * size
    last[0] = "1"
    rows.append("".join(last))
    return rows


def make_hessenberg(size):
    rows = []
    for row in range(size):
        chars = ["0"] * size
        start = max(0, row - 1)
        for col in range(start, size):
            chars[col] = "1"
        rows.append("".join(chars))
    return rows


def make_word_boundary_pivots(size):
    rows = []
    for row in range(size):
        chars = ["0"] * size
        if row % 64 in (0, 63) or row == size - 1:
            chars[row] = "1"
        else:
            chars[row] = "1"
            chars[(row + 64) % size] = "1" if row + 64 < size else "0"
        rows.append("".join(chars))
    rows = [rows[index] for index in range(size - 1, -1, -1)]
    return rows


def make_rank_one_deficient_identity(size):
    rows = make_identity(size)
    rows[-1] = "0" * size
    return rows


def make_dense_even_by_row_dup(rng, size):
    rows = make_random_full_rank(rng, size, 0.5)
    rows[-1] = rows[0]
    return rows


def verify_oracle():
    sample = "2 \n1\n1\n4\n1100\n1100\n0011\n0011\n"
    assert oracle(sample) == "Odd\nEven\n"
    rng = random.Random(424242)
    for size in range(1, 9):
        for _ in range(12):
            mat = make_random_matrix(rng, size, 0.5)
            assert permanent_parity_dp(mat) == det_mod2_bigint(mat)
            transposed = ["".join(mat[r][c] for r in range(size)) for c in range(size)]
            assert det_mod2_bigint(mat) == det_mod2_bigint(transposed)
    for size in range(1, 16):
        assert det_mod2_bigint(make_derangement(size)) == (size % 2 == 0)
        assert det_mod2_bigint(make_identity(size)) is True
        assert det_mod2_bigint(make_upper_triangular(size)) is True
        if size >= 2:
            assert det_mod2_bigint(make_cycle(size)) is False


def build_suite():
    verify_oracle()
    suite = Suite(
        "MATCH",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2 \n1\n1\n4\n1100\n1100\n0011\n0011\n")

    suite.add("02_tiny", "n1_zero", format_case([["0"]]))
    suite.add("02_tiny", "n1_one", format_case([["1"]]))
    suite.add("02_tiny", "n1_pair", format_case([["0"], ["1"]]))
    suite.add("02_tiny", "n2_pair", format_case([make_zero(2), make_antidiagonal(2)]))
    suite.add("02_tiny", "n3_id", format_case([make_identity(3)]))
    suite.add("02_tiny", "n3_cycle", format_case([make_cycle(3)]))

    word_sizes = [63, 64, 65, 127, 128, 129, 255, 256, 257, 299, 300]
    suite.add("03_boundary", "word_sizes_odd", format_case([make_upper_triangular(s) for s in word_sizes]))
    suite.add("03_boundary", "word_sizes_even", format_case([make_rank_one_deficient_identity(s) for s in word_sizes]))
    suite.add("03_boundary", "t20_n1_mix", format_case([["1"] if idx % 2 == 0 else ["0"] for idx in range(20)]))
    suite.add("03_boundary", "n300_single_odd", format_case([make_antidiagonal(300)]))
    suite.add("03_boundary", "n300_single_even", format_case([make_one(300)]))

    suite.add("04_structured", "identity_set", format_case([make_identity(s) for s in (1, 2, 5, 16, 64, 128, 300)]))
    suite.add("04_structured", "antidiag_set", format_case([make_antidiagonal(s) for s in (1, 2, 7, 63, 65, 200, 300)]))
    suite.add("04_structured", "triangular_set", format_case([
        make_upper_triangular(15, True),
        make_upper_triangular(15, False),
        make_lower_triangular(64),
        make_upper_triangular(65, True),
        make_lower_triangular(300),
    ]))
    suite.add("04_structured", "zero_one_checker", format_case([
        make_zero(10),
        make_one(10),
        make_checkerboard(8, 0),
        make_checkerboard(8, 1),
        make_zero(300),
        make_one(300),
    ]))
    suite.add("04_structured", "block_diag", format_case([
        make_block_diagonal([make_identity(3), make_antidiagonal(4), make_identity(5)]),
        make_block_diagonal([make_identity(3), make_one(2), make_identity(5)]),
        make_block_diagonal([make_derangement(4), make_derangement(6), make_upper_triangular(7)]),
        make_block_diagonal([make_cycle(5), make_identity(10)]),
    ]))

    adv_rng = random.Random(20260501)
    suite.add("05_adversarial", "late_pivot_300", format_case([
        make_late_pivot(300),
        make_late_pivot(299),
        make_late_pivot(64),
    ]))
    suite.add("05_adversarial", "hessenberg_300", format_case([
        make_hessenberg(300),
        make_hessenberg(129),
        make_hessenberg(65),
    ]))
    suite.add("05_adversarial", "last_row_xor_combo_300", format_case([
        make_last_row_xor_combo(adv_rng, 300),
        make_last_row_xor_combo(adv_rng, 192),
        make_last_row_xor_combo(adv_rng, 64),
    ]))
    suite.add("05_adversarial", "last_col_fail_300", format_case([
        make_last_col_fail(adv_rng, 300),
        make_last_col_fail(adv_rng, 256),
        make_last_col_fail(adv_rng, 128),
    ]))
    suite.add("05_adversarial", "word_boundary_pivots_300", format_case([
        make_word_boundary_pivots(300),
        make_word_boundary_pivots(128),
        make_word_boundary_pivots(64),
    ]))

    def make_random_block(rng, _per_seed):
        count = rng.randint(5, 12)
        mats = []
        for idx in range(count):
            choice = rng.randrange(4)
            if choice == 0:
                size = rng.randint(1, 10)
            elif choice == 1:
                size = rng.randint(11, 64)
            elif choice == 2:
                size = rng.randint(65, 140)
            else:
                size = rng.randint(141, 220)
            if idx % 3 == 0:
                mats.append(make_random_full_rank(rng, size, rng.choice((0.2, 0.5, 0.8))))
            else:
                mats.append(make_random_matrix(rng, size, rng.choice((0.05, 0.25, 0.5, 0.75, 0.95))))
        return format_case(mats)

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    def make_exhaustive_n2():
        for mask in range(16):
            bits = f"{mask:04b}"
            rows = [bits[:2], bits[2:]]
            yield f"n2_m{mask:02d}", format_case([rows])

    suite.exhaustive_cases(make_exhaustive_n2)

    max_rng = random.Random(20260801)
    suite.add(
        "08_max_input",
        "t20_n300_dense",
        format_case([make_random_matrix(max_rng, 300, 0.5) for _ in range(20)]),
    )

    even_rng = random.Random(20260901)
    suite.add(
        "09_max_output",
        "t20_all_even",
        format_case([make_dense_even_by_row_dup(even_rng, 300) for _ in range(20)]),
    )
    odd_rng = random.Random(20260902)
    suite.add(
        "09_max_output",
        "t20_all_odd",
        format_case([make_random_full_rank(odd_rng, 300, 0.5) for _ in range(20)]),
    )
    suite.add(
        "09_max_output",
        "t20_alternating_parity",
        format_case([
            make_identity(idx + 2) if idx % 2 == 0 else make_one(idx + 2) for idx in range(20)
        ]),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n\n  3  \n\n  2  \n 10 \n 01 \n\n  3 \n110\n011\n101\n\n  1\n1\n\n",
    )
    suite.add(
        "10_format",
        "leading_zeros",
        "03\n001\n1\n002\n11\n01\n0004\n1000\n0100\n0010\n0001\n",
    )

    state_rng = random.Random(20261101)
    suite.add(
        "11_state",
        "big_small_dirty",
        format_case([
            make_one(300),
            ["1"],
            make_zero(1),
            make_one(64),
            make_identity(64),
            make_random_full_rank(state_rng, 300, 0.5),
            make_identity(2),
            make_zero(2),
            make_antidiagonal(65),
            make_one(65),
            make_upper_triangular(128, True),
            make_rank_one_deficient_identity(128),
            make_identity(1),
            make_zero(300),
            make_identity(300),
            make_derangement(299),
            make_derangement(300),
            make_cycle(10),
            make_identity(10),
            make_random_matrix(state_rng, 300, 0.7),
        ]),
    )

    suite.add(
        "12_numeric",
        "derangements_1_to_20",
        format_case([make_derangement(size) for size in range(1, 21)]),
    )
    suite.add(
        "12_numeric",
        "derangements_large",
        format_case([
            make_derangement(297),
            make_derangement(298),
            make_derangement(299),
            make_derangement(300),
            make_one(300),
        ]),
    )

    long_rng = random.Random(20261301)
    suite.add(
        "13_long_run",
        "t20_n300_full_rank",
        format_case([make_random_full_rank(long_rng, 300, 0.5) for _ in range(20)]),
    )

    ext_rng = random.Random(20261401)
    extreme_mats = [
        make_late_pivot(300),
        make_hessenberg(300),
        make_last_row_xor_combo(ext_rng, 300),
        make_last_col_fail(ext_rng, 300),
        make_word_boundary_pivots(300),
        make_derangement(300),
        make_lower_triangular(300),
        make_upper_triangular(300, True),
        make_one(300),
        make_zero(300),
    ]
    for _ in range(10):
        extreme_mats.append(make_random_full_rank(ext_rng, 300, 0.5))
    suite.add("14_extreme", "t20_n300_combined_max", format_case(extreme_mats))

    env_body = "03\t \r\n\r\n02 \t\r\n11\r\n01\r\n04\t\r\n1000\r\n1100\r\n1110\r\n1111\r\n01\r\n0"
    suite.add("15_envelope", "crlf_tabs_no_eof_nl", env_body, expected=oracle(env_body), raw=True)
    env_body2 = "  \t2\r\n\t3\r\n011\r\n101\r\n110\r\n3\r\n111\r\n011\r\n001"
    suite.add("15_envelope", "leading_ws_no_eof_nl", env_body2, expected=oracle(env_body2), raw=True)

    suite.skip(
        "16_recursion",
        "Bipartite matching parity uses iterative GF(2) row elimination over a 300x300 matrix without recursion.",
    )

    mem_rng = random.Random(20261701)
    suite.add(
        "17_memory",
        "t20_n300_full_allocation",
        format_case([make_random_matrix(mem_rng, 300, 0.85) for _ in range(20)]),
    )

    suite.skip(
        "18_precision",
        "Input contains only 0/1 adjacency bits and parity lives in GF(2), so no floating-point arithmetic exists.",
    )
    suite.skip(
        "19_collision",
        "Direct 300x300 bitset elimination indexes rows and columns by position without any hash table or key lookup.",
    )

    cycle_plus_one = make_cycle(6)
    upper_trap = make_upper_triangular(20, True)
    upper_plus_edge = list(upper_trap)
    upper_plus_edge[-1] = "1" + upper_plus_edge[-1][1:]
    suite.add(
        "20_heuristic_trap",
        "hall_and_greedy_trap",
        format_case([
            cycle_plus_one,
            make_cycle(10),
            make_cycle(300),
            make_one(3),
            upper_trap,
            upper_plus_edge,
        ]),
    )

    return suite


def main():
    suite = build_suite()
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases across {len(report['classes'])} slots "
        f"(seeds={report['random_seed_count']}, max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']})"
    )


if __name__ == "__main__":
    main()
