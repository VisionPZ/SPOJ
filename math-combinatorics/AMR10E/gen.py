#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 1000000007
MAX_INPUT_BYTES = 7643
MAX_OUTPUT_BYTES = 440


def simulate_direct(term_count, order, step, seeds, coeffs):
    seq = [val % MOD for val in seeds]
    limit = term_count * step
    for pos in range(order, limit):
        total = 0
        for offset in range(order):
            total += coeffs[offset] * seq[pos - 1 - offset]
        seq.append(total % MOD)
    ans = 0
    for idx in range(step - 1, limit, step):
        ans = (ans + seq[idx]) % MOD
    return ans


def berlekamp_massey(values):
    cur = [1]
    prev = [1]
    shift = 1
    prev_delta = 1
    for pos in range(len(values)):
        delta = 0
        for idx, coef in enumerate(cur):
            delta += coef * values[pos - idx]
        delta %= MOD
        if delta == 0:
            shift += 1
        else:
            factor = delta * pow(prev_delta, MOD - 2, MOD) % MOD
            saved = cur[:]
            need = len(prev) + shift
            if len(cur) < need:
                cur.extend([0] * (need - len(cur)))
            for idx, coef in enumerate(prev):
                cur[idx + shift] = (cur[idx + shift] - factor * coef) % MOD
            if 2 * (len(saved) - 1) <= pos:
                prev = saved
                prev_delta = delta
                shift = 1
            else:
                shift += 1
    return [(-val) % MOD for val in cur[1:]]


def poly_mul_mod(left, right, rec):
    degree = len(rec)
    prod = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        if a == 0:
            continue
        for j, b in enumerate(right):
            prod[i + j] = (prod[i + j] + a * b) % MOD
    for pos in range(len(prod) - 1, degree - 1, -1):
        lead = prod[pos]
        if lead == 0:
            continue
        for offset in range(degree):
            prod[pos - 1 - offset] = (prod[pos - 1 - offset] + lead * rec[offset]) % MOD
    return prod[:degree]


def kitamasa_term(values, rec, index):
    if index < len(values):
        return values[index] % MOD
    degree = len(rec)
    if degree == 0:
        return 0
    if degree == 1:
        return values[0] * pow(rec[0], index, MOD) % MOD
    res = [0] * degree
    res[0] = 1
    base = [0] * degree
    base[1] = 1
    exp = index
    while exp > 0:
        if exp & 1:
            res = poly_mul_mod(res, base, rec)
        exp >>= 1
        if exp > 0:
            base = poly_mul_mod(base, base, rec)
    total = 0
    for idx in range(degree):
        total += res[idx] * values[idx]
    return total % MOD


def solve_oracle_case(term_count, order, step, seeds, coeffs):
    seeds = [val % MOD for val in seeds]
    coeffs = [val % MOD for val in coeffs]
    first_beyond = (order + step - 1) // step
    sample_count = 2 * order + 4
    if term_count <= first_beyond + sample_count:
        return simulate_direct(term_count, order, step, seeds, coeffs)
    prefix = 0
    for pos in range(step - 1, order - 1, step):
        prefix = (prefix + seeds[pos]) % MOD
    max_seq_index = (first_beyond + sample_count) * step
    seq = seeds[:]
    for pos in range(order, max_seq_index):
        acc = 0
        for offset in range(order):
            acc += coeffs[offset] * seq[pos - 1 - offset]
        seq.append(acc % MOD)
    partials = []
    running = 0
    for extra in range(sample_count):
        term_index = (first_beyond + extra) * step - 1
        running = (running + seq[term_index]) % MOD
        partials.append(running)
    rec = berlekamp_massey(partials)
    target_offset = term_count - first_beyond
    tail_sum = kitamasa_term(partials, rec, target_offset)
    return (prefix + tail_sum) % MOD


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    cursor = 1
    lines = []
    for _ in range(case_count):
        term_count = int(tokens[cursor])
        order = int(tokens[cursor + 1])
        step = int(tokens[cursor + 2])
        cursor += 3
        seeds = [int(tokens[cursor + i]) for i in range(order)]
        cursor += order
        coeffs = [int(tokens[cursor + i]) for i in range(order)]
        cursor += order
        lines.append(str(solve_oracle_case(term_count, order, step, seeds, coeffs)))
    return "\n".join(lines) + ("\n" if lines else "")


