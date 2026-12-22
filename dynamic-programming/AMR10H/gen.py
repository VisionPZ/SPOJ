#!/usr/bin/env python3
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def cost_formula_moments(order, quad_coeff, linear_coeff, const_coeff):
    total_sum = sum(order)
    first_moment = 0
    second_moment = 0
    prefix_sum = 0
    gap_sum = 0
    length = len(order)
    for pos, weight in enumerate(order):
        first_moment += weight * pos
        second_moment += weight * pos * pos
        if pos + 1 < length:
            prefix_sum += weight
            gap_sum += prefix_sum * (total_sum - prefix_sum)
    quad_part = 2 * quad_coeff * (total_sum * second_moment - first_moment * first_moment)
    linear_part = 2 * linear_coeff * gap_sum
    const_part = const_coeff * total_sum * total_sum
    return quad_part + linear_part + const_part


def brute_force_best(probs, quad_coeff, linear_coeff, const_coeff):
    counts = Counter(probs)
    distinct = sorted(counts.keys())
    total_len = len(probs)
    current = [0] * total_len
    best_cost = None

    def backtrack(pos):
        nonlocal best_cost
        if pos == total_len:
            candidate = cost_formula_moments(current, quad_coeff, linear_coeff, const_coeff)
            if best_cost is None or candidate < best_cost:
                best_cost = candidate
            return
        for value in distinct:
            if counts[value] > 0:
                counts[value] -= 1
                current[pos] = value
                backtrack(pos + 1)
                counts[value] += 1

    backtrack(0)
    return best_cost


