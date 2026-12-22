#!/usr/bin/env python3
from fractions import Fraction
from math import gcd
from pathlib import Path
import random
import string
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """2
2
a+b=5
b-a=1
3
5u-5z+4=0
8k-3z=-2
9k-u=u
"""

SAMPLE_OUTPUT = """a=2
b=3

k=-4/55
u=-18/55
z=26/55
"""

MAX_INPUT_TARGET = 3 + 99 * (3 + 20 * 101)
MAX_OUTPUT_TARGET = 99 * (20 * 43) + 98


def parse_equation(eq):
    eq = eq.strip()
    coeffs = [0] * 26
    rhs = 0
    side = 1
    sgn = 1
    i = 0
    n = len(eq)
    while i < n:
        ch = eq[i]
        if ch == "=":
            side = -1
            sgn = 1
            i += 1
        elif ch == "+":
            sgn = 1
            i += 1
        elif ch == "-":
            sgn = -1
            i += 1
        elif ch.isdigit():
            val = 0
            while i < n and eq[i].isdigit():
                val = val * 10 + (ord(eq[i]) - 48)
                i += 1
            if i < n and "a" <= eq[i] <= "z":
                coeffs[ord(eq[i]) - 97] += side * sgn * val
                i += 1
            else:
                rhs -= side * sgn * val
            sgn = 1
        elif "a" <= ch <= "z":
            coeffs[ord(ch) - 97] += side * sgn
            i += 1
            sgn = 1
        else:
            raise ValueError(f"unexpected char {ch!r} in {eq!r}")
    return coeffs, rhs


def solve_system_oracle(eqs):
    parsed = [parse_equation(eq) for eq in eqs]
    used = [v for v in range(26) if any(c[v] != 0 for c, _ in parsed)]
    n = len(eqs)
    assert len(used) == n, f"expected {n} vars, got {len(used)} in {eqs}"
    mat = [[Fraction(c[v]) for v in used] + [Fraction(r)] for c, r in parsed]
    for col in range(n):
        piv = None
        for row in range(col, n):
            if mat[row][col] != 0:
                piv = row
                break
        assert piv is not None, f"singular matrix for {eqs}"
        if piv != col:
            mat[col], mat[piv] = mat[piv], mat[col]
        pv = mat[col][col]
        for j in range(col, n + 1):
            mat[col][j] /= pv
        for row in range(n):
            if row != col and mat[row][col] != 0:
                f = mat[row][col]
                for j in range(col, n + 1):
                    mat[row][j] -= f * mat[col][j]
    sol = [mat[i][n] for i in range(n)]
    for coeffs, rhs in parsed:
        lhs = sum(coeffs[used[i]] * sol[i] for i in range(n))
        assert lhs == rhs, f"residual mismatch: {lhs} != {rhs}"
    lines = []
    for i, v in enumerate(used):
        val = sol[i]
        letter = chr(97 + v)
        if val.denominator == 1:
            lines.append(f"{letter}={val.numerator}")
        else:
            assert gcd(abs(val.numerator), val.denominator) == 1
            lines.append(f"{letter}={val.numerator}/{val.denominator}")
    return "\n".join(lines)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t = int(tokens[pos])
    pos += 1
    assert 1 <= t < 100
    blocks = []
    for _ in range(t):
        n = int(tokens[pos])
        pos += 1
        assert 1 <= n < 21
        eqs = tokens[pos : pos + n]
        pos += n
        assert len(eqs) == n
        blocks.append(solve_system_oracle(eqs))
    assert pos == len(tokens)
    return "\n\n".join(blocks) + "\n"


def fmt_term(coef, letter, first):
    if coef == 0:
        return ""
    sign = ""
    if coef < 0:
        sign = "-"
        mag = -coef
    else:
        sign = "" if first else "+"
        mag = coef
    if letter is None:
        return f"{sign}{mag}"
    if mag == 1:
        return f"{sign}{letter}"
    return f"{sign}{mag}{letter}"


