#!/usr/bin/env python3
from fractions import Fraction
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 2000
MAX_K = 50
MAX_LEN = 100000
MAX_INPUT_BYTES = MAX_N * (3 + MAX_K * 7)
MAX_OUTPUT_BYTES = MAX_N * 19
DECIMALS = 9
TOKEN_RE = re.compile(r"\d+")


def solve_full_markov(lengths):
    count = len(lengths)
    if count == 2:
        return Fraction(lengths[0] + lengths[1], 1)
    full_mask = (1 << (count - 1)) - 1
    states = []
    state_index = {}
    for mask in range(full_mask):
        for last in range(count):
            if last > 0 and not (mask & (1 << (last - 1))):
                continue
            state_index[(mask, last)] = len(states)
            states.append((mask, last))
    size = len(states)
    matrix = [[Fraction(0)] * (size + 1) for _ in range(size)]
    inv_degree = Fraction(1, count - 1)
    for row, (mask, last) in enumerate(states):
        matrix[row][row] = Fraction(1)
        rhs = Fraction(0)
        for nxt in range(count):
            if nxt == last:
                continue
            next_mask = mask if nxt == 0 else (mask | (1 << (nxt - 1)))
            if next_mask == full_mask:
                rhs += inv_degree * lengths[nxt]
            else:
                rhs += inv_degree * (2 * lengths[nxt])
                matrix[row][state_index[(next_mask, nxt)]] -= inv_degree
        matrix[row][size] = rhs
    for col in range(size):
        pivot = next(r for r in range(col, size) if matrix[r][col] != 0)
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        pivot_val = matrix[col][col]
        for j in range(col, size + 1):
            matrix[col][j] /= pivot_val
        for r in range(size):
            if r != col and matrix[r][col] != 0:
                factor = matrix[r][col]
                for j in range(col, size + 1):
                    matrix[r][j] -= factor * matrix[col][j]
    return Fraction(lengths[0]) + matrix[state_index[(0, 0)]][size]


def stage_coefficients(count):
    if count == 2:
        return Fraction(1), Fraction(1)
    denom = count - 1
    visits_zero = Fraction(0)
    total_steps = Fraction(1)
    for remaining in range(count - 2, 0, -1):
        visited_other = denom - remaining
        a00 = Fraction(1)
        a01 = -Fraction(visited_other, denom)
        a10 = -Fraction(1, denom)
        a11 = Fraction(1) - Fraction(visited_other - 1, denom)
        det = a00 * a11 - a01 * a10
        zero_from_one = (a00 * Fraction(1, denom)) / det
        steps_from_one = (a00 - a10) / det
        visits_zero += zero_from_one
        total_steps += steps_from_one
    visits_other = (total_steps - visits_zero) / denom
    coeff_zero = Fraction(1) + 2 * visits_zero
    coeff_other = 2 * visits_other - Fraction(1, denom)
    return coeff_zero, coeff_other


COEFF_CACHE = {k: stage_coefficients(k) for k in range(2, MAX_K + 1)}


def format_fraction(value):
    scale = 10 ** DECIMALS
    scaled = value * scale
    whole = scaled.numerator // scaled.denominator
    rem = scaled.numerator % scaled.denominator
    if rem * 2 >= scaled.denominator:
        whole += 1
    int_part = whole // scale
    frac_part = f"{whole % scale:0{DECIMALS}d}".rstrip("0")
    if not frac_part:
        frac_part = "0"
    return f"{int_part}.{frac_part}"


def oracle(text):
    tokens = TOKEN_RE.findall(text)
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[pos])
        pos += 1
        first_len = int(tokens[pos])
        other_sum = 0
        for idx in range(1, count):
            other_sum += int(tokens[pos + idx])
        pos += count
        coeff_zero, coeff_other = COEFF_CACHE[count]
        expected = coeff_zero * first_len + coeff_other * other_sum
        lines.append(format_fraction(expected))
    return "\n".join(lines) + "\n"


def format_case(lengths):
    return f"{len(lengths)} " + " ".join(str(x) for x in lengths)


def pack(cases):
    return f"{len(cases)}\n" + "\n".join(format_case(c) for c in cases) + "\n"


