#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path
import math
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_T = 25
MAX_N = 20
MAX_X = 1_000_000
MAX_VAL = 20


def exact_value(target_x, ks, coeffs, ys, prec):
    getcontext().prec = prec
    weights = [Decimal(ks[i]) / Decimal(ys[i]) for i in range(len(ks))]
    total_weight = sum(weights)
    log_sum = Decimal(target_x).ln()
    for i in range(len(ks)):
        log_sum += weights[i] * (Decimal(coeffs[i]) / weights[i]).ln()
    return total_weight * (log_sum / total_weight).exp()


def solve_case(target_x, ks, coeffs, ys):
    prec = 260
    while prec <= 1040:
        val = exact_value(target_x, ks, coeffs, ys, prec)
        floored = int(val)
        frac = val - Decimal(floored)
        if abs(frac - Decimal("0.5")) > Decimal("1e-80"):
            return str(int(val.to_integral_value(rounding=ROUND_HALF_UP)))
        prec *= 2
    val = exact_value(target_x, ks, coeffs, ys, 1040)
    return str(int(val.to_integral_value(rounding=ROUND_HALF_UP)))


def oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    outputs = []
    for _ in range(test_count):
        var_count = int(tokens[pos])
        target_x = int(tokens[pos + 1])
        pos += 2
        ks = [int(tokens[pos + i]) for i in range(var_count)]
        pos += var_count
        coeffs = [int(tokens[pos + i]) for i in range(var_count)]
        pos += var_count
        ys = [int(tokens[pos + i]) for i in range(var_count)]
        pos += var_count
        outputs.append(solve_case(target_x, ks, coeffs, ys))
    return "\n".join(outputs) + "\n"


def fmt_case(target_x, ks, coeffs, ys):
    return (
        f"{len(ks)} {target_x}\n"
        + " ".join(str(v) for v in ks) + "\n"
        + " ".join(str(v) for v in coeffs) + "\n"
        + " ".join(str(v) for v in ys) + "\n"
    )


def fmt_batch(cases):
    return f"{len(cases)}\n" + "".join(fmt_case(*case) for case in cases)


def is_safe_not_half(target_x, ks, coeffs, ys):
    val = exact_value(target_x, ks, coeffs, ys, 220)
    frac = val - int(val)
    return abs(frac - Decimal("0.5")) > Decimal("1e-40")


def run_asserts():
    assert solve_case(4, [2], [3], [3]) == "24"
    assert solve_case(6, [1, 1], [1, 1], [1, 1]) == "5"
    assert solve_case(MAX_X, [1], [20], [20]) == "2" + "0" * 121
    assert solve_case(1, [20], [1], [1]) == "1"


