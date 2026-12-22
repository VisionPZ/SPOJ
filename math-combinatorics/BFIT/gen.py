#!/usr/bin/env python3
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = len("1000\n") + 1000 * (len("10000\n") + 10000 * 5)
MAX_OUTPUT_BYTES = 1000 * len("19998.0000 -29997.0000\n")
SCALE = 10000


def format_fraction(value):
    is_negative = value < 0
    magnitude = -value if is_negative else value
    scaled = magnitude * SCALE
    num = scaled.numerator
    den = scaled.denominator
    whole = num // den
    rem = num % den
    twice = rem * 2
    if twice > den or (twice == den and (whole & 1) == 1):
        whole += 1
    if whole == 0:
        return "0.0000"
    prefix = "-" if is_negative else ""
    return f"{prefix}{whole // SCALE}.{whole % SCALE:04d}"


def solve_sequence(values):
    count = len(values)
    if count <= 0:
        return "0.0000 0.0000"
    if count == 1:
        return f"0.0000 {format_fraction(Fraction(values[0], 1))}"
    total_values = sum(values)
    twice_mean_t = count + 1
    covariance_scaled = 0
    variance_scaled = 0
    for index, current in enumerate(values, 1):
        centered_t = 2 * index - twice_mean_t
        covariance_scaled += centered_t * (count * current - total_values)
        variance_scaled += centered_t * centered_t
    slope = Fraction(2 * covariance_scaled, count * variance_scaled)
    intercept = Fraction(total_values, count) - slope * Fraction(count + 1, 2)
    return f"{format_fraction(slope)} {format_fraction(intercept)}"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(case_count):
        if pos >= len(tokens):
            break
        sample_count = int(tokens[pos])
        pos += 1
        values = [int(tokens[pos + offset]) for offset in range(sample_count)]
        pos += sample_count
        lines.append(solve_sequence(values))
    return ("\n".join(lines) + "\n") if lines else ""


def format_cases(cases, separator=" ", line_end="\n", between="", indent=""):
    parts = [f"{indent}{len(cases)}{line_end}"]
    for values in cases:
        if between:
            parts.append(between)
        body = separator.join(str(v) for v in values)
        parts.append(f"{indent}{len(values)}{line_end}{indent}{body}{line_end}")
    return "".join(parts)


def verify_oracle():
    assert solve_sequence([1, 1, 1]) == "0.0000 1.0000"
    assert solve_sequence([1, 2, 3]) == "1.0000 0.0000"
    assert solve_sequence([1, 3, 1]) == "0.0000 1.6667"
    assert solve_sequence([1] + [0] * 127).endswith(" 0.0312")
    assert solve_sequence([3] + [0] * 127).endswith(" 0.0938")
    assert solve_sequence([-9999, 9999]) == "19998.0000 -29997.0000"