def check_oracle():
    assert oracle("2\n2 40 40\n3 50 50 50\n") == "80.0\n300.0\n"
    assert solve_full_markov([40, 40]) == Fraction(80, 1)
    assert solve_full_markov([50, 50, 50]) == Fraction(300, 1)
    assert solve_full_markov([10, 20, 30]) == Fraction(115, 1)
    for sample in ([10, 20, 30], [7, 3, 11, 5], [1, 100000, 2, 99999, 3]):
        cz, co = COEFF_CACHE[len(sample)]
        expected = cz * sample[0] + co * sum(sample[1:])
        assert expected == solve_full_markov(sample)


def build_suite():
    check_oracle()
    suite = Suite(
        "MADHULK",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.add("01_sample", "sample", "2\n2 40 40\n3 50 50 50\n", raw=True, expected="80.0\n300.0\n")

    suite.add("02_tiny", "min_two_ones", pack([[1, 1]]))
    suite.add("02_tiny", "min_two_diff", pack([[1, 2], [2, 1]]))
    suite.add("02_tiny", "min_three_ones", pack([[1, 1, 1]]))
    suite.add("02_tiny", "min_four_ones", pack([[1, 1, 1, 1]]))

    suite.add("03_boundary", "k_min_and_max", pack([
        [1, 1],
        [MAX_LEN, MAX_LEN],
        [1, MAX_LEN],
        [MAX_LEN, 1],
        [1] * MAX_K,
        [MAX_LEN] * MAX_K,
    ]))
    suite.add("03_boundary", "asymmetric_max_k", pack([
        [MAX_LEN] + [1] * (MAX_K - 1),
        [1] + [MAX_LEN] * (MAX_K - 1),
        [MAX_LEN, MAX_LEN] + [1] * (MAX_K - 2),
        [1] * (MAX_K - 1) + [MAX_LEN],
    ]))

    suite.add("04_structured", "sorted_and_reverse", pack([
        list(range(1, MAX_K + 1)),
        list(range(MAX_K, 0, -1)),
        list(range(MAX_LEN - MAX_K + 1, MAX_LEN + 1)),
        list(range(MAX_LEN, MAX_LEN - MAX_K, -1)),
    ]))
    suite.add("04_structured", "alternating", pack([
        [1 if i % 2 == 0 else MAX_LEN for i in range(MAX_K)],
        [MAX_LEN if i % 2 == 0 else 1 for i in range(MAX_K)],
        [50000 if i % 3 == 0 else 17 for i in range(49)],
    ]))
    suite.add("04_structured", "powers_and_primes", pack([
        [1 << (i % 17) for i in range(MAX_K)],
        [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71],
    ]))

    suite.add("05_adversarial", "coeff_swap_trap", pack([
        [MAX_LEN] + [1] * (k - 1) for k in range(2, MAX_K + 1)
    ]))
    suite.add("05_adversarial", "other_heavy_trap", pack([
        [1] + [MAX_LEN] * (k - 1) for k in range(2, MAX_K + 1)
    ]))

    for seed in range(1, 33):
        rng = random.Random(202600 + seed)
        cases = []
        for idx in range(200):
            if idx < 40:
                count = rng.randint(2, 8)
                high = 20 if seed % 2 == 0 else MAX_LEN
            elif idx < 160:
                count = rng.randint(2, MAX_K)
                high = MAX_LEN
            else:
                count = rng.choice([2, 3, 4, MAX_K - 1, MAX_K])
                high = MAX_LEN
            cases.append([rng.randint(1, high) for _ in range(count)])
        suite.add("06_random", f"s{seed:02d}", pack(cases), seed=str(seed))

    exhaustive_k2 = [[first, second] for first in range(1, 5) for second in range(1, 5)]
    exhaustive_k3 = [[a, b, c] for a in (1, 2, 3) for b in (1, 2, 3) for c in (1, 2, 3)]
    suite.add("07_exhaustive", "k2_grid", pack(exhaustive_k2))
    suite.add("07_exhaustive", "k3_cube", pack(exhaustive_k3))

    suite.add("08_max_input", "full_max", pack([[MAX_LEN] * MAX_K for _ in range(MAX_N)]))
    suite.add("09_max_output", "repeating_decimals", pack([[99999] * MAX_K for _ in range(MAX_N)]))

    suite.add("10_format", "blank_and_spaces", "\n2\n\n  2   40    40  \n\n\n   3  50   50  50   \n\n", raw=True)
    suite.add("10_format", "wrapped_lines", "3\n2\n40\n40\n3\n10\n20\n30\n4\n1\n2\n3\n4\n")

    suite.add("11_state", "mixed_sizes_repeat", pack([
        [MAX_LEN] * MAX_K,
        [1, 1],
        [MAX_LEN] * MAX_K,
        [10, 20, 30],
        [1] * (MAX_K - 1),
        [1, 1],
        [10, 20, 30],
    ]))
    suite.add("11_state", "descending_then_pair", pack([
        list(range(MAX_K, 0, -1)),
        [50, 50, 50],
        [40, 40],
        [MAX_LEN, 1, 1],
        [40, 40],
    ]))

    suite.add("12_numeric", "max_sum_and_disparity", pack([
        [MAX_LEN] * MAX_K,
        [MAX_LEN] + [1] * (MAX_K - 1),
        [1] + [MAX_LEN] * (MAX_K - 1),
        [99991, 99989, 99971],
        [2, 3, 5],
        [100000, 100000],
    ]))

    rng_long = random.Random(990001)
    long_cases = [[rng_long.randint(1, MAX_LEN) for _ in range(MAX_K)] for _ in range(MAX_N)]
    suite.add("13_long_run", "full_random_max_k", pack(long_cases))

    extreme_cases = [[MAX_LEN - ((i + j) % 4) for j in range(MAX_K)] for i in range(MAX_N)]
    suite.add("14_extreme", "combined_maxima", pack(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "2\n2 40 40\n3 50 50 50", raw=True, expected="80.0\n300.0\n")
    suite.add("15_envelope", "crlf_tabs_leading_zeros", "\r\n002\t\r\n02\t0040\t0040 \r\n\t003\t50\t050\t50\t\r\n", raw=True, expected="80.0\n300.0\n")
    suite.add("15_envelope", "spaces_only_separators", "  \n2\n   \n2 40 40\n \t \n3 10 20 30\n   ", raw=True, expected="80.0\n115.0\n")

    suite.add("18_precision", "thirds_and_harmonics", pack([
        [1, 1, 1],
        [1, 2, 2],
        [1, 1, 2],
        [100000, 1, 1],
        [1, 1, 100000],
        [99999] * 49,
        [99997] * 50,
        [1] * 49 + [100000],
        [100000] + [1] * 49,
    ]))
    suite.add("18_precision", "prime_counts_and_ties", pack([
        [7] * 3,
        [7] * 5,
        [7] * 7,
        [7] * 11,
        [7] * 13,
        [7] * 29,
        [7] * 47,
        [1, 2, 3, 4, 5, 6, 7],
        [3] * 17,
    ]))

    suite.add("20_heuristic_trap", "ignore_start_tunnel", pack([
        [MAX_LEN, 1, 1],
        [1, MAX_LEN, MAX_LEN],
        [MAX_LEN, 1, 1, 1, 1],
        [1, MAX_LEN, MAX_LEN, MAX_LEN, MAX_LEN],
    ]))
    suite.add("20_heuristic_trap", "uniform_average_fail", pack([
        [1, 1, MAX_LEN],
        [MAX_LEN, 1, 1, 1],
        [1] * 48 + [MAX_LEN, MAX_LEN],
        [MAX_LEN, MAX_LEN] + [1] * 48,
    ]))

    suite.skip(
        "16_recursion",
        "The tunnel layout is always a single-center star with k <= 50 and no nested structure, so the solution uses flat loops with zero recursion.",
    )
    suite.skip(
        "17_memory",
        "The statement bounds k <= 50 per independent test case, so the solver stores only a 51-element harmonic array under 1 KB against a 1536 MB limit.",
    )
    suite.skip(
        "19_collision",
        "The input contains only k tunnel lengths for a star graph with no string keys or lookups, so the solution uses no hash map or hash set.",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