def format_cases(cases, sep="\n", line_end="\n"):
    lines = [str(len(cases))]
    for term_count, order, step, seeds, coeffs in cases:
        lines.append(f"{term_count} {order} {step}")
        lines.append(" ".join(str(val) for val in seeds))
        lines.append(" ".join(str(val) for val in coeffs))
    return sep.join([lines[0]] + [
        line_end.join(lines[idx:idx + 3]) for idx in range(1, len(lines), 3)
    ]) + line_end


def make_case(term_count, order, step, seeds, coeffs):
    assert 1 <= term_count <= 1000000000
    assert 1 <= order <= 8
    assert 1 <= step <= 8
    assert len(seeds) == order and len(coeffs) == order
    for val in seeds:
        assert 0 <= val < MOD
    for val in coeffs:
        assert 0 <= val < MOD
    return (term_count, order, step, list(seeds), list(coeffs))


def run_oracle_checks():
    assert solve_oracle_case(4, 1, 1, [1], [2]) == 15
    assert solve_oracle_case(3, 2, 3, [1, 1], [1, 1]) == 44
    rng = random.Random(20261222)
    for _ in range(40):
        order = rng.randint(1, 8)
        step = rng.randint(1, 8)
        term_count = rng.randint(1, 120)
        seeds = [rng.randint(0, MOD - 1) for _ in range(order)]
        coeffs = [rng.randint(0, MOD - 1) for _ in range(order)]
        assert solve_oracle_case(term_count, order, step, seeds, coeffs) == simulate_direct(
            term_count, order, step, seeds, coeffs
        )
    assert solve_oracle_case(50, 8, 1, [0] * 8, [1] * 8) == 0


def build_random_block(rng, per_seed):
    count = rng.randint(8, 40)
    cases = []
    for _ in range(count):
        order = rng.randint(1, 8)
        step = rng.randint(1, 8)
        mode = rng.randint(0, 4)
        if mode == 0:
            term_count = rng.randint(1, 25)
        elif mode == 1:
            term_count = rng.randint(26, 5000)
        else:
            term_count = rng.randint(5001, 1000000000)
        val_mode = rng.randint(0, 3)
        if val_mode == 0:
            seeds = [rng.randint(0, 10) for _ in range(order)]
            coeffs = [rng.randint(0, 10) for _ in range(order)]
        elif val_mode == 1:
            seeds = [rng.randint(0, MOD - 1) for _ in range(order)]
            coeffs = [0 if rng.random() < 0.5 else rng.randint(0, MOD - 1) for _ in range(order)]
        else:
            seeds = [rng.randint(0, MOD - 1) for _ in range(order)]
            coeffs = [rng.randint(0, MOD - 1) for _ in range(order)]
        cases.append(make_case(term_count, order, step, seeds, coeffs))
    return format_cases(cases)


