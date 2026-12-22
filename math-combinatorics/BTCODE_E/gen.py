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

MOD = 1000000007
MAX_DEG = 1000
MAX_T = 25
MAX_X0 = 100000
MAX_D = 10000
MAX_G = 1000000000

FACT = [1] * (MAX_DEG + 1)
for idx in range(1, MAX_DEG + 1):
    FACT[idx] = (FACT[idx - 1] * idx) % MOD
INV_FACT = [1] * (MAX_DEG + 1)
INV_FACT[MAX_DEG] = pow(FACT[MAX_DEG], MOD - 2, MOD)
for idx in range(MAX_DEG - 1, -1, -1):
    INV_FACT[idx] = (INV_FACT[idx + 1] * (idx + 1)) % MOD


def lagrange_solve(degree, start_point, step_size, values):
    mod = MOD
    points = [(start_point + idx * step_size) % mod for idx in range(degree + 1)]
    master = [1]
    for point in points:
        neg_point = (mod - point) % mod
        next_master = [0] * (len(master) + 1)
        for pos, coeff in enumerate(master):
            next_master[pos + 1] = (next_master[pos + 1] + coeff) % mod
            next_master[pos] = (next_master[pos] + coeff * neg_point) % mod
        master = next_master

    inv_step_pow = pow(pow(step_size % mod, mod - 2, mod), degree, mod)
    answer = [0] * (degree + 1)
    for idx in range(degree + 1):
        sample_val = values[idx] % mod
        if sample_val == 0:
            continue
        weight = (INV_FACT[idx] * INV_FACT[degree - idx]) % mod
        if (degree - idx) % 2 == 1:
            weight = mod - weight
        factor = (sample_val * weight) % mod
        factor = (factor * inv_step_pow) % mod
        point = points[idx]
        quotient = 0
        for pos in range(degree, -1, -1):
            quotient = (master[pos + 1] + point * quotient) % mod
            answer[pos] = (answer[pos] + factor * quotient) % mod
    return answer


def vandermonde_solve(degree, start_point, step_size, values):
    size = degree + 1
    matrix = []
    for row_idx in range(size):
        point = (start_point + row_idx * step_size) % MOD
        power = 1
        row = []
        for _ in range(size):
            row.append(power)
            power = (power * point) % MOD
        row.append(values[row_idx] % MOD)
        matrix.append(row)
    for col_idx in range(size):
        pivot = col_idx
        while matrix[pivot][col_idx] == 0:
            pivot += 1
        if pivot != col_idx:
            matrix[col_idx], matrix[pivot] = matrix[pivot], matrix[col_idx]
        inv_pivot = pow(matrix[col_idx][col_idx], MOD - 2, MOD)
        for pos in range(col_idx, size + 1):
            matrix[col_idx][pos] = (matrix[col_idx][pos] * inv_pivot) % MOD
        for row_idx in range(size):
            if row_idx == col_idx or matrix[row_idx][col_idx] == 0:
                continue
            factor = matrix[row_idx][col_idx]
            for pos in range(col_idx, size + 1):
                matrix[row_idx][pos] = (matrix[row_idx][pos] - factor * matrix[col_idx][pos]) % MOD
    return [matrix[idx][size] for idx in range(size)]


def eval_poly(coeffs, point):
    value = 0
    for coeff in reversed(coeffs):
        value = (value * point + coeff) % MOD
    return value


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    lines = []
    for _ in range(case_count):
        degree = int(tokens[cursor])
        start_point = int(tokens[cursor + 1])
        step_size = int(tokens[cursor + 2])
        cursor += 3
        values = [int(tok) for tok in tokens[cursor:cursor + degree + 1]]
        cursor += degree + 1
        coeffs = lagrange_solve(degree, start_point, step_size, values)
        lines.append(" ".join(str(val) for val in coeffs))
    return "\n".join(lines) + ("\n" if lines else "")


def fmt_case(degree, start_point, step_size, values):
    return f"{degree} {start_point} {step_size}\n" + " ".join(str(val) for val in values)


def fmt_input(cases):
    return f"{len(cases)}\n" + "\n".join(fmt_case(*case) for case in cases) + "\n"


def sample_from_poly(coeffs, start_point, step_size):
    degree = len(coeffs) - 1
    return [eval_poly(coeffs, (start_point + idx * step_size) % MOD) for idx in range(degree + 1)]