def main():
    run_asserts()
    max_in_bytes = len(
        fmt_batch([(MAX_X, [20] * MAX_N, [20] * MAX_N, [20] * MAX_N) for _ in range(MAX_T)]).encode("utf-8")
    )
    max_out_bytes = len((("2" + "0" * 121 + "\n") * MAX_T).encode("utf-8"))
    suite = Suite(
        "BTCODE_B",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample("2\n1 4\n2\n3\n3\n2 6\n1 1\n1 1\n1 1\n")

    suite.add("02_tiny", "min_one", fmt_batch([(1, [1], [1], [1])]))
    suite.add("02_tiny", "min_k20", fmt_batch([(1, [20], [1], [1])]))
    suite.add("02_tiny", "two_ones", fmt_batch([(1, [1], [1], [1]), (1, [1, 1], [1, 1], [1, 1])]))
    suite.add("02_tiny", "prime_x2", fmt_batch([(2, [1], [1], [1]), (2, [1, 1], [1, 1], [1, 1])]))

    suite.add("03_boundary", "max_single_value", fmt_batch([(MAX_X, [1], [20], [20])]))
    suite.add("03_boundary", "min_x_max_n", fmt_batch([(1, [1] * MAX_N, [1] * MAX_N, [1] * MAX_N)]))
    suite.add("03_boundary", "max_x_max_n_min_ky", fmt_batch([(MAX_X, [1] * MAX_N, [20] * MAX_N, [20] * MAX_N)]))
    suite.add("03_boundary", "max_x_max_n_max_k", fmt_batch([(MAX_X, [20] * MAX_N, [20] * MAX_N, [1] * MAX_N)]))
    suite.add("03_boundary", "near_max_x", fmt_batch([
        (MAX_X - 1, [1], [20], [20]),
        (MAX_X - 1, [2], [20], [20]),
        (MAX_X - 1, [1], [19], [20]),
        (MAX_X, [1], [20], [19]),
    ]))
    suite.add("03_boundary", "y_1_to_20", fmt_batch([
        (MAX_X, [1] * 20, [20] * 20, list(range(1, 21))),
        (999983, [20] * 20, [1] * 20, list(range(1, 21))),
    ]))

    suite.add("04_structured", "all_equal_20", fmt_batch([(100, [20] * 20, [20] * 20, [20] * 20)]))
    suite.add("04_structured", "ascending_all", fmt_batch([(123456, list(range(1, 21)), list(range(1, 21)), list(range(1, 21)))]))
    suite.add("04_structured", "descending_k", fmt_batch([(123456, list(range(20, 0, -1)), [10] * 20, list(range(1, 21)))]))
    suite.add("04_structured", "alternating", fmt_batch([(
        654321,
        [1 if i % 2 == 0 else 20 for i in range(20)],
        [20 if i % 2 == 0 else 1 for i in range(20)],
        [1 if i % 2 == 0 else 20 for i in range(20)],
    )]))
    suite.add("04_structured", "distinct_primes_y", fmt_batch([(
        999983,
        [1, 3, 5, 7, 11, 13, 17, 19],
        [19, 17, 13, 11, 7, 5, 3, 1],
        [2, 3, 5, 7, 11, 13, 17, 19],
    )]))
    suite.add("04_structured", "skewed_weights", fmt_batch([(
        500000,
        [20] + [1] * 19,
        [1] + [20] * 19,
        [1] + [20] * 19,
    )]))

    suite.add("05_adversarial", "max_lcm_20", fmt_batch([
        (999983, [1] * 20, [20] * 20, [20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]),
        (999979, [20] * 20, [19] * 20, [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
        (1, [20] + [1] * 19, [1] + [20] * 19, [1, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 20]),
    ]))
    suite.add("05_adversarial", "large_coeff_diff", fmt_batch([
        (MAX_X, [20] * 10 + [1] * 10, [1] * 10 + [20] * 10, [1] * 10 + [20] * 10),
        (1, [20] * 10 + [1] * 10, [20] * 10 + [1] * 10, [20] * 10 + [1] * 10),
    ]))
    suite.add("05_adversarial", "single_large_prime_x", fmt_batch([
        (999983, [1], [19], [19]),
        (999979, [2], [17], [19]),
        (999961, [1], [20], [17]),
    ]))
    suite.add("05_adversarial", "max_weight_sum", fmt_batch([
        (MAX_X, [20] * 20, [20] * 20, [1] * 20),
        (999983, [20] * 20, [1] * 20, [1] * 20),
    ]))

    def make_random(rng, per_seed):
        cases = []
        while len(cases) < per_seed:
            if rng.random() < 0.2:
                var_count = rng.randint(1, 3)
            else:
                var_count = rng.randint(1, MAX_N)
            if rng.random() < 0.25:
                target_x = rng.randint(1, 100)
            else:
                target_x = rng.randint(1, MAX_X)
            ks = [rng.randint(1, MAX_VAL) for _ in range(var_count)]
            coeffs = [rng.randint(1, MAX_VAL) for _ in range(var_count)]
            ys = [rng.randint(1, MAX_VAL) for _ in range(var_count)]
            if is_safe_not_half(target_x, ks, coeffs, ys):
                cases.append((target_x, ks, coeffs, ys))
        return fmt_batch(cases)

    suite.random_cases(make_random, seeds=32, per_seed=MAX_T)

    all_single = []
    for target_x in (1, 2):
        for k_val in (1, 2):
            for a_val in (1, 2):
                for y_val in (1, 2):
                    all_single.append((target_x, [k_val], [a_val], [y_val]))
    suite.add("07_exhaustive", "n1_small_batch0", fmt_batch(all_single))

    pair_cases = []
    for k1 in (1, 2):
        for k2 in (1, 2):
            for y1 in (1, 2):
                for y2 in (1, 2):
                    pair_cases.append((3, [k1, k2], [1, 2], [y1, y2]))
    suite.add("07_exhaustive", "n2_x3_small", fmt_batch(pair_cases))

    pair_cases_x2 = []
    for a1 in (1, 2):
        for a2 in (1, 2):
            for k1 in (1, 2):
                for k2 in (1, 2):
                    if is_safe_not_half(2, [k1, k2], [a1, a2], [1, 2]):
                        pair_cases_x2.append((2, [k1, k2], [a1, a2], [1, 2]))
    suite.add("07_exhaustive", "n2_x2_small", fmt_batch(pair_cases_x2))

    suite.add("08_max_input", "all_20_max_x", fmt_batch([
        (MAX_X, [20] * MAX_N, [20] * MAX_N, [20] * MAX_N) for _ in range(MAX_T)
    ]))
    suite.add("08_max_input", "all_20_mixed_primes", fmt_batch([
        (MAX_X - idx, [10 + (idx + j) % 11 for j in range(MAX_N)],
         [10 + (2 * idx + j) % 11 for j in range(MAX_N)],
         [10 + (3 * idx + j) % 11 for j in range(MAX_N)])
        for idx in range(MAX_T)
    ]))

    suite.add("09_max_output", "all_max_122_digits", fmt_batch([
        (MAX_X, [1], [20], [20]) for _ in range(MAX_T)
    ]))
    suite.add("09_max_output", "descending_huge_outputs", fmt_batch([
        (MAX_X - idx, [1], [20], [20]) for idx in range(MAX_T)
    ]))

    suite.add("10_format", "blank_lines", "\n2\n\n1 4\n2\n3\n3\n\n2 6\n1 1\n1 1\n1 1\n\n")
    suite.add("10_format", "extra_spaces", "  2  \n  1   4  \n  2 \n 3 \n 3 \n 2   6 \n 1  1 \n 1  1 \n 1  1  \n")
    suite.add("10_format", "crlf", "2\r\n1 4\r\n2\r\n3\r\n3\r\n2 6\r\n1 1\r\n1 1\r\n1 1\r\n",
              expected="24\n5\n", raw=True)

    suite.add("11_state", "repeat_max_and_min", fmt_batch([
        (MAX_X, [1], [20], [20]) if i % 2 == 0 else (1, [1], [1], [1])
        for i in range(MAX_T)
    ]))
    suite.add("11_state", "repeat_identical_25", fmt_batch([
        (654321, list(range(1, 21)), list(range(20, 0, -1)), [20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1])
        for _ in range(MAX_T)
    ]))

    suite.add("12_numeric", "exact_large_powers", fmt_batch([
        (1000000, [1], [20], [20]),
        (1000000, [2], [20], [20]),
        (1000000, [3], [20], [20]),
        (1000000, [6], [20], [20]),
        (512, [9], [17], [18]),
        (729, [6], [19], [18]),
    ]))
    suite.add("12_numeric", "huge_numerator_acc", fmt_batch([
        (MAX_X, [20] * 19 + [1], [20] * 20, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]),
        (MAX_X, [1] * 19 + [20], [1] * 20, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]),
    ]))
    suite.add("12_numeric", "overflow_64bit_output", fmt_batch([
        (MAX_X, [1], [1], [4]),
        (MAX_X, [1], [1], [5]),
        (MAX_X, [1], [1], [10]),
        (MAX_X, [1], [1], [15]),
        (MAX_X, [1], [20], [19]),
    ]))
    suite.add("12_numeric", "near_unit_output", fmt_batch([
        (1, [20] + [1] * 19, [1] * 20, [1] + [20] * 19),
        (1, [20, 1], [1, 1], [1, 20]),
        (1, [20, 20], [1, 1], [1, 2]),
    ]))

    suite.add("13_long_run", "max_t_max_n_distinct_x", fmt_batch([
        (999900 + idx, [1 + (idx + j) % 20 for j in range(MAX_N)],
         [1 + (idx * 3 + j) % 20 for j in range(MAX_N)],
         list(range(1, 21)))
        for idx in range(MAX_T)
    ]))
    suite.add("13_long_run", "max_t_prime_x_full_lcm", fmt_batch([
        (999983 - idx * 2, [20] * MAX_N, [20] * MAX_N, list(range(1, 21)))
        for idx in range(MAX_T)
    ]))

    suite.add("14_extreme", "all_max_combined", fmt_batch([
        (MAX_X - idx, [20] * MAX_N, [20] * MAX_N, list(range(1, 21)))
        for idx in range(MAX_T - 1)
    ] + [(MAX_X, [1], [20], [20])]))
    suite.add("14_extreme", "huge_x_huge_y_mixed", fmt_batch([
        (MAX_X, [1], [20], [20]) if idx % 2 == 0 else
        (MAX_X - idx, [20] * MAX_N, [20] * MAX_N, list(range(1, 21)))
        for idx in range(MAX_T)
    ]))

    suite.add("15_envelope", "no_trailing_newline", "2\n1 4\n2\n3\n3\n2 6\n1 1\n1 1\n1 1",
              expected="24\n5\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "02\n001 00004\n02\n03\n03\n02 0006\n01 01\n01 01\n01 01\n")
    suite.add("15_envelope", "tabs_and_trailing_spaces", "2\t \n1\t4 \t\n2 \n3\t\n3 \n2\t6\t\n1\t1 \n1\t1\t\n1\t1 \n")
    suite.add("15_envelope", "mixed_crlf_and_blanks", "\r\n2\r\n\r\n1 4\r\n2\r\n3\r\n3\r\n\r\n2 6\r\n1 1\r\n1 1\r\n1 1\r\n",
              expected="24\n5\n", raw=True)

    suite.skip(
        "16_recursion",
        "The problem has no recursion or graph structure; each case evaluates a flat sum of at most 20 terms.",
    )
    suite.skip(
        "17_memory",
        "Constraints cap t at 25 and n at 20, so the program uses fixed small arrays without large allocations.",
    )

    near_half_cases = []
    search_rng = random.Random(918273)
    scored = []
    for _ in range(4000):
        var_count = search_rng.randint(2, 6)
        target_x = search_rng.randint(2, 1000)
        ks = [search_rng.randint(1, 10) for _ in range(var_count)]
        coeffs = [search_rng.randint(1, 10) for _ in range(var_count)]
        ys = [search_rng.randint(1, 10) for _ in range(var_count)]
        val = exact_value(target_x, ks, coeffs, ys, 80)
        if val > Decimal("1e12"):
            continue
        dist = abs((val - int(val)) - Decimal("0.5"))
        if dist > Decimal("1e-20"):
            scored.append((dist, (target_x, ks, coeffs, ys)))
    scored.sort(key=lambda item: item[0])
    near_half_cases = [item[1] for item in scored[:10]]
    suite.add("18_precision", "closest_to_half", fmt_batch(near_half_cases))
    suite.add("18_precision", "exact_integers_large", fmt_batch([
        (1000000, [1], [20], [20]),
        (1000000, [3], [19], [18]),
        (1000000, [2], [17], [16]),
        (1024, [10], [13], [20]),
        (1024, [5], [13], [20]),
    ]))
    suite.add("18_precision", "float64_breaks", fmt_batch([
        (999983, [1], [20], [20]),
        (999979, [1], [19], [19]),
        (999961, [1], [18], [18]),
        (999959, [2], [20], [20]),
        (999953, [1, 1], [20, 19], [20, 19]),
    ]))

    suite.skip(
        "19_collision",
        "The input has no strings, arbitrary keys, or hash containers; indices lie strictly in 1 through 20.",
    )

    suite.add("20_heuristic_trap", "equal_x_wrong", fmt_batch([
        (1000, [1, 1], [1, 20], [1, 1]),
        (10000, [1, 1], [1, 20], [1, 20]),
        (50000, [1, 2, 3], [20, 5, 1], [1, 2, 3]),
    ]))
    suite.add("20_heuristic_trap", "equal_terms_wrong", fmt_batch([
        (1000, [1, 20], [1, 1], [20, 1]),
        (10000, [1, 19, 20], [20, 1, 1], [20, 1, 2]),
        (999983, [1, 20], [20, 1], [20, 1]),
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