def build_suite():
    verify_oracle()
    suite = Suite(
        "BFIT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
        max_total_bytes=256 * 1024 * 1024,
    )

    suite.sample(
        "3\n"
        "3\n"
        "1 1 1\n"
        "3\n"
        "1 2 3\n"
        "3\n"
        "1 3 1\n"
    )

    suite.add("02_tiny", "single_values", format_cases([
        [0], [1], [-1], [9999], [-9999],
    ]))
    suite.add("02_tiny", "pairs_and_triples", format_cases([
        [0, 0], [0, 1], [1, 0], [-1, 1], [0, 0, 0],
    ]))

    suite.add("03_boundary", "pair_extremes", format_cases([
        [9999, 9999], [-9999, -9999], [9999, -9999], [-9999, 9999],
        [0, 9999], [9999, 0], [0, -9999], [-9999, 0],
    ]))
    suite.add("03_boundary", "max_n_constants", format_cases([
        [0] * 10000,
        [9999] * 10000,
        [-9999] * 10000,
    ]))
    suite.add("03_boundary", "max_t_single", format_cases(
        [[(i % 19999) - 9999] for i in range(1000)]
    ))

    suite.add("04_structured", "monotone_and_constant", format_cases([
        list(range(1, 501)),
        list(range(500, 0, -1)),
        [42] * 500,
        [0 if i % 2 == 0 else 9999 for i in range(500)],
        [-9999 if i % 2 == 0 else 9999 for i in range(500)],
        [i % 100 for i in range(1000)],
        [0] * 250 + [9999] * 250,
    ]))
    suite.add("04_structured", "symmetry_and_impulses", format_cases([
        [9999] + [0] * 499,
        [0] * 250 + [9999] + [0] * 249,
        [0] * 499 + [9999],
        [abs(i - 250) for i in range(501)],
        [-(abs(i - 250)) for i in range(501)],
        [i * 2 - 400 for i in range(401)],
    ]))

    suite.add("05_adversarial", "overflow_and_sign_cancel", format_cases([
        [9999] * 10000,
        [-9999] * 10000,
        [-9999] * 5000 + [9999] * 5000,
        [9999] * 5000 + [-9999] * 5000,
        [9999 if i % 2 == 0 else -9999 for i in range(10000)],
        [1] + [0] * 9998 + [-1],
        [-1] + [0] * 9998 + [1],
    ]))
    suite.add("05_adversarial", "near_zero_negative", format_cases([
        [0] * 9999 + [-1],
        [-1] + [0] * 9999,
        [1] + [0] * 9998 + [0],
        [0] * 5000 + [-1] + [0] * 4999,
        [1, 0, -1, 0, 1, 0, -1, 0],
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        mode = rng.randrange(4)
        for _ in range(per_seed):
            if mode == 0:
                n = rng.randint(1, 20)
                lo, hi = 0, 9999
            elif mode == 1:
                n = rng.randint(1, 25)
                lo, hi = -9999, 9999
            elif mode == 2:
                n = rng.randint(2, 12)
                lo, hi = -5, 5
            else:
                n = rng.randint(1, 30)
                lo, hi = -100, 100
            if rng.random() < 0.05:
                n = rng.randint(50, 120)
            cases.append([rng.randint(lo, hi) for _ in range(n)])
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        pair_cases = [[a, b] for a in range(5) for b in range(5)]
        yield "all_n2_0_to_4", format_cases(pair_cases)
        triple_cases = [[a, b, c] for a in range(3) for b in range(3) for c in range(3)]
        yield "all_n3_0_to_2", format_cases(triple_cases)
        bin4_cases = [[(mask >> bit) & 1 for bit in range(4)] for mask in range(16)]
        yield "all_n4_binary", format_cases(bin4_cases)
        bin5_cases = [[(mask >> bit) & 1 for bit in range(5)] for mask in range(32)]
        yield "all_n5_binary", format_cases(bin5_cases)
        signed_pair_cases = [[a, b] for a in range(-2, 3) for b in range(-2, 3)]
        yield "all_n2_minus2_to_2", format_cases(signed_pair_cases)

    suite.exhaustive_cases(make_exhaustive)

    max_base = [1000 + (i * 97) % 9000 for i in range(10000)]
    max_text_cache = " ".join(str(v) for v in max_base)
    max_expected_cache = solve_sequence(max_base)
    suite.add(
        "08_max_input",
        "t1000_n10000_4digit",
        "1000\n" + ("10000\n" + max_text_cache + "\n") * 1000,
        expected=(max_expected_cache + "\n") * 1000,
    )

    out_cases = [[-9999, 9999] for _ in range(1000)]
    suite.add("09_max_output", "t1000_wide_lines", format_cases(out_cases))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n\n  3  \n\n  3\n   1   1   1   \n\n\n3\n 1  2  3 \n\n  3  \n\n1   3   1\n\n",
    )
    suite.add(
        "10_format",
        "repeated_mixed_spacing",
        format_cases(
            [[1, 2, 3, 4], [4, 3, 2, 1], [1, 2, 3, 4], [-5, 0, 5]],
            separator="   ",
            between="\n\n",
            indent="  ",
        ),
    )

    suite.add("11_state", "mixed_lengths_and_signs", format_cases([
        [9999] * 1000,
        [1],
        [-9999, 9999],
        [0] * 500,
        [1, 1, 1],
        [1, 2, 3],
        [1, 3, 1],
        [-9999] * 1000,
        [1, 2, 3],
        [1],
    ]))

    suite.add("12_numeric", "large_negative_and_zero_sums", format_cases([
        [-1000000000] * 10000,
        [-1000000000] * 5000 + [9999] * 5000,
        [9999] * 5000 + [-1000000000] * 5000,
        [-10000, 10000] * 500,
        [-5, 0, 5],
        [-10, 10, 10, -10],
        [-1, -2, 0, 2, 1],
    ]))

    long_base_a = [1000 + (i * 53) % 9000 for i in range(10000)]
    long_base_b = [9999 - (i * 41) % 9000 for i in range(10000)]
    long_text_a = "10000\n" + " ".join(str(v) for v in long_base_a) + "\n"
    long_text_b = "10000\n" + " ".join(str(v) for v in long_base_b) + "\n"
    long_exp_a = solve_sequence(long_base_a) + "\n"
    long_exp_b = solve_sequence(long_base_b) + "\n"
    suite.add(
        "13_long_run",
        "t1000_n10000_alternating",
        "1000\n" + (long_text_a + long_text_b) * 500,
        expected=(long_exp_a + long_exp_b) * 500,
    )

    ext_base = [(-9999 if i % 2 == 0 else 9999) for i in range(10000)]
    ext_rev = [(-9999 if i % 2 == 1 else 9999) for i in range(10000)]
    ext_text_a = "10000\n" + " ".join(str(v) for v in ext_base) + "\n"
    ext_text_b = "10000\n" + " ".join(str(v) for v in ext_rev) + "\n"
    ext_exp_a = solve_sequence(ext_base) + "\n"
    ext_exp_b = solve_sequence(ext_rev) + "\n"
    suite.add(
        "14_extreme",
        "t1000_n10000_signed_max",
        "1000\n" + (ext_text_a + ext_text_b) * 500,
        expected=(ext_exp_a + ext_exp_b) * 500,
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n3\n1 2 3\n3\n1 3 1",
        expected="1.0000 0.0000\n0.0000 1.6667\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_and_tabs",
        "3\r\n3\r\n1\t1\t1\r\n3\r\n1\t2\t3\r\n3\r\n1\t3\t1\r\n",
        expected="0.0000 1.0000\n1.0000 0.0000\n0.0000 1.6667\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_and_plus",
        "0003\n0003\n+001 00001 +0001\n003\n0001 +2 0003\n03\n-0001 0000 -0002\n",
    )
    suite.add(
        "15_envelope",
        "one_number_per_line",
        "2\n4\n1\n2\n3\n4\n3\n10\n20\n30\n",
    )
    boundary_cases = [[-9999 + (i * 17) % 19999 for i in range(10000)] for _ in range(25)]
    boundary_text = format_cases(boundary_cases)
    boundary_exp = "\n".join(solve_sequence(c) for c in boundary_cases) + "\n"
    suite.add(
        "15_envelope",
        "cross_1mib_buffer",
        boundary_text,
        expected=boundary_exp,
    )

    suite.skip(
        "16_recursion",
        "BFIT computes closed-form least-squares sums over a flat sequence with no graph, tree, or recursive structure.",
    )

    mem_cases = [[(i * 131) % 10000 for i in range(10000)] for _ in range(100)]
    mem_exp = "\n".join(solve_sequence(c) for c in mem_cases) + "\n"
    suite.add("17_memory", "stream_100_max_n", format_cases(mem_cases), expected=mem_exp)

    precision_cases = [
        [1] + [0] * 127,
        [-1] + [0] * 127,
        [3] + [0] * 127,
        [-3] + [0] * 127,
        [5] + [0] * 127,
        [-5] + [0] * 127,
        [2] + [0] * 255,
        [-2] + [0] * 255,
        [6] + [0] * 255,
        [-6] + [0] * 255,
        [65] + [64] * 127,
        [-65] + [-64] * 127,
        [1] * 9999 + [0],
        [2] * 9999 + [1],
        [-2] * 9999 + [-1],
        [1] + [2] * 9999,
        [-1] + [-2] * 9999,
        [0] * 127 + [1],
        [0] * 127 + [3],
        [100] * 127 + [101],
    ]
    suite.add("18_precision", "half_ties_and_carries", format_cases(precision_cases))

    suite.skip(
        "19_collision",
        "BFIT accumulates two linear sums over sequential indices with no hash table, dictionary, or key-based lookup.",
    )
    suite.skip(
        "20_heuristic_trap",
        "BFIT has a unique closed-form global optimum for N >= 2 and uses no greedy choice or approximate heuristic.",
    )

    report = suite.write()
    print(
        f"BFIT suite written: level={report['suite_level']} "
        f"cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