def build_max_output_case(rng, degree, start_point, step_size, low_coeff=1000000000, high_coeff=1000000006):
    for _ in range(10000):
        coeffs = [rng.randint(low_coeff, high_coeff) for _ in range(degree + 1)]
        values = sample_from_poly(coeffs, start_point, step_size)
        if all(0 <= val <= MAX_G for val in values):
            return (degree, start_point, step_size, values)
    raise RuntimeError("failed to find legal polynomial")


def build_near_mod_case(degree, start_point, step_size, coeff_value=MOD - 1):
    coeffs = [coeff_value] * (degree + 1)
    for shift in range(1000):
        coeffs[0] = (coeff_value - shift) % MOD
        values = sample_from_poly(coeffs, start_point, step_size)
        if all(0 <= val <= MAX_G for val in values):
            return (degree, start_point, step_size, values)
    raise RuntimeError("failed to find legal near-mod polynomial")


def verify_oracle():
    assert lagrange_solve(3, 1, 1, [10, 26, 58, 112]) == [4, 3, 2, 1]
    assert vandermonde_solve(3, 1, 1, [10, 26, 58, 112]) == [4, 3, 2, 1]
    assert lagrange_solve(1, 0, 1, [5, 5]) == [5, 0]
    check_rng = random.Random(12345)
    for degree in (1, 2, 5, 12):
        start_point = check_rng.randint(0, MAX_X0)
        step_size = check_rng.randint(1, MAX_D)
        values = [check_rng.randint(0, MAX_G) for _ in range(degree + 1)]
        left = lagrange_solve(degree, start_point, step_size, values)
        right = vandermonde_solve(degree, start_point, step_size, values)
        assert left == right
        for idx in range(degree + 1):
            assert eval_poly(left, start_point + idx * step_size) == values[idx]


def make_random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        bucket = rng.randrange(4)
        if bucket == 0:
            degree = rng.randint(1, 10)
            values = [rng.randint(0, 20) for _ in range(degree + 1)]
        elif bucket == 1:
            degree = rng.randint(11, 40)
            values = [rng.randint(0, 1000) for _ in range(degree + 1)]
        elif bucket == 2:
            degree = rng.randint(1, 80)
            values = [rng.randint(0, MAX_G) for _ in range(degree + 1)]
        else:
            degree = rng.randint(40, 120)
            values = [rng.randint(0, MAX_G) for _ in range(degree + 1)]
        start_point = rng.randint(0, MAX_X0)
        step_size = rng.randint(1, MAX_D)
        cases.append((degree, start_point, step_size, values))
    return fmt_input(cases)