def main():
    run_oracle_checks()
    suite = Suite(
        "AMR10E",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(
        "2\n"
        "4 1 1\n"
        "1\n"
        "2\n"
        "3 2 3\n"
        "1 1\n"
        "1 1\n"
    )

    suite.add("02_tiny", "single_one", format_cases([make_case(1, 1, 1, [1], [0])]))
    suite.add("02_tiny", "single_zero", format_cases([make_case(1, 1, 1, [0], [0])]))
    suite.add("02_tiny", "zero_seeds_big_n", format_cases([make_case(1000000000, 8, 8, [0] * 8, [MOD - 1] * 8)]))
    suite.add("02_tiny", "zero_coeffs_big_n", format_cases([make_case(1000000000, 8, 1, [1, 2, 3, 4, 5, 6, 7, 8], [0] * 8)]))
    suite.add("02_tiny", "r1_k8_n1", format_cases([make_case(1, 1, 8, [7], [3])]))
    suite.add("02_tiny", "r8_k1_n1", format_cases([make_case(1, 8, 1, [5, 0, 0, 0, 0, 0, 0, 0], [1] * 8)]))

    suite.add("03_boundary", "seed_prefix_cutoffs", format_cases([
        make_case(1, 8, 1, [1, 2, 4, 8, 16, 32, 64, 128], [1] * 8),
        make_case(7, 8, 1, [1, 2, 4, 8, 16, 32, 64, 128], [1] * 8),
        make_case(8, 8, 1, [1, 2, 4, 8, 16, 32, 64, 128], [1] * 8),
        make_case(9, 8, 1, [1, 2, 4, 8, 16, 32, 64, 128], [1] * 8),
        make_case(1, 8, 3, [1, 2, 3, 4, 5, 6, 7, 8], [1, 0, 1, 0, 1, 0, 1, 0]),
        make_case(2, 8, 3, [1, 2, 3, 4, 5, 6, 7, 8], [1, 0, 1, 0, 1, 0, 1, 0]),
        make_case(3, 8, 3, [1, 2, 3, 4, 5, 6, 7, 8], [1, 0, 1, 0, 1, 0, 1, 0]),
        make_case(4, 8, 3, [1, 2, 3, 4, 5, 6, 7, 8], [1, 0, 1, 0, 1, 0, 1, 0]),
    ]))
    suite.add("03_boundary", "r_div_k_exact", format_cases([
        make_case(term_count, order, step, [i + 1 for i in range(order)], [1] * order)
        for order, step in [(2, 1), (4, 2), (6, 3), (8, 4), (8, 2), (8, 8)]
        for term_count in (1, 2, 3)
    ]))
    suite.add("03_boundary", "n_one_all_rk_extremes", format_cases([
        make_case(1, 1, 1, [MOD - 1], [MOD - 1]),
        make_case(1, 1, 8, [MOD - 1], [MOD - 1]),
        make_case(1, 8, 1, [MOD - 1] * 8, [MOD - 1] * 8),
        make_case(1, 8, 8, [MOD - 1] * 8, [MOD - 1] * 8),
        make_case(2, 8, 7, [MOD - 1] * 8, [MOD - 1] * 8),
        make_case(2, 7, 8, [MOD - 1] * 7, [MOD - 1] * 7),
    ]))
    suite.add("03_boundary", "n_max_single_dim", format_cases([
        make_case(1000000000, 1, 1, [1], [1]),
        make_case(1000000000, 1, 1, [1], [0]),
        make_case(1000000000, 1, 1, [MOD - 1], [1]),
        make_case(1000000000, 1, 1, [1], [MOD - 1]),
        make_case(1000000000, 1, 8, [1], [1]),
        make_case(1000000000, 1, 8, [1], [2]),
        make_case(999999999, 1, 7, [MOD - 1], [MOD - 1]),
    ]))
    suite.add("03_boundary", "single_nonzero_coeff_positions", format_cases([
        make_case(1000000000, 8, step, [i + 1 for i in range(8)], [1 if j == pos else 0 for j in range(8)])
        for pos in range(8)
        for step in (1, 3, 8)
    ]))
    suite.add("03_boundary", "last_seed_only", format_cases([
        make_case(1000000000, order, step, [0] * (order - 1) + [1], [1] * order)
        for order in (2, 4, 6, 8)
        for step in (1, 5, 8)
    ]))
    suite.add("03_boundary", "powers_of_two_n", format_cases([
        make_case(term_count, 5, 3, [1, 3, 5, 7, 11], [2, 3, 5, 7, 11])
        for term_count in (1, 2, 4, 8, 16, 32, 64, 128, 256, 1024, 65536, 1 << 20, 1 << 29)
    ]))
    suite.add("03_boundary", "powers_of_two_minus_one", format_cases([
        make_case(term_count, 6, 5, [2, 4, 6, 8, 10, 12], [1, 2, 3, 4, 5, 6])
        for term_count in (1, 3, 7, 15, 31, 63, 127, 255, 1023, 65535, (1 << 20) - 1, (1 << 29) - 1)
    ]))

    suite.add("04_structured", "all_equal", format_cases([
        make_case(1000000000, order, step, [7] * order, [3] * order)
        for order in (1, 2, 4, 8)
        for step in (1, 4, 8)
    ]))
    suite.add("04_structured", "alternating_bits", format_cases([
        make_case(1000000000, 8, step, [i % 2 for i in range(8)], [(i + 1) % 2 for i in range(8)])
        for step in range(1, 9)
    ]))
    suite.add("04_structured", "sorted_and_reverse", format_cases([
        make_case(1000000000, 8, 3, list(range(1, 9)), list(range(8, 0, -1))),
        make_case(1000000000, 8, 5, list(range(8, 0, -1)), list(range(1, 9))),
        make_case(999999999, 8, 7, [i * 100000000 for i in range(8)], [MOD - 1 - i for i in range(8)]),
        make_case(999999998, 8, 8, [MOD - 1 - i * 1000000 for i in range(8)], [i * 1000000 for i in range(8)]),
    ]))
    suite.add("04_structured", "fibonacci_family", format_cases([
        make_case(1000000000, order, step, [1] * order, [1] * order)
        for order in (2, 3, 4, 8)
        for step in (1, 2, 3, 8)
    ]))
    suite.add("04_structured", "cyclic_shift_period", format_cases([
        make_case(1000000000, order, step, list(range(1, order + 1)), [0] * (order - 1) + [1])
        for order in (2, 3, 5, 8)
        for step in (1, order, 8)
    ]))
    suite.add("04_structured", "arithmetic_progression", format_cases([
        make_case(1000000000, 2, step, [1, 2], [2, MOD - 1])
        for step in range(1, 9)
    ]))
    suite.add("04_structured", "geometric_series", format_cases([
        make_case(1000000000, 1, step, [seed], [ratio])
        for seed, ratio in [(1, 1), (1, 2), (5, 3), (100, 10), (MOD - 1, 1), (MOD - 1, MOD - 1), (123456789, 987654321)]
        for step in (1, 5, 8)
    ]))
    suite.add("04_structured", "duplicate_terms", format_cases([
        make_case(1000000000, 8, 6, [42, 42, 0, 0, 42, 42, 0, 0], [0, 5, 0, 5, 0, 5, 0, 5]),
        make_case(1000000000, 8, 7, [999, 999, 999, 999, 1, 1, 1, 1], [1, 1, 1, 1, 999, 999, 999, 999]),
    ]))

    rng_adv = random.Random(20260505)
    suite.add("05_adversarial", "dense_max_bits_k7", format_cases([
        make_case(536870911, 8, 7, [rng_adv.randint(100000000, MOD - 1) for _ in range(8)],
                  [rng_adv.randint(100000000, MOD - 1) for _ in range(8)])
        for _ in range(40)
    ]))
    suite.add("05_adversarial", "dense_max_n_k8", format_cases([
        make_case(1000000000, 8, 8, [rng_adv.randint(900000000, MOD - 1) for _ in range(8)],
                  [rng_adv.randint(900000000, MOD - 1) for _ in range(8)])
        for _ in range(40)
    ]))
    suite.add("05_adversarial", "all_mod_minus_one_sweep", format_cases([
        make_case(1000000000 - idx, 8, (idx % 8) + 1, [MOD - 1] * 8, [MOD - 1] * 8)
        for idx in range(40)
    ]))
    suite.add("05_adversarial", "high_hamming_n_all_k", format_cases([
        make_case(n_val, 8, (idx % 8) + 1, [MOD - 1 - idx] * 8, [MOD - 1 - (idx * 3)] * 8)
        for idx, n_val in enumerate([999999999, 999999937, 536870911, 805306367, 1000000000] * 8)
    ]))

    suite.random_cases(build_random_block, seeds=32, per_seed=20)

    all_rk_a = [
        make_case(7, order, step, [(i + order) % 7 for i in range(order)], [(i + step) % 5 for i in range(order)])
        for order in range(1, 5)
        for step in range(1, 9)
    ]
    all_rk_b = [
        make_case(7, order, step, [(i + order) % 7 for i in range(order)], [(i + step) % 5 for i in range(order)])
        for order in range(5, 9)
        for step in range(1, 9)
    ]
    all_rk_c = [
        make_case(1, order, step, [(i + 1) * 3 for i in range(order)], [(i + 2) * 5 for i in range(order)])
        for order in range(1, 5)
        for step in range(1, 9)
    ]
    all_rk_d = [
        make_case(2, order, step, [(i + 1) * 3 for i in range(order)], [(i + 2) * 5 for i in range(order)])
        for order in range(5, 9)
        for step in range(1, 9)
    ]
    suite.add("07_exhaustive", "rk_1_4_n7", format_cases(all_rk_a))
    suite.add("07_exhaustive", "rk_5_8_n7", format_cases(all_rk_b))
    suite.add("07_exhaustive", "rk_1_4_n1", format_cases(all_rk_c))
    suite.add("07_exhaustive", "rk_5_8_n2", format_cases(all_rk_d))

    max_in_cases = [
        make_case(
            1000000000,
            8,
            8,
            [1000000000 + ((case_i + j) % 7) for j in range(8)],
            [1000000000 + ((case_i * 2 + j) % 7) for j in range(8)],
        )
        for case_i in range(40)
    ]
    max_in_text = format_cases(max_in_cases)
    assert len(max_in_text.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "full_40_10digit", max_in_text)

    max_out_cases = [
        make_case(1, 8, 1, [1000000000 + (case_i % 7)] + [0] * 7, [0] * 8)
        for case_i in range(40)
    ]
    max_out_text = format_cases(max_out_cases)
    assert len(oracle(max_out_text).encode("utf-8")) == MAX_OUTPUT_BYTES
    suite.add("09_max_output", "full_40_10digit_out", max_out_text)

    suite.add("10_format", "blank_lines_and_spaces",
              "\n\n  2  \n\n  4   1   1  \n   1  \n  2 \n\n\n  3   2   3 \n 1   1 \n   1   1  \n\n",
              raw=True,
              expected="15\n44\n")
    suite.add("10_format", "one_value_per_line",
              "2\n4\n1\n1\n1\n2\n3\n2\n3\n1\n1\n1\n1\n",
              raw=True,
              expected="15\n44\n")

    suite.add("11_state", "alternating_sizes_and_zeros", format_cases([
        make_case(1000000000, 8, 8, [MOD - 1] * 8, [MOD - 1] * 8) if i % 4 == 0 else
        make_case(1, 1, 1, [0], [0]) if i % 4 == 1 else
        make_case(3, 2, 3, [1, 1], [1, 1]) if i % 4 == 2 else
        make_case(1000000000, 7, 5, [0, 0, 0, 0, 0, 0, 1], [1, 2, 3, 4, 5, 6, 7])
        for i in range(40)
    ]))
    suite.add("11_state", "decreasing_then_increasing_order", format_cases([
        make_case(1000000000, 8 - (i % 8), (i % 8) + 1, [MOD - 1 - j for j in range(8 - (i % 8))],
                  [j + 1 for j in range(8 - (i % 8))])
        for i in range(40)
    ]))

    suite.add("12_numeric", "mod_wrap_exact_edges", format_cases([
        make_case(1000000000, 1, 1, [1], [1]),
        make_case(1000000000, 1, 1, [MOD - 1], [1]),
        make_case(2, 1, 1, [1], [MOD - 1]),
        make_case(3, 1, 1, [1], [MOD - 1]),
        make_case(1000000000, 1, 1, [MOD - 1], [MOD - 1]),
        make_case(999999999, 1, 1, [MOD - 1], [MOD - 1]),
        make_case(1000000000, 8, 8, [MOD - 1] * 8, [MOD - 1] * 8),
        make_case(1000000000, 8, 1, [MOD - 1] * 8, [MOD - 1] * 8),
        make_case(1, 8, 1, [MOD - 1] * 8, [0] * 8),
        make_case(8, 8, 1, [MOD - 1] * 8, [0] * 8),
        make_case(9, 8, 1, [MOD - 1] * 8, [MOD - 1] * 8),
    ]))
    suite.add("12_numeric", "uint64_row_sum_bound", format_cases([
        make_case(1000000000, 8, step, [MOD - 1] * 8, [MOD - 1] * 8)
        for step in range(1, 9)
    ]))
    suite.add("12_numeric", "near_mod_seeds_and_coeffs", format_cases([
        make_case(1000000000, 8, 7, [MOD - 1 - (i % 5) for i in range(8)], [MOD - 1 - (i % 3) for i in range(8)])
        for _ in range(10)
    ]))

    rng_long = random.Random(20261313)
    suite.add("13_long_run", "forty_max_dense_a", format_cases([
        make_case(1000000000, 8, 7, [rng_long.randint(1, MOD - 1) for _ in range(8)],
                  [rng_long.randint(1, MOD - 1) for _ in range(8)])
        for _ in range(40)
    ]))
    suite.add("13_long_run", "forty_max_dense_b", format_cases([
        make_case(999999999, 8, 8, [rng_long.randint(1, MOD - 1) for _ in range(8)],
                  [rng_long.randint(1, MOD - 1) for _ in range(8)])
        for _ in range(40)
    ]))

    suite.add("14_extreme", "all_max_n_r_k_val", format_cases([
        make_case(1000000000, 8, 8, [MOD - 1] * 8, [MOD - 1] * 8)
        for _ in range(40)
    ]))
    suite.add("14_extreme", "all_max_alternating_k7_k8", format_cases([
        make_case(1000000000, 8, 7 if i % 2 == 0 else 8,
                  [MOD - 1] * 8, [MOD - 1 - (j == (i % 8)) for j in range(8)])
        for i in range(40)
    ]))

    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl",
              "002\r\n0000000004\t01\t01 \r\n0001\r\n0002\r\n003\t002\t003\r\n01\t01 \r\n01\t01",
              raw=True,
              expected="15\n44\n")
    suite.add("15_envelope", "leading_zeros_big_and_trailing_ws",
              "01\r\n0001000000000\t08\t08  \r\n"
              + "\t".join(["0000000001"] * 8) + " \r\n"
              + "\t".join(["0000000001"] * 8) + "\t",
              raw=True,
              expected=oracle("1\n1000000000 8 8\n" + " ".join(["1"] * 8) + "\n" + " ".join(["1"] * 8) + "\n"))

    suite.skip("16_recursion",
               "AMR10E is a linear recurrence of fixed order R <= 8 with no recursive graph or tree input to deepen recursion.")
    suite.skip("17_memory",
               "AMR10E caps T <= 40, R <= 8, K <= 8, so input is at most 7643 bytes and solver state is fixed O(1) matrices.")
    suite.skip("18_precision",
               "AMR10E specifies exact integer arithmetic modulo 1000000007 with no floating-point values or rounding.")
    suite.skip("19_collision",
               "AMR10E uses only dense arrays indexed up to R <= 8 and performs no hashing or keyed lookup structure.")
    suite.skip("20_heuristic_trap",
               "AMR10E asks for an exact modular sum of a fixed linear recurrence with no optimization choice or greedy heuristic.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
