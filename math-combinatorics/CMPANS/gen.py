#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 4900000
MAX_OUTPUT_BYTES = 35000
PACK_SHIFT = 18
PACK_MASK = (1 << PACK_SHIFT) - 1
MAX_A2_ENTRY = 70000


def mat_square_direct(mat: list[list[int]]) -> list[list[int]]:
    n = len(mat)
    out = [[0] * n for _ in range(n)]
    for i in range(n):
        row_i = mat[i]
        out_i = out[i]
        for k in range(n):
            val = row_i[k]
            if val:
                row_k = mat[k]
                for j in range(n):
                    out_i[j] += val * row_k[j]
    return out


def mat_square_packed(mat: list[list[int]]) -> list[list[int]]:
    n = len(mat)
    packed = []
    for row in mat:
        val = 0
        for x in row:
            val = (val << PACK_SHIFT) | x
        packed.append(val)
    out = []
    for row in mat:
        acc = 0
        for k, a in enumerate(row):
            if a:
                acc += a * packed[k]
        out_row = [0] * n
        for j in range(n - 1, -1, -1):
            out_row[j] = acc & PACK_MASK
            acc >>= PACK_SHIFT
        out.append(out_row)
    return out


def oracle(text: str) -> str:
    tokens = text.split()
    pos = 0
    total = len(tokens)
    answers: list[str] = []
    while pos < total:
        n = int(tokens[pos])
        pos += 1
        if n == 0:
            break
        a = []
        for _ in range(n):
            a.append([int(tokens[pos + j]) for j in range(n)])
            pos += n
        b = []
        for _ in range(n):
            b.append([int(tokens[pos + j]) for j in range(n)])
            pos += n
        if any(x > MAX_A2_ENTRY for row in b for x in row):
            answers.append("NO")
            continue
        if n <= 30:
            exact = mat_square_direct(a)
        else:
            exact = mat_square_packed(a)
        answers.append("YES" if exact == b else "NO")
    return "\n".join(answers) + ("\n" if answers else "")


def format_case(a: list[list[int]], b: list[list[int]], sep: str = " ", eol: str = "\n") -> str:
    lines = [str(len(a))]
    for row in a:
        lines.append(sep.join(str(x) for x in row))
    for row in b:
        lines.append(sep.join(str(x) for x in row))
    return eol.join(lines)


def pack_cases(cases: list[str], blank: str = "\n\n", eol: str = "\n", trailing: bool = True) -> str:
    body = blank.join(cases) + blank + "0"
    if trailing:
        body += eol
    return body


def const_matrix(n: int, val: int) -> list[list[int]]:
    return [[val] * n for _ in range(n)]


def identity_matrix(n: int, val: int = 1) -> list[list[int]]:
    return [[val if i == j else 0 for j in range(n)] for i in range(n)]


def perm_matrix(n: int, shift: int = 1) -> list[list[int]]:
    return [[1 if (i + shift) % n == j else 0 for j in range(n)] for i in range(n)]


def clone_matrix(mat: list[list[int]]) -> list[list[int]]:
    return [row[:] for row in mat]


def run_self_checks() -> None:
    sample_a = [[2, 0, 1], [1, 0, 3], [1, 1, 0]]
    assert mat_square_direct(sample_a) == [[5, 1, 2], [5, 3, 1], [3, 0, 4]]
    assert mat_square_packed(sample_a) == [[5, 1, 2], [5, 3, 1], [3, 0, 4]]
    rng = random.Random(12345)
    for n in (1, 2, 5, 12):
        mat = [[rng.randint(0, 10) for _ in range(n)] for _ in range(n)]
        assert mat_square_direct(mat) == mat_square_packed(mat)


def build_sample() -> str:
    return (
        "3\n"
        "2 0 1\n"
        "1 0 3\n"
        "1 1 0\n"
        "5 1 2\n"
        "5 3 1\n"
        "3 0 4\n"
        "\n"
        "3\n"
        "2 0 1\n"
        "1 0 3\n"
        "1 1 0\n"
        "5 1 2\n"
        "5 3 2\n"
        "3 0 4\n"
        "\n"
        "0\n"
    )


def make_random_block(rng: random.Random, per_seed: int) -> str:
    cases = []
    for idx in range(per_seed):
        if idx % 20 == 0:
            n = rng.randint(5, 8)
        else:
            n = rng.randint(1, 5)
        small = (idx % 2 == 0)
        hi = 2 if small else 10
        a = [[rng.randint(0, hi) for _ in range(n)] for _ in range(n)]
        sq = mat_square_direct(a)
        mode = rng.randrange(4)
        if mode < 2:
            b = sq
        elif mode == 2:
            b = clone_matrix(sq)
            r = rng.randrange(n)
            c = rng.randrange(n)
            if b[r][c] == 0:
                b[r][c] = 1
            elif b[r][c] == 100000:
                b[r][c] = 99999
            else:
                b[r][c] += 1 if rng.randrange(2) else -1
        else:
            b = [[rng.randint(0, 100000) for _ in range(n)] for _ in range(n)]
        cases.append(format_case(a, b))
    return pack_cases(cases)