def center_out_fraction(probs, quad_coeff, linear_coeff, const_coeff):
    descending = sorted(probs, reverse=True)
    length = len(descending)
    slots = {}
    for rank, value in enumerate(descending):
        if rank == 0:
            coord = 0
        elif rank % 2 == 1:
            coord = (rank + 1) // 2
        else:
            coord = -(rank // 2)
        slots[coord] = value
    total_sum = sum(descending)
    denom = total_sum * total_sum
    expected = Fraction(0, 1)
    coords = sorted(slots.keys())
    for first_coord in coords:
        for second_coord in coords:
            dist = abs(first_coord - second_coord)
            step = quad_coeff * dist * dist + linear_coeff * dist + const_coeff
            expected += Fraction(slots[first_coord] * slots[second_coord] * step, denom)
    return f"{expected.numerator}/{expected.denominator}"


def solve_one(probs, quad_coeff, linear_coeff, const_coeff):
    if len(probs) <= 7 and len(set(probs)) <= 7:
        if len(probs) <= 6:
            best_num = brute_force_best(probs, quad_coeff, linear_coeff, const_coeff)
            total_sum = sum(probs)
            frac = Fraction(best_num, total_sum * total_sum)
            return f"{frac.numerator}/{frac.denominator}"
    return center_out_fraction(probs, quad_coeff, linear_coeff, const_coeff)


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    cursor = 1
    lines = []
    for _ in range(test_count):
        gift_count = int(tokens[cursor])
        quad_coeff = int(tokens[cursor + 1])
        linear_coeff = int(tokens[cursor + 2])
        const_coeff = int(tokens[cursor + 3])
        cursor += 4
        probs = [int(tokens[cursor + idx]) for idx in range(gift_count)]
        cursor += gift_count
        lines.append(solve_one(probs, quad_coeff, linear_coeff, const_coeff))
    return "\n".join(lines) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for quad_coeff, linear_coeff, const_coeff, probs in cases:
        lines.append(f"{len(probs)} {quad_coeff} {linear_coeff} {const_coeff}")
        lines.append(" ".join(str(val) for val in probs))
    return "\n".join(lines) + "\n"


def random_probs(rng, gift_count):
    if gift_count == 1:
        return [100]
    cuts = sorted(rng.sample(range(1, 100), gift_count - 1))
    result = [cuts[0]]
    for idx in range(1, gift_count - 1):
        result.append(cuts[idx] - cuts[idx - 1])
    result.append(100 - cuts[-1])
    return result


def biased_probs(rng, gift_count):
    if gift_count == 1:
        return [100]
    base = [1] * gift_count
    remaining = 100 - gift_count
    power = rng.choice([0.5, 1.0, 2.0, 4.0])
    weights = [rng.random() ** power for _ in range(gift_count)]
    total_weight = sum(weights)
    if total_weight == 0:
        base[0] += remaining
        return base
    assigned = 0
    for idx in range(gift_count - 1):
        share = int(remaining * weights[idx] / total_weight)
        base[idx] += share
        assigned += share
    base[gift_count - 1] += remaining - assigned
    rng.shuffle(base)
    return base


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        if idx < 20:
            gift_count = rng.randint(1, 6)
        elif idx < 50:
            gift_count = rng.randint(7, 14)
        else:
            gift_count = rng.randint(15, 20)
        quad_coeff = rng.randint(0, 10)
        linear_coeff = rng.randint(0, 10)
        const_coeff = rng.randint(0, 10)
        if idx % 2 == 0:
            probs = random_probs(rng, gift_count)
        else:
            probs = biased_probs(rng, gift_count)
        cases.append((quad_coeff, linear_coeff, const_coeff, probs))
    return format_cases(cases)


def verify_oracle_constants():
    sample_in = (
        "4\n"
        "3 0 1 0\n"
        "60 10 30\n"
        "1 1 1 0\n"
        "100\n"
        "1 1 1 3\n"
        "100\n"
        "4 3 7 2\n"
        "25 25 25 25\n"
    )
    assert oracle(sample_in) == "3/5\n0/1\n3/1\n73/4\n"
    assert center_out_fraction([60, 10, 30], 0, 1, 0) == "3/5"
    assert center_out_fraction([25, 25, 25, 25], 3, 7, 2) == "73/4"
    probe = [41, 23, 17, 11, 5, 3]
    for quad_coeff, linear_coeff in ((0, 1), (1, 0), (3, 7), (10, 10)):
        brute_val = brute_force_best(probe, quad_coeff, linear_coeff, 2)
        frac = Fraction(brute_val, 10000)
        assert center_out_fraction(probe, quad_coeff, linear_coeff, 2) == f"{frac.numerator}/{frac.denominator}"


def build_suite():
    verify_oracle_constants()
    suite = Suite(
        "AMR10H",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=6004,
        max_output_bytes=1300,
    )

    sample_text = (
        "4\n"
        "3 0 1 0\n"
        "60 10 30\n"
        "1 1 1 0\n"
        "100\n"
        "1 1 1 3\n"
        "100\n"
        "4 3 7 2\n"
        "25 25 25 25\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_zeros", format_cases([
        (0, 0, 0, [100]),
        (10, 0, 0, [100]),
        (0, 10, 0, [100]),
        (0, 0, 10, [100]),
        (10, 10, 10, [100]),
    ]))
    suite.add("02_tiny", "n2_pairs", format_cases([
        (0, 0, 0, [50, 50]),
        (1, 0, 0, [1, 99]),
        (0, 1, 0, [99, 1]),
        (1, 1, 1, [2, 98]),
        (10, 10, 10, [49, 51]),
        (3, 7, 5, [37, 63]),
    ]))
    suite.add("02_tiny", "n3_small", format_cases([
        (0, 1, 0, [1, 1, 98]),
        (1, 0, 0, [98, 1, 1]),
        (1, 1, 0, [1, 98, 1]),
        (10, 10, 10, [33, 33, 34]),
        (5, 3, 2, [10, 20, 70]),
    ]))

    suite.add("03_boundary", "coeff_corners", format_cases([
        (0, 0, 0, [5] * 20),
        (10, 0, 0, [5] * 20),
        (0, 10, 0, [5] * 20),
        (0, 0, 10, [5] * 20),
        (10, 10, 0, [5] * 20),
        (10, 0, 10, [5] * 20),
        (0, 10, 10, [5] * 20),
        (10, 10, 10, [5] * 20),
    ]))
    suite.add("03_boundary", "all_n_values", format_cases([
        (10, 10, 10, [100 - (size - 1)] + [1] * (size - 1))
        for size in range(1, 21)
    ]))
    suite.add("03_boundary", "t1_max_n", format_cases([
        (10, 10, 10, [10, 9, 8, 7, 6, 5, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3, 2, 2, 2, 2]),
    ]))
    suite.add("03_boundary", "t100_min_n", format_cases([
        (idx % 11, (idx * 3) % 11, (idx * 7) % 11, [100])
        for idx in range(100)
    ]))

    suite.add("04_structured", "orderings", format_cases([
        (2, 5, 1, [1, 2, 3, 4, 5, 6, 7, 8, 9, 55]),
        (2, 5, 1, [55, 9, 8, 7, 6, 5, 4, 3, 2, 1]),
        (1, 1, 0, [10, 10, 10, 10, 10, 10, 10, 10, 10, 10]),
        (3, 2, 1, [1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9]),
        (4, 6, 0, [9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1, 9, 1]),
        (7, 3, 2, [41, 41, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ]))
    suite.add("04_structured", "uniform_divisors", format_cases([
        (3, 5, 2, [100 // size] * size)
        for size in (1, 2, 4, 5, 10, 20)
    ]))
    suite.add("04_structured", "symmetric_and_skew", format_cases([
        (10, 1, 0, [1, 2, 4, 8, 16, 32, 37]),
        (1, 10, 0, [37, 32, 16, 8, 4, 2, 1]),
        (5, 5, 5, [1, 1, 2, 3, 5, 8, 13, 21, 46]),
        (0, 10, 3, [50, 25, 12, 6, 3, 2, 1, 1]),
    ]))

    suite.add("05_adversarial", "near_ties_and_extremes", format_cases([
        (10, 0, 0, [18, 17, 16, 15, 14, 13, 7]),
        (0, 10, 0, [18, 17, 16, 15, 14, 13, 7]),
        (10, 1, 0, [20, 19, 18, 17, 16, 10]),
        (1, 10, 0, [20, 19, 18, 17, 16, 10]),
        (10, 10, 0, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9]),
        (10, 0, 0, [10, 10, 10, 10, 10, 10, 10, 10, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1]),
        (0, 10, 0, [10, 10, 10, 10, 10, 10, 10, 10, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1]),
        (9, 10, 1, [30, 29, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 22]),
    ]))
    suite.add("05_adversarial", "single_peak_shift", format_cases([
        (10, 10, 10, [1] * pos + [81] + [1] * (19 - pos))
        for pos in range(20)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=100)

    all_n2_cases = [
        (3, 5, 2, [first_val, 100 - first_val])
        for first_val in range(1, 51)
    ]
    suite.add("07_exhaustive", "all_n2_distributions", format_cases(all_n2_cases))
    all_coeff_grid = [
        (quad_coeff, linear_coeff, const_coeff, [40, 30, 20, 10])
        for quad_coeff in (0, 1, 10)
        for linear_coeff in (0, 1, 10)
        for const_coeff in (0, 1, 10)
    ]
    suite.add("07_exhaustive", "coeff_grid_n4", format_cases(all_coeff_grid))
    all_n3_tens = [
        (4, 7, 1, [first_val, second_val, 100 - first_val - second_val])
        for first_val in range(10, 90, 10)
        for second_val in range(first_val, 100 - first_val, 10)
        if 100 - first_val - second_val >= second_val
    ]
    suite.add("07_exhaustive", "n3_tens_sorted", format_cases(all_n3_tens))

    max_in_probs = [18, 10, 10, 10, 10, 10, 10, 10, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    suite.add("08_max_input", "t100_n20_6004b", format_cases([
        (10, 10, 10, max_in_probs)
        for _ in range(100)
    ]))
    max_in_varied = []
    for idx in range(100):
        rotated = max_in_probs[idx % 20:] + max_in_probs[:idx % 20]
        max_in_varied.append((10, 10, 10, rotated))
    suite.add("08_max_input", "t100_n20_rotated", format_cases(max_in_varied))

    max_out_probs = [6, 5, 4, 5, 5, 5, 5, 3, 5, 5, 6, 5, 5, 5, 5, 5, 6, 5, 5, 5]
    suite.add("09_max_output", "t100_den5000", format_cases([
        (8, 9, 10, max_out_probs)
        for _ in range(100)
    ]))
    max_out_alt = [
        (8, 9, 10, [6, 5, 4, 5, 5, 5, 5, 3, 5, 5, 6, 5, 5, 5, 5, 5, 6, 5, 5, 5]
         if idx % 2 == 0 else [7, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 3])
        for idx in range(100)
    ]
    suite.add("09_max_output", "t100_wide_fractions", format_cases(max_out_alt))

    suite.add("10_format", "blank_lines_spaces", (
        "\n  4  \n\n"
        "  3   0   1   0  \n"
        "  60   10   30  \n\n"
        "1 1 1 0\n"
        "100\n\n\n"
        "1   1   1   3\n"
        "  100  \n\n"
        "4 3 7 2\n"
        "25   25   25   25  \n\n"
    ), raw=True)
    suite.add("10_format", "crlf_lines", (
        "3\r\n"
        "3 0 1 0\r\n"
        "60 10 30\r\n"
        "1 1 1 3\r\n"
        "100\r\n"
        "4 3 7 2\r\n"
        "25 25 25 25\r\n"
    ), raw=True)

    suite.add("11_state", "alternating_blocks", format_cases(
        [
            (10, 10, 10, [18, 10, 10, 10, 10, 10, 10, 10, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
            if idx % 3 == 0 else (
                (0, 0, 0, [100])
                if idx % 3 == 1 else
                (0, 1, 0, [60, 10, 30])
            )
            for idx in range(100)
        ]
    ))
    suite.add("11_state", "repeated_identical_100", format_cases([
        (7, 9, 3, [21, 19, 17, 13, 11, 7, 5, 3, 2, 2])
        for _ in range(100)
    ]))

    suite.add("12_numeric", "gcd_spectrum", format_cases([
        (0, 0, 0, [100]),
        (0, 0, 1, [100]),
        (0, 0, 10, [100]),
        (0, 1, 0, [50, 50]),
        (0, 1, 0, [20, 20, 20, 20, 20]),
        (1, 0, 0, [25, 25, 25, 25]),
        (10, 10, 10, [5] * 20),
        (8, 9, 10, max_out_probs),
        (1, 1, 0, [1, 2, 97]),
        (1, 0, 0, [3, 97]),
        (0, 1, 0, [7, 93]),
        (1, 1, 1, [11, 89]),
    ]))
    suite.add("12_numeric", "coprime_pairs", format_cases([
        (10, 9, 10, [val, 100 - val])
        for val in range(1, 50, 2)
    ]))

    long_cases = []
    for idx in range(100):
        quad_coeff = 10 - (idx % 3)
        linear_coeff = 10 - (idx % 4)
        const_coeff = 10 - (idx % 5)
        probs = [1] * 20
        probs[0] = 81 - (idx % 12)
        probs[idx % 19 + 1] += idx % 12
        long_cases.append((quad_coeff, linear_coeff, const_coeff, probs))
    suite.add("13_long_run", "t100_n20_heavy", format_cases(long_cases))

    extreme_cases = []
    for idx in range(100):
        if idx % 2 == 0:
            probs = [5] * 20
        else:
            probs = [18, 10, 10, 10, 10, 10, 10, 10] + [1] * 12
        extreme_cases.append((10, 10, 10, probs))
    suite.add("14_extreme", "t100_n20_all_max", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_nl", (
        "3\n"
        "3 0 1 0\n"
        "60 10 30\n"
        "1 1 1 3\n"
        "100\n"
        "4 3 7 2\n"
        "25 25 25 25"
    ), raw=True)
    suite.add("15_envelope", "tabs_leading_zeros_crlf", (
        "004\r\n"
        "\t03\t00\t01\t00\t\r\n"
        "060\t010\t030\r\n"
        "   \r\n"
        "01 01 01 00\r\n"
        "100\t \r\n"
        "001\t001\t001\t003\r\n"
        "0100\r\n"
        "004 003 007 002\r\n"
        "025\t025\t025\t025"
    ), raw=True)
    suite.add("15_envelope", "leading_blanks_and_spaces", (
        "\n\n  2  \n"
        " 5\t6\t7 \n"
        "10\t20\t30\t40\n"
        "   \n"
        "\t10\t10\t10\n"
        "05 05 05 05 05 05 05 05 05 05 05 05 05 05 05 05 05 05 05 05"
    ), raw=True)

    suite.skip("16_recursion", "Statement bounds N <= 20 and T <= 100 with no graph or tree input, so no deep recursion exists.")
    suite.skip("17_memory", "Statement bounds N <= 20 and T <= 100 (at most 6004 input bytes), so memory allocation stays tiny.")
    suite.skip("18_precision", "Statement requires exact reduced integer fractions over 10000 with integer inputs, so no floating point exists.")
    suite.skip("19_collision", "Statement has no keys, strings, or hash lookup; probabilities are small integers summing to 100.")

    suite.add("20_heuristic_trap", "naive_orders_fail", format_cases([
        (0, 1, 0, [1, 1, 1, 1, 1, 1, 1, 1, 1, 91]),
        (1, 0, 0, [91, 1, 1, 1, 1, 1, 1, 1, 1, 1]),
        (10, 10, 0, [50, 1, 1, 1, 1, 1, 1, 1, 1, 42]),
        (10, 0, 0, [40, 2, 35, 2, 15, 2, 2, 2]),
        (0, 10, 0, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 45]),
        (5, 5, 1, [30, 1, 25, 1, 20, 1, 15, 7]),
    ]))
    suite.add("20_heuristic_trap", "distinct_asymmetric", format_cases([
        (10, 1, 0, [34, 21, 13, 8, 5, 4, 3, 3, 2, 2, 2, 1, 1, 1]),
        (1, 10, 0, [1, 1, 1, 2, 2, 2, 3, 3, 4, 5, 8, 13, 21, 34]),
        (3, 7, 2, [28, 22, 16, 12, 8, 6, 4, 2, 1, 1]),
        (7, 3, 2, [1, 1, 2, 4, 6, 8, 12, 16, 22, 28]),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