def main():
    verify_oracle()
    max_input_target = 3 + MAX_T * (len(f"{MAX_DEG} {MAX_X0} {MAX_D}\n") + (MAX_DEG + 1) * 11)
    max_output_target = MAX_T * (MAX_DEG + 1) * 11
    suite = Suite(
        "BTCODE_E",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.sample("1\n3 1 1\n10 26 58 112\n")

    suite.add("02_tiny", "deg1_zero", fmt_input([(1, 0, 1, [0, 0])]))
    suite.add("02_tiny", "deg1_const", fmt_input([(1, 0, 1, [5, 5])]))
    suite.add("02_tiny", "deg1_linear", fmt_input([(1, 0, 1, [3, 10])]))
    suite.add("02_tiny", "deg1_max_params", fmt_input([(1, MAX_X0, MAX_D, [MAX_G, 0])]))

    suite.add("03_boundary", "x0_zero_d_one", fmt_input([
        (1, 0, 1, [0, MAX_G]),
        (2, 0, 1, [MAX_G, 0, MAX_G]),
        (10, 0, 1, [0 if idx % 2 == 0 else MAX_G for idx in range(11)]),
    ]))
    suite.add("03_boundary", "x0_max_d_one", fmt_input([
        (50, MAX_X0, 1, [idx % 2 for idx in range(51)]),
        (100, MAX_X0, 1, [MAX_G if idx % 3 == 0 else 0 for idx in range(101)]),
    ]))
    suite.add("03_boundary", "x0_zero_d_max", fmt_input([
        (50, 0, MAX_D, [idx for idx in range(51)]),
        (100, 0, MAX_D, [MAX_G - idx for idx in range(101)]),
    ]))
    suite.add("03_boundary", "x0_max_d_max", fmt_input([
        (100, MAX_X0, MAX_D, [(idx * 1234567) % (MAX_G + 1) for idx in range(101)]),
        (200, MAX_X0, MAX_D, [(idx * 9999991) % (MAX_G + 1) for idx in range(201)]),
    ]))
    suite.add("03_boundary", "g_all_zero", fmt_input([
        (150, MAX_X0, MAX_D, [0] * 151),
        (200, 0, 1, [0] * 201),
    ]))
    suite.add("03_boundary", "g_all_max", fmt_input([
        (150, MAX_X0, MAX_D, [MAX_G] * 151),
        (200, 0, 1, [MAX_G] * 201),
    ]))

    suite.add("04_structured", "alternating", fmt_input([
        (150, 13, 7, [0 if idx % 2 == 0 else MAX_G for idx in range(151)]),
    ]))
    suite.add("04_structured", "increasing", fmt_input([
        (150, 7, 3, [idx for idx in range(151)]),
    ]))
    suite.add("04_structured", "decreasing", fmt_input([
        (150, 500, 17, [MAX_G - idx for idx in range(151)]),
    ]))
    suite.add("04_structured", "impulse_last", fmt_input([
        (120, 42, 19, [0] * 120 + [1]),
    ]))
    suite.add("04_structured", "impulse_first", fmt_input([
        (120, 99, 11, [MAX_G] + [0] * 120),
    ]))

    adv_rng = random.Random(20260505)
    suite.add("05_adversarial", "max_deg_alternating", fmt_input([
        (MAX_DEG, MAX_X0, MAX_D, [0 if idx % 2 == 0 else MAX_G for idx in range(MAX_DEG + 1)]),
        (MAX_DEG, 1, MAX_D, [MAX_G if idx % 2 == 0 else 0 for idx in range(MAX_DEG + 1)]),
        (MAX_DEG, MAX_X0, 1, [adv_rng.randint(0, MAX_G) for _ in range(MAX_DEG + 1)]),
        (MAX_DEG, 0, MAX_D, [adv_rng.randint(0, MAX_G) for _ in range(MAX_DEG + 1)]),
        (MAX_DEG, MAX_X0 - 1, MAX_D - 1, [adv_rng.randint(0, MAX_G) for _ in range(MAX_DEG + 1)]),
    ]))
    suite.add("05_adversarial", "root_zero_hits", fmt_input([
        (500, 0, MAX_D, [idx * 1999993 % (MAX_G + 1) for idx in range(501)]),
        (500, 0, 1, [MAX_G if idx % 5 == 0 else idx for idx in range(501)]),
        (500, 0, 7777, [MAX_G - (idx * 31337) % (MAX_G + 1) for idx in range(501)]),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_T)

    ex_deg1 = []
    for start_point in (0, 1):
        for step_size in (1, 2):
            for g0 in (0, 1):
                for g1 in (0, 1):
                    ex_deg1.append((1, start_point, step_size, [g0, g1]))
    suite.add("07_exhaustive", "deg1_binary_all", fmt_input(ex_deg1))

    ex_deg2 = []
    for g0 in (0, 1):
        for g1 in (0, 1):
            for g2 in (0, 1):
                ex_deg2.append((2, 0, 1, [g0, g1, g2]))
    for g0 in (0, 1):
        for g1 in (0, 1):
            for g2 in (0, 1):
                ex_deg2.append((2, 1, 2, [g0, g1, g2]))
    suite.add("07_exhaustive", "deg2_binary_all", fmt_input(ex_deg2))

    suite.add("08_max_input", "all_max_g", fmt_input([
        (MAX_DEG, MAX_X0, MAX_D, [MAX_G] * (MAX_DEG + 1)) for _ in range(MAX_T)
    ]))

    out_rng = random.Random(20260909)
    max_out_cases = [
        build_max_output_case(out_rng, MAX_DEG, MAX_X0, MAX_D)
        for _ in range(MAX_T)
    ]
    suite.add("09_max_output", "all_10digit_coeffs", fmt_input(max_out_cases))

    suite.add(
        "10_format",
        "blank_lines",
        "\n2\n\n3 1 1\n\n10 26 58 112\n\n\n1 0 1\n3 10\n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "extra_spaces",
        "   2   \n  3   1    1  \n  10   26   58   112  \n  1    5    2\n  7    13  \n",
        raw=True,
    )

    state_rng = random.Random(20261111)
    block_a = (100, 1000, 100, [state_rng.randint(0, MAX_G) for _ in range(101)])
    block_b = (1, 0, 1, [3, 10])
    block_c = (50, 99999, 9999, [state_rng.randint(0, MAX_G) for _ in range(51)])
    suite.add("11_state", "repeat_mixed", fmt_input([
        block_a if idx % 3 == 0 else (block_b if idx % 3 == 1 else block_c)
        for idx in range(MAX_T)
    ]))
    suite.add("11_state", "shrink_after_max", fmt_input([
        (MAX_DEG, MAX_X0, MAX_D, [state_rng.randint(0, MAX_G) for _ in range(MAX_DEG + 1)]),
        (1, 0, 1, [42, 43]),
        (MAX_DEG, 0, 1, [state_rng.randint(0, MAX_G) for _ in range(MAX_DEG + 1)]),
        (2, 10, 5, [1, 2, 3]),
    ]))

    suite.add("12_numeric", "mod_minus_one_coeffs", fmt_input([
        build_near_mod_case(200, MAX_X0, MAX_D, MOD - 1),
        build_near_mod_case(200, 0, MAX_D, MOD - 1),
        build_near_mod_case(200, MAX_X0, 1, MOD - 1),
    ]))
    suite.add("12_numeric", "neg_diff_wraps", fmt_input([
        (MAX_DEG, MAX_X0, MAX_D, [MAX_G if idx % 2 == 0 else 0 for idx in range(MAX_DEG + 1)]),
    ]))
    suite.add("12_numeric", "high_mod_edges", fmt_input([
        (200, MAX_X0, MAX_D, [MAX_G - (idx % 7) for idx in range(201)]),
        (200, MAX_X0, MAX_D, [idx % 7 for idx in range(201)]),
        (200, 1, MAX_D, [MAX_G if idx % 2 == 0 else 1 for idx in range(201)]),
        (200, MAX_X0, 1, [0 if idx % 2 == 0 else MAX_G - 1 for idx in range(201)]),
        (200, 0, 1, [MAX_G - idx * 5000000 for idx in range(201)]),
    ]))

    long_rng = random.Random(20261313)
    suite.add("13_long_run", "full_dense", fmt_input([
        (MAX_DEG, 99999, 9997, [long_rng.randint(1, MAX_G) for _ in range(MAX_DEG + 1)])
        for _ in range(MAX_T)
    ]))

    ext_rng = random.Random(20261414)
    suite.add("14_extreme", "combined_max", fmt_input([
        (MAX_DEG, MAX_X0, MAX_D, [ext_rng.randint(100000000, MAX_G) for _ in range(MAX_DEG + 1)])
        for _ in range(MAX_T)
    ]))

    suite.add("15_envelope", "no_trailing_newline", "1\n3 1 1\n10 26 58 112", raw=True)
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros",
        "002\r\n0003\t00001\t00001\r\n00010\t00026\t00058\t00112\r\n0001\t00000\t00001\r\n00000\t00007\r\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "trailing_spaces_eof",
        "1   \n3 1 1   \n10 26 58 112   \n   \n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The statement specifies an independent polynomial of degree at most 1000 with no graph, tree, or nested structure that induces recursion.",
    )
    suite.skip(
        "17_memory",
        "The statement caps t at 25 and n at 1000, so the largest legal input is 275728 bytes and working state is under 32 KB against a 1536 MB limit.",
    )
    suite.skip(
        "18_precision",
        "The statement requires exact integer arithmetic modulo the prime 1000000007 with no floating-point values or rounding tolerances.",
    )
    suite.skip(
        "19_collision",
        "The statement evaluates at arithmetic progression points x0 + i*d with unique solution guaranteed and requires no hashing or duplicate-key container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The statement defines a unique polynomial modulo 1000000007 determined exactly by n+1 values, leaving no greedy or heuristic choice.",
    )

    suite.write()


if __name__ == "__main__":
    main()