def make_exhaustive_cases() -> list[tuple[str, str]]:
    items = []
    for a_val in range(11):
        b_list = []
        for b_val in sorted({a_val * a_val, max(0, a_val * a_val - 1), a_val * a_val + 1, 0, 100, 100000}):
            b_list.append(format_case([[a_val]], [[b_val]]))
        items.append((f"n1_a{a_val:02d}", pack_cases(b_list)))
    bin_cases_yes = []
    bin_cases_no = []
    for bits in itertools.product((0, 1), repeat=4):
        a = [[bits[0], bits[1]], [bits[2], bits[3]]]
        sq = mat_square_direct(a)
        bin_cases_yes.append(format_case(a, sq))
        wrong = clone_matrix(sq)
        wrong[0][0] ^= 1
        bin_cases_no.append(format_case(a, wrong))
    items.append(("n2_binary_all_yes", pack_cases(bin_cases_yes)))
    items.append(("n2_binary_all_no", pack_cases(bin_cases_no)))
    return items


def build_suite() -> Suite:
    run_self_checks()
    root = Path(__file__).resolve().parent
    suite = Suite(
        "CMPANS",
        oracle,
        root,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(build_sample())

    suite.add("02_tiny", "n1_zero_yes", pack_cases([format_case([[0]], [[0]])]))
    suite.add("02_tiny", "n1_zero_no", pack_cases([format_case([[0]], [[1]])]))
    suite.add("02_tiny", "n1_one_yes", pack_cases([format_case([[1]], [[1]])]))
    suite.add("02_tiny", "n1_ten_yes", pack_cases([format_case([[10]], [[100]])]))
    suite.add("02_tiny", "n1_ten_no", pack_cases([format_case([[10]], [[99]])]))

    a_700_zero = const_matrix(700, 0)
    b_700_zero = const_matrix(700, 0)
    a_700_ten = const_matrix(700, 10)
    b_700_70k = const_matrix(700, 70000)
    b_700_100k = const_matrix(700, 100000)
    b_700_69999 = clone_matrix(b_700_70k)
    b_700_69999[699][699] = 69999
    b_700_70001 = clone_matrix(b_700_70k)
    b_700_70001[0][0] = 70001

    suite.add("03_boundary", "n1_max_b", pack_cases([format_case([[10]], [[100000]])]))
    suite.add("03_boundary", "n2_bounds", pack_cases([
        format_case([[0, 0], [0, 0]], [[0, 0], [0, 0]]),
        format_case([[10, 10], [10, 10]], [[200, 200], [200, 200]]),
        format_case([[10, 10], [10, 10]], [[200, 200], [200, 199]]),
        format_case([[10, 0], [0, 10]], [[100, 0], [0, 100]]),
    ]))
    suite.add("03_boundary", "n700_zero_yes", pack_cases([format_case(a_700_zero, b_700_zero)]))

    id_10 = identity_matrix(10, 1)
    id_10_sq = identity_matrix(10, 1)
    id_10_10 = identity_matrix(10, 10)
    id_10_10_sq = identity_matrix(10, 100)
    perm_15 = perm_matrix(15, 1)
    perm_15_sq = perm_matrix(15, 2)
    tri_12 = [[(i + j) % 11 if i <= j else 0 for j in range(12)] for i in range(12)]
    checker_14 = [[10 if (i + j) % 2 == 0 else 0 for j in range(14)] for i in range(14)]
    suite.add("04_structured", "identity_and_perm", pack_cases([
        format_case(id_10, id_10_sq),
        format_case(id_10_10, id_10_10_sq),
        format_case(perm_15, perm_15_sq),
        format_case(perm_15, perm_matrix(15, 3)),
    ]))
    suite.add("04_structured", "triangular_and_checker", pack_cases([
        format_case(tri_12, mat_square_direct(tri_12)),
        format_case(checker_14, mat_square_direct(checker_14)),
        format_case(const_matrix(20, 1), const_matrix(20, 20)),
        format_case(const_matrix(20, 10), const_matrix(20, 2000)),
    ]))
    suite.add("04_structured", "n700_perm_yes", pack_cases([format_case(perm_matrix(700, 1), perm_matrix(700, 2))]))

    adv_rng = random.Random(9991)
    a_adv = [[adv_rng.randint(0, 10) for _ in range(40)] for _ in range(40)]
    sq_adv = mat_square_packed(a_adv)
    adv_cases = [format_case(a_adv, sq_adv)]
    for (r, c, delta) in ((0, 0, 1), (0, 39, 1), (39, 0, 1), (39, 39, 1), (20, 20, -1)):
        wrong = clone_matrix(sq_adv)
        wrong[r][c] += delta if wrong[r][c] + delta >= 0 else 1
        adv_cases.append(format_case(a_adv, wrong))
    a_sparse = const_matrix(60, 0)
    a_sparse[0][30] = 10
    a_sparse[30][59] = 10
    b_sparse = mat_square_packed(a_sparse)
    adv_cases.append(format_case(a_sparse, b_sparse))
    b_sparse_bad = clone_matrix(b_sparse)
    b_sparse_bad[0][59] = 99
    adv_cases.append(format_case(a_sparse, b_sparse_bad))
    suite.add("05_adversarial", "single_cell_diffs", pack_cases(adv_cases))
    suite.add("05_adversarial", "n700_last_cell_diff", pack_cases([format_case(a_700_ten, b_700_69999)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "n700_max_bytes", pack_cases([format_case(a_700_ten, b_700_100k)]))

    many_yes = []
    for idx in range(10000):
        val = idx % 11
        if idx % 17 == 0:
            many_yes.append(format_case([[val]], [[val * val + 1]]))
        else:
            many_yes.append(format_case([[val]], [[val * val]]))
    suite.add("09_max_output", "ten_thousand_cases", pack_cases(many_yes))

    suite.add("10_format", "extra_blanks_and_spaces",
              "\n\n  3  \n  2   0  1\n1  0   3  \n1  1  0\n  5 1  2\n5  3 1\n3  0  4\n\n\n\n"
              "1\n  10  \n   100\n\n\n1\n10\n99\n\n   0   \n\n")

    mixed_a = [[2, 1], [3, 4]]
    mixed_sq = mat_square_direct(mixed_a)
    mixed_bad = [[7, 6], [18, 20]]
    suite.add("11_state", "mixed_sizes_repeat", pack_cases([
        format_case(a_adv, sq_adv),
        format_case([[0]], [[0]]),
        format_case(mixed_a, mixed_sq),
        format_case(mixed_a, mixed_bad),
        format_case(a_adv, sq_adv),
        format_case(mixed_a, mixed_sq),
        format_case([[10]], [[100]]),
        format_case([[10]], [[101]]),
    ]))

    suite.add("12_numeric", "n700_70k_yes_and_edges", pack_cases([
        format_case(a_700_ten, b_700_70k),
    ]))
    suite.add("12_numeric", "n700_70001_no", pack_cases([
        format_case(a_700_ten, b_700_70001),
    ]))

    suite.add("13_long_run", "three_n700_cases", pack_cases([
        format_case(a_700_ten, b_700_70k),
        format_case(perm_matrix(700, 3), perm_matrix(700, 6)),
        format_case(a_700_ten, b_700_69999),
    ]))

    suite.add("14_extreme", "two_n700_max_values", pack_cases([
        format_case(a_700_ten, b_700_70k),
        format_case(a_700_ten, b_700_100k),
    ]))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        "003\t\r\n002\t000\t001\r\n001\t000\t003\r\n001\t001\t000\r\n"
        "005\t001\t002\r\n005\t003\t001\r\n003\t000\t004\r\n   \r\n"
        "002\r\n001 002\r\n003 004\r\n007 010\r\n015 021\r\n\t\r\n000",
        raw=True,
        expected="YES\nNO\n",
    )

    suite.skip(
        "16_recursion",
        "The statement defines fixed-size matrix multiplication with no tree, graph search, or recursive structure.",
    )

    checker_700 = [[10 if (i + j) % 2 == 0 else 0 for j in range(700)] for i in range(700)]
    checker_700_sq = [[35000 if (i + j) % 2 == 0 else 0 for j in range(700)] for i in range(700)]
    suite.add("17_memory", "n700_full_dense", pack_cases([
        format_case(checker_700, checker_700_sq),
    ]))

    suite.skip(
        "18_precision",
        "All road counts and length-2 path counts are exact non-negative integers with no floating-point arithmetic.",
    )

    suite.skip(
        "19_collision",
        "Matrices are indexed directly by integer row and column positions with no hash table or key container.",
    )

    trap_a = const_matrix(6, 2)
    trap_sq = mat_square_direct(trap_a)
    trap_b = clone_matrix(trap_sq)
    trap_b[0][1] += 1
    trap_b[0][2] -= 1
    trap_b[1][1] -= 1
    trap_b[1][2] += 1
    trap_b2 = clone_matrix(trap_sq)
    trap_b2[0][1] += 1
    trap_b2[1][0] -= 1
    trap_b2[1][2] += 1
    trap_b2[2][1] -= 1
    trap_b2[2][0] += 1
    trap_b2[0][2] -= 1
    trap_big_a = const_matrix(100, 10)
    trap_big_b = const_matrix(100, 10000)
    trap_big_b[0][1] += 1
    trap_big_b[0][2] -= 1
    trap_big_b[1][1] -= 1
    trap_big_b[1][2] += 1
    suite.add("20_heuristic_trap", "same_row_col_trace_sums", pack_cases([
        format_case(trap_a, trap_b),
        format_case(trap_a, trap_b2),
        format_case(trap_big_a, trap_big_b),
        format_case(trap_a, trap_sq),
    ]))

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