def encode_linear_equation(row_coeffs, rhs, letters, rng):
    left = []
    right = []
    for idx, ch in enumerate(letters):
        c = row_coeffs[idx]
        if c == 0:
            continue
        if rng.random() < 0.35 and abs(c) <= 99:
            right.append((-c, ch))
        else:
            left.append((c, ch))
    if rhs != 0:
        if rng.random() < 0.3:
            left.append((-rhs, None))
        else:
            right.append((rhs, None))
    rng.shuffle(left)
    rng.shuffle(right)
    if rng.random() < 0.25 and left:
        spare = rng.choice(letters)
        k = rng.randint(1, 9)
        if rng.random() < 0.5:
            left.append((k, spare))
            left.append((-k, spare))
        else:
            left.append((k, spare))
            right.append((k, spare))
    sl = "".join(fmt_term(c, ch, i == 0) for i, (c, ch) in enumerate(left)) or "0"
    sr = "".join(fmt_term(c, ch, i == 0) for i, (c, ch) in enumerate(right)) or "0"
    eq = f"{sl}={sr}"
    if len(eq) <= 100:
        return eq
    sl = "".join(
        fmt_term(row_coeffs[i], letters[i], j == 0)
        for j, i in enumerate([k for k in range(len(letters)) if row_coeffs[k] != 0])
    ) or "0"
    return f"{sl}={rhs}"


def pad_equation_to_100(eq, letter):
    pad_unit = f"+{letter}-{letter}"
    lhs, rhs = eq.split("=", 1)
    while len(lhs) + 1 + len(rhs) + len(pad_unit) <= 100:
        lhs += pad_unit
    rem = 100 - (len(lhs) + 1 + len(rhs))
    if rem == 2:
        lhs += "+0"
    elif rem == 3:
        lhs += "+00"
    elif rem == 1:
        lhs = lhs.replace(f"+{letter}-{letter}", f"+{letter}+{letter}-{letter}-{letter}", 0)
        if rhs == "0":
            rhs = "00"
        else:
            lhs = f"+{lhs}"
    eq_out = f"{lhs}={rhs}"
    if len(eq_out) < 100:
        extra = 100 - len(eq_out)
        if extra == 1:
            if lhs[0].isdigit():
                lhs = "0" + lhs
            elif rhs[0].isdigit():
                rhs = "0" + rhs
            else:
                lhs = "+" + lhs
            eq_out = f"{lhs}={rhs}"
    assert len(eq_out) <= 100
    return eq_out


def make_case_text(systems):
    lines = [str(len(systems))]
    for eqs in systems:
        lines.append(str(len(eqs)))
        lines.extend(eqs)
    return "\n".join(lines) + "\n"


def is_invertible(mat):
    n = len(mat)
    work = [[Fraction(v) for v in row] for row in mat]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if work[r][col] != 0:
                piv = r
                break
        if piv is None:
            return False
        if piv != col:
            work[col], work[piv] = work[piv], work[col]
        pv = work[col][col]
        for r in range(col + 1, n):
            if work[r][col] != 0:
                f = work[r][col] / pv
                for j in range(col, n):
                    work[r][j] -= f * work[col][j]
    return True


def make_cyclic_19digit_system(letters, a_vals, b_vals, rhs_vals):
    n = len(letters)
    eqs = []
    for i in range(n):
        j = (i + 1) % n
        lhs = fmt_term(a_vals[i], letters[i], True) + fmt_term(-b_vals[i], letters[j], False)
        eqs.append(f"{lhs}={rhs_vals[i]}")
    return eqs


def make_max_output_case(pad_100=False, seed=0):
    rng = random.Random(9000 + seed)
    systems = []
    base_a = [9] * 19 + [6]
    base_b = [8] * 20
    for tc in range(99):
        letters = sorted(rng.sample(string.ascii_lowercase, 20))
        a_vals = base_a[:]
        b_vals = base_b[:]
        a_vals[tc % 20], a_vals[19] = a_vals[19], a_vals[tc % 20]
        rhs_vals = []
        for i in range(20):
            if (i + tc) % 2 == 0:
                rhs_vals.append(-1)
            elif i == (tc * 3) % 20:
                rhs_vals.append(-1)
            else:
                rhs_vals.append(0)
        eqs = make_cyclic_19digit_system(letters, a_vals, b_vals, rhs_vals)
        if pad_100:
            eqs = [pad_equation_to_100(eq, letters[i]) for i, eq in enumerate(eqs)]
        systems.append(eqs)
    return make_case_text(systems)


