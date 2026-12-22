#!/usr/bin/env python3
from decimal import Decimal, getcontext
from fractions import Fraction
import itertools
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

getcontext().prec = 60

MAX_CASES = 100
MAX_STUDENTS = 10**12
MAX_INPUT_BYTES = len(f"{MAX_CASES}\n") + MAX_CASES * len(f"{MAX_STUDENTS}\n")
MAX_OUTPUT_BYTES = MAX_CASES * len("27.208237\n")
EULER_GAMMA = Decimal("0.577215664901532860606512090082402431042159335939923598805767")
EXP_ONE = Decimal(1).exp()
EXACT_CUTOFF = 120
CORRECTION_TERMS = 38


def build_derangement_counts(limit):
    counts = [1] * (limit + 1)
    if limit >= 1:
        counts[1] = 0
    for idx in range(2, limit + 1):
        counts[idx] = (idx - 1) * (counts[idx - 1] + counts[idx - 2])
    return counts


DERANGEMENTS = build_derangement_counts(EXACT_CUTOFF)
FACTORIALS = [math.factorial(idx) for idx in range(EXACT_CUTOFF + 1)]


def exact_fraction_expectation(student_count):
    derangement_n = DERANGEMENTS[student_count]
    fact_n = FACTORIALS[student_count]
    total = Fraction(0, 1)
    for cycle_len in range(2, student_count + 1):
        rem_count = student_count - cycle_len
        numerator = fact_n * DERANGEMENTS[rem_count]
        denominator = cycle_len * FACTORIALS[rem_count] * derangement_n
        total += Fraction(numerator, denominator)
    return total


def bernoulli_even_table(max_pair):
    return [_single_bernoulli(2 * pair) for pair in range(1, max_pair + 1)]


def _single_bernoulli(order):
    row = [Fraction(0, 1)] * (order + 1)
    for m_idx in range(order + 1):
        row[m_idx] = Fraction(1, m_idx + 1)
        for j_idx in range(m_idx, 0, -1):
            row[j_idx - 1] = j_idx * (row[j_idx - 1] - row[j_idx])
    return row[0]


BERNOULLI_EVEN = bernoulli_even_table(10)
DEC_CORRECTIONS = [
    EXP_ONE * Decimal(DERANGEMENTS[m_idx]) / Decimal(FACTORIALS[m_idx]) - Decimal(1)
    for m_idx in range(CORRECTION_TERMS)
]


def oracle_value(student_count):
    if student_count <= EXACT_CUTOFF:
        frac = exact_fraction_expectation(student_count)
        return Decimal(frac.numerator) / Decimal(frac.denominator)
    n_dec = Decimal(student_count)
    inv_n = Decimal(1) / n_dec
    inv_sq = inv_n * inv_n
    harmonic = n_dec.ln() + EULER_GAMMA + inv_n / Decimal(2)
    power = inv_sq
    for pair_idx, b_val in enumerate(BERNOULLI_EVEN, start=1):
        coeff = Decimal(b_val.numerator) / Decimal(b_val.denominator)
        harmonic -= (coeff / Decimal(2 * pair_idx)) * power
        power *= inv_sq
    expected = harmonic - Decimal(1)
    for m_idx in range(CORRECTION_TERMS):
        expected += DEC_CORRECTIONS[m_idx] / (n_dec - Decimal(m_idx))
    return expected


def format_decimal(value):
    return f"{value:.6f}"


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    case_count = tokens[0]
    lines = [format_decimal(oracle_value(tokens[idx + 1])) for idx in range(case_count)]
    return "\n".join(lines) + "\n"


def brute_derangement_expectation(student_count):
    total_teams = 0
    derangement_count = 0
    for perm in itertools.permutations(range(student_count)):
        if any(perm[idx] == idx for idx in range(student_count)):
            continue
        derangement_count += 1
        visited = [False] * student_count
        cycles = 0
        for start in range(student_count):
            if visited[start]:
                continue
            cycles += 1
            curr = start
            while not visited[curr]:
                visited[curr] = True
                curr = perm[curr]
        total_teams += cycles
    return Fraction(total_teams, derangement_count)


def verify_oracle():
    for small_n in range(2, 7):
        assert exact_fraction_expectation(small_n) == brute_derangement_expectation(small_n)
    assert oracle("2\n3\n4\n") == "1.000000\n1.333333\n"
    assert exact_fraction_expectation(5) == Fraction(64, 44)
    assert format_decimal(oracle_value(2)) == "1.000000"


def pack_case(values):
    return f"{len(values)}\n" + "\n".join(str(val) for val in values) + "\n"


def make_random_block(rng, per_seed):
    mode = rng.randrange(4)
    values = []
    for _ in range(per_seed):
        if mode == 0:
            values.append(rng.randint(2, 120))
        elif mode == 1:
            values.append(rng.randint(2, 10**6))
        elif mode == 2:
            exp_val = rng.randint(1, 12)
            upper = min(MAX_STUDENTS, 10**exp_val)
            values.append(rng.randint(2, upper))
        else:
            values.append(rng.randint(10**9, MAX_STUDENTS))
    return pack_case(values)


def build_suite():
    verify_oracle()
    suite = Suite(
        "CNTTEAMS",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n3\n4\n")

    suite.add("02_tiny", "n2", pack_case([2]))
    suite.add("02_tiny", "n3", pack_case([3]))
    suite.add("02_tiny", "small_mix", pack_case([2, 3, 4, 5, 6]))

    suite.add("03_boundary", "min_max", pack_case([2, 3, MAX_STUDENTS - 1, MAX_STUDENTS]))
    suite.add("03_boundary", "table_cutoff", pack_case([62, 63, 64, 65, 66, 67]))
    suite.add("03_boundary", "oracle_cutoff", pack_case([118, 119, 120, 121, 122]))
    suite.add("03_boundary", "powers_of_ten", pack_case([10**exp_val + off for exp_val in range(1, 13) for off in (-1, 0, 1) if 10**exp_val + off >= 2 and 10**exp_val + off <= MAX_STUDENTS]))

    suite.add("04_structured", "ascending", pack_case(list(range(2, 102))))
    suite.add("04_structured", "descending", pack_case(list(range(101, 1, -1))))
    suite.add("04_structured", "all_max", pack_case([MAX_STUDENTS] * MAX_CASES))
    suite.add("04_structured", "alternating", pack_case([2 if idx % 2 == 0 else MAX_STUDENTS for idx in range(MAX_CASES)]))

    suite.add("05_adversarial", "cutoff_repeat", pack_case([64 if idx % 2 == 0 else 65 for idx in range(MAX_CASES)]))
    suite.add("05_adversarial", "top_hundred", pack_case(list(range(MAX_STUDENTS - 99, MAX_STUDENTS + 1))))
    suite.add("05_adversarial", "tiny_and_huge", pack_case([2, 4, 10, 64, 65, 10**6, 10**9, MAX_STUDENTS] * 12 + [3, 10**12 - 7, 10**12 - 1, 10**12]))

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_CASES)

    suite.exhaustive_cases(lambda: [
        ("r2_10", pack_case(list(range(2, 11)))),
        ("r11_25", pack_case(list(range(11, 26)))),
        ("r26_50", pack_case(list(range(26, 51)))),
        ("r51_75", pack_case(list(range(51, 76)))),
        ("r76_100", pack_case(list(range(76, 101)))),
    ])

    suite.add("08_max_input", "distinct_13digit", pack_case([MAX_STUDENTS - idx for idx in range(MAX_CASES)]))
    suite.add("08_max_input", "distinct_12digit", pack_case([10**11 + idx * 10**9 for idx in range(MAX_CASES)]))

    suite.add("09_max_output", "two_digit_out", pack_case([MAX_STUDENTS - idx * 1234567 for idx in range(MAX_CASES)]))
    suite.add("09_max_output", "mid_two_digit", pack_case([10**9 + idx * 999983 for idx in range(MAX_CASES)]))

    suite.add("10_format", "blank_lines", "4\n\n2\n\n64\n\n65\n\n1000000000000\n\n")
    suite.add("10_format", "extra_spaces", "  4   \n   3   4   \n   1000   1000000   \n")
    suite.add("10_format", "mixed_layout", "\n5\n\n  2\n3   \n\n  64\t65\n  999999999999  \n")

    suite.add("11_state", "repeated_pairs", pack_case([2, 10**12, 3, 10**12, 64, 65] * 16 + [4, 5, 6, 7]))
    suite.add("11_state", "ramp_repeat", pack_case(list(range(55, 75)) * 5))
    suite.add("11_state", "blocks_mixed", pack_case([2] * 20 + [64] * 20 + [65] * 20 + [10**6] * 20 + [10**12] * 20))

    suite.add("12_numeric", "pow2_edges", pack_case([2**k + off for k in range(2, 40) for off in (-1, 0) if 2**k + off >= 2] + [MAX_STUDENTS]))
    suite.add("12_numeric", "int32_edges", pack_case([2**31 - 2, 2**31 - 1, 2**31, 2**31 + 1, 2**32 - 1, 2**32, 2**32 + 1, 10**10, 10**11, MAX_STUDENTS]))
    suite.add("12_numeric", "small_denom_edges", pack_case([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25]))

    suite.add("13_long_run", "hundred_near_max", pack_case([MAX_STUDENTS - idx * 3 for idx in range(MAX_CASES)]))
    suite.add("13_long_run", "hundred_post_cutoff", pack_case(list(range(65, 165))))

    suite.add("14_extreme", "max_combined_asc", pack_case([MAX_STUDENTS - 2 * (MAX_CASES - 1 - idx) for idx in range(MAX_CASES)]))
    suite.add("14_extreme", "max_combined_stride", pack_case([MAX_STUDENTS - idx * 10**9 for idx in range(MAX_CASES)]))

    suite.add("15_envelope", "no_trailing_nl", "3\n2\n64\n1000000000000", raw=True, expected=oracle("3\n2\n64\n1000000000000\n"))
    suite.add("15_envelope", "leading_zeros", "0003\n0000000000004\n000065\n01000000000000\n")
    suite.add("15_envelope", "crlf_tabs", "3\t \r\n\t2\t\r\n64  \r\n1000000000000\t\r\n", raw=True, expected=oracle("3\n2\n64\n1000000000000\n"))
    suite.add("15_envelope", "blank_crlf_eof", "\r\n2\r\n\r\n\t10\r\n\r\n999999999999  ", raw=True, expected=oracle("2\n10\n999999999999\n"))

    suite.add("18_precision", "near_midpoints", pack_case([
        1200, 2746, 2849, 1000666, 1000667, 5644773,
        1000000996, 1000000997, 1000001997, 1220815401,
        812014338412, 812014338413, 812014338414,
        812015150427, 812015150428, 812015150429,
        999998719168, 999998719169, 999998719170,
        999999719167, 999999719168, 999999719169,
    ]))
    suite.add("18_precision", "magnitude_sweep", pack_case([int(10 ** (idx / 4.0)) for idx in range(2, 49)]))
    suite.add("18_precision", "close_neighbors", pack_case([base + off for base in (64, 120, 1000, 10**5, 10**6, 10**7, 10**9, MAX_STUDENTS - 5) for off in range(5)]))

    suite.skip("16_recursion", "Input has T<=100 independent integers N<=10^12 with no graph, tree, or nested structure needing recursion.")
    suite.skip("17_memory", "Problem takes T<=100 scalar queries with no array, grid, or string input requiring large allocations.")
    suite.skip("19_collision", "Scalar formula needs no hash container or key lookup over the T<=100 independent integer queries.")
    suite.skip("20_heuristic_trap", "Exact expectation of derangement cycles has no greedy or approximate decision procedure.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['random_seed_count']} seeds")


if __name__ == "__main__":
    build_suite()