def make_dense_bounded_system(rng, n, max_abs=9, letters=None):
    if letters is None:
        letters = sorted(rng.sample(string.ascii_lowercase, n))
    while True:
        mat = [[rng.randint(-max_abs, max_abs) for _ in range(n)] for _ in range(n)]
        if not any(any(row[c] != 0 for row in mat) for c in range(n)):
            continue
        if is_invertible(mat):
            break
    rhs = [rng.randint(-99, 99) for _ in range(n)]
    eqs = [encode_linear_equation(mat[r], rhs[r], letters, rng) for r in range(n)]
    return eqs


def make_random_system(rng, n, max_abs=99):
    letters = sorted(rng.sample(string.ascii_lowercase, n))
    if n <= 8:
        lo, hi = -max_abs, max_abs
    else:
        lo, hi = -7, 7
    while True:
        mat = []
        for r in range(n):
            row = [0] * n
            k = rng.randint(1, min(n, max(2, n // 2 + 1)))
            cols = rng.sample(range(n), k)
            for c in cols:
                val = rng.randint(lo, hi)
                while val == 0:
                    val = rng.randint(lo, hi)
                row[c] = val
            mat.append(row)
        if any(all(mat[r][c] == 0 for r in range(n)) for c in range(n)):
            continue
        if is_invertible(mat):
            break
    rhs = [rng.randint(-99, 99) for _ in range(n)]
    return [encode_linear_equation(mat[r], rhs[r], letters, rng) for r in range(n)]


def make_random_block(rng, per_seed):
    count = rng.randint(4, 10)
    systems = []
    for _ in range(count):
        n = rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20])
        systems.append(make_random_system(rng, n, 99))
    return make_case_text(systems)


def build_suite():
    suite = Suite(
        "LINQSOLV",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUTPUT)

    suite.add("02_tiny", "zero_sol", make_case_text([["x=0"]]))
    suite.add("02_tiny", "unit_pos", make_case_text([["x=1"]]))
    suite.add("02_tiny", "unit_neg", make_case_text([["-x=1"]]))
    suite.add("02_tiny", "cancel_var", make_case_text([["c-c+t+1=0"]]))
    suite.add("02_tiny", "frac_neg", make_case_text([["3x=-2"], ["2y=1"], ["y=z", "z=1"]]))

    b_eqs = []
    letters20 = list(string.ascii_lowercase[:20])
    for i in range(20):
        b_eqs.append(f"99{letters20[i]}={99 - i}")
    suite.add("03_boundary", "n20_max_coeff", make_case_text([b_eqs]))
    letters_tail = list(string.ascii_lowercase[6:])
    suite.add(
        "03_boundary",
        "n20_tail_alpha",
        make_case_text([[f"-99{letters_tail[i]}=-99" for i in range(20)]]),
    )
    suite.add(
        "03_boundary",
        "t99_n1",
        make_case_text([[f"{chr(97 + (i % 26))}={i - 50}"] for i in range(99)]),
    )
    suite.add(
        "03_boundary",
        "zero_rhs_eq",
        make_case_text([["y=z", "y+z=99"], ["a=b", "b=c", "c=1"]]),
    )

    anti20 = [f"{i + 1}{letters20[19 - i]}={i - 10}" for i in range(20)]
    suite.add("04_structured", "antidiag20", make_case_text([anti20]))
    upper20 = []
    for i in range(20):
        terms = [fmt_term(1 if j == i else (1 if j > i else 0), letters20[j], j == i) for j in range(i, 20)]
        upper20.append("".join(terms) + f"={20 - i}")
    suite.add("04_structured", "upper20", make_case_text([upper20]))
    lower20 = []
    for i in range(20):
        terms = [fmt_term(2 if j == i else -1, letters20[j], j == 0) for j in range(i + 1)]
        lower20.append("".join(terms) + f"={i}")
    suite.add("04_structured", "lower20", make_case_text([lower20]))
    suite.add(
        "04_structured",
        "statement_examples",
        make_case_text([
            ["a+b-c+b-2c-a=1", "-b+5-9=-4b+c-8", "a+c=0"],
            ["-x+5-9=-4x+y-8", "y=x+1"],
        ]),
    )

    tridiag = []
    for i in range(20):
        parts = []
        if i > 0:
            parts.append((-1, letters20[i - 1]))
        parts.append((3, letters20[i]))
        if i < 19:
            parts.append((-1, letters20[i + 1]))
        lhs = "".join(fmt_term(c, ch, k == 0) for k, (c, ch) in enumerate(parts))
        tridiag.append(f"{lhs}={i - 9}")
    suite.add("05_adversarial", "tridiag20", make_case_text([tridiag]))

    shifted = []
    for i in range(20):
        j = (i + 1) % 20
        shifted.append(f"{i + 1}{letters20[j]}-{letters20[(i + 2) % 20]}={i + 1}")
    suite.add("05_adversarial", "forced_swaps20", make_case_text([shifted]))

    repeat_line = "99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a+99a=99"
    suite.add("05_adversarial", "repeated_coeff_gt99", make_case_text([[repeat_line]]))

    suite.add(
        "05_adversarial",
        "cancel_heavy",
        make_case_text([[
            "a-a+b-b+c-c+d-d+e-e+f-f+g-g+h-h+i-i+j-j+k-k+l-l+m-m+n-n+o-o+p-p+q-q+r-r+s-s+t=1",
            "t-t+a=2",
        ]]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    ex_items = [
        ("ex_p1_p1", [["a=1"]]),
        ("ex_p1_n1", [["a=-1"]]),
        ("ex_n1_p1", [["-a=1"]]),
        ("ex_n1_n1", [["-a=-1"]]),
        ("ex_2x2_a", [["a+b=0", "a-b=1"]]),
        ("ex_2x2_b", [["a+b=1", "a-b=0"]]),
        ("ex_2x2_c", [["a=1", "b=0"]]),
        ("ex_2x2_d", [["b=1", "a=0"]]),
        ("ex_2x2_e", [["a=1", "a+b=1"]]),
        ("ex_2x2_f", [["a-b=1", "b=-1"]]),
    ]
    for label, sys_list in ex_items:
        suite.add("07_exhaustive", label, make_case_text(sys_list))

    max_in_text = make_max_output_case(pad_100=True, seed=1)
    suite.add("08_max_input", "t99_n20_len100", max_in_text)

    max_out_text = make_max_output_case(pad_100=False, seed=2)
    suite.add("09_max_output", "t99_n20_frac19", max_out_text)

    fmt_text = "\n\n  2 \t\n\n  2  \n  a+b=5 \t\n b-a=1\n\n   3\n\n+5u-5z+4=+0\n8k-3z=-2\n9k-u=+u\n\n"
    suite.add("10_format", "blanks_spaces_tabs", fmt_text, raw=True, expected=SAMPLE_OUTPUT)

    state_systems = []
    for tc in range(99):
        if tc % 3 == 0:
            state_systems.append([f"{i + 1}{letters20[i]}={-i}" for i in range(20)])
        elif tc % 3 == 1:
            state_systems.append([f"{chr(97 + (tc % 26))}={tc}"])
        else:
            let = sorted(string.ascii_lowercase[6:21])
            state_systems.append([f"{let[i]}+{let[(i + 1) % 15]}={i - 7}" for i in range(15)])
    suite.add("11_state", "mixed_sizes_letters", make_case_text(state_systems))

    rng12 = random.Random(121212)
    dense_big_a = [[rng12.randint(-99, 99) for _ in range(20)] for _ in range(20)]
    while not is_invertible(dense_big_a):
        dense_big_a = [[rng12.randint(-99, 99) for _ in range(20)] for _ in range(20)]
    eqs_dense_big = [
        encode_linear_equation(dense_big_a[r], rng12.randint(-99, 99), letters20, rng12)
        for r in range(20)
    ]
    suite.add("12_numeric", "dense20_beyond_i64", make_case_text([eqs_dense_big]))
    a_edge = [9] * 19 + [6]
    b_edge = [8] * 20
    suite.add(
        "12_numeric",
        "cyclic20_near_i64_max",
        make_case_text([make_cyclic_19digit_system(letters20, a_edge, b_edge, [-1 if i % 2 == 0 else 0 for i in range(20)])]),
    )
    suite.add(
        "12_numeric",
        "gcd_cancel_max",
        make_case_text([make_cyclic_19digit_system(letters20, [9] * 19 + [6], [9] * 19 + [3], [3] * 20)]),
    )

    rng13 = random.Random(131313)
    long_systems = [make_dense_bounded_system(rng13, 20, 9, letters20) for _ in range(99)]
    suite.add("13_long_run", "t99_n20_dense", make_case_text(long_systems))

    extreme_text = make_max_output_case(pad_100=True, seed=3)
    suite.add("14_extreme", "t99_n20_in_and_out", extreme_text)

    env_text = "2\r\n2\r\n+01a+01b=005 \t\r\n01b-a=001\r\n3\r\n05u-05z+04=00\r\n08k-03z=-02\r\n09k-u=u"
    suite.add("15_envelope", "crlf_leading_zeros_eof", env_text, raw=True, expected=SAMPLE_OUTPUT)

    suite.skip(
        "16_recursion",
        "Iterative Gauss-Jordan Bareiss elimination with n <= 20 uses no recursion or graph depth.",
    )

    rng17 = random.Random(171717)
    mem_systems = []
    for _ in range(99):
        mat = [[rng17.randint(-99, 99) for _ in range(20)] for _ in range(20)]
        while not is_invertible(mat):
            mat = [[rng17.randint(-99, 99) for _ in range(20)] for _ in range(20)]
        mem_systems.append([
            encode_linear_equation(mat[r], rng17.randint(-99, 99), letters20, rng17)
            for r in range(20)
        ])
    suite.add("17_memory", "t99_n20_bigint_full", make_case_text(mem_systems))

    prec_systems = []
    rng18 = random.Random(181818)
    for _ in range(20):
        nz = set(rng18.sample(range(20), 4))
        sol = [rng18.choice([-1, 1]) if c in nz else 0 for c in range(20)]
        while True:
            mat = [
                [rng18.randint(-20, 20) if c in nz else rng18.randint(-99, 99) for c in range(20)]
                for _ in range(20)
            ]
            if all(abs(sum(mat[r][c] * sol[c] for c in range(20))) <= 99 for r in range(20)):
                if is_invertible(mat):
                    break
        eqs = []
        for r in range(20):
            rhs = sum(mat[r][c] * sol[c] for c in range(20))
            eqs.append(encode_linear_equation(mat[r], rhs, letters20, rng18))
        prec_systems.append(eqs)
    suite.add("18_precision", "exact_int_from_huge_det", make_case_text(prec_systems))

    suite.skip(
        "19_collision",
        "Variables are single lowercase ASCII letters mapped directly to indices 0..25 with no hashing.",
    )

    zero_diag = []
    for i in range(20):
        terms = []
        for j in range(20):
            if j == i:
                continue
            terms.append(fmt_term(1 if (i + j) % 2 == 0 else -1, letters20[j], len(terms) == 0))
        zero_diag.append("".join(terms) + f"={i}")
    suite.add("20_heuristic_trap", "all_zero_diagonal20", make_case_text([zero_diag]))
    suite.add(
        "20_heuristic_trap",
        "ghost_var_cancel",
        make_case_text([["z-z+a+b=3", "b-b+a-c=1", "c-b=4"]]),
    )

    report = suite.write()
    print(
        f"generated LINQSOLV level={report['suite_level']} cases={report['case_count']} "
        f"unique={report['unique_inputs']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}/{MAX_INPUT_TARGET} "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_TARGET}"
    )


if __name__ == "__main__":
    build_suite()
