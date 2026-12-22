#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MODULUS = 10 ** 9
MAX_N = 10 ** 6
MAX_T = 10


def ceil_div(numerator, denominator):
    return (numerator + denominator - 1) // denominator


def exact_small_f(limit_val):
    if limit_val <= 2:
        return 1
    if limit_val <= 4:
        return 3
    if limit_val <= 6:
        return 15
    if limit_val <= 10:
        return 105
    two_exp = ceil_div(limit_val, 4)
    return (2 ** two_exp) * exact_small_f(ceil_div(limit_val, 5)) * exact_small_f(ceil_div(limit_val, 10))


def factor_counts(limit_val, memo):
    if limit_val in memo:
        return memo[limit_val]
    if limit_val <= 2:
        res = (0, 0, False)
    elif limit_val <= 4:
        res = (0, 0, False)
    elif limit_val <= 6:
        res = (0, 1, True)
    elif limit_val <= 10:
        res = (0, 1, True)
    else:
        left_v2, left_v5, _ = factor_counts(ceil_div(limit_val, 5), memo)
        right_v2, right_v5, _ = factor_counts(ceil_div(limit_val, 10), memo)
        res = (ceil_div(limit_val, 4) + left_v2 + right_v2, left_v5 + right_v5, True)
    memo[limit_val] = res
    return res


def oracle_single(limit_val):
    if limit_val <= 20:
        f_val = exact_small_f(limit_val)
        best = 0
        for mult_a in range(1, 6):
            for mult_b in range(1, 6):
                first = mult_a * f_val
                second = mult_b * f_val
                if math.gcd(first, second) == f_val:
                    cand = pow(first, second, MODULUS)
                    if cand > best:
                        best = cand
        return best
    v2, v5, at_least_nine = factor_counts(limit_val, {})
    assert at_least_nine and v2 >= 1 and v5 >= 1
    return 0


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    values = [int(tok) for tok in tokens[1:1 + test_count]]
    return "".join(f"{oracle_single(val)}\n" for val in values)


def format_case(values):
    return f"{len(values)}\n" + "".join(f"{val}\n" for val in values)


assert oracle_single(0) == 1024
assert oracle_single(2) == 1024
assert oracle_single(3) == 574586368
assert oracle_single(5) == 994140625
assert oracle_single(11) == 643787776


def main():
    suite = Suite(
        "DCEPC204",
        oracle,
        ROOT,
        min_random_seeds=36,
        level=2,
        max_input_bytes=83,
        max_output_bytes=100,
    )

    suite.sample("1\n2\n")

    suite.add("02_tiny", "n0", format_case([0]))
    suite.add("02_tiny", "n1", format_case([1]))
    suite.add("02_tiny", "n012", format_case([0, 1, 2]))
    suite.add("02_tiny", "n3", format_case([3]))
    suite.add("02_tiny", "n5", format_case([5]))

    suite.add("03_boundary", "low_transitions", format_case([2, 3, 4, 5, 6, 7, 10, 11, 12, 13]))
    suite.add("03_boundary", "mid_transitions", format_case([16, 17, 20, 21, 22, 50, 51, 100, 101, 1000000]))
    suite.add("03_boundary", "top_edges", format_case([999995, 999996, 999997, 999998, 999999, 1000000]))
    suite.add("03_boundary", "f10_f11_edge", format_case([10, 11]))
    suite.add("03_boundary", "f20_f21_edge", format_case([20, 21]))

    suite.add("04_structured", "ascending", format_case([0, 3, 5, 7, 11, 13, 17, 21, 100, 100000]))
    suite.add("04_structured", "descending", format_case([1000000, 500000, 100000, 10000, 1000, 100, 20, 11, 5, 0]))
    suite.add("04_structured", "all_equal_5", format_case([5] * 10))
    suite.add("04_structured", "all_equal_6", format_case([6] * 10))
    suite.add("04_structured", "all_equal_21", format_case([21] * 10))
    suite.add("04_structured", "alternating_5_11", format_case([5, 11, 5, 11, 5, 11, 5, 11, 5, 11]))
    suite.add("04_structured", "alternating_7_17", format_case([7, 17, 7, 17, 7, 17, 7, 17, 7, 17]))

    suite.add("05_adversarial", "powers_of_five", format_case([5, 25, 26, 125, 126, 625, 626, 3125, 15625, 78125]))
    suite.add("05_adversarial", "powers_of_ten", format_case([10, 11, 100, 101, 1000, 1001, 10000, 10001, 100000, 100001]))
    suite.add("05_adversarial", "powers_of_two", format_case([2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]))
    suite.add("05_adversarial", "cache_collision", format_case([11, 2059, 4107, 6155, 8203, 10251, 12299, 14347, 16395, 18443]))

    def make_random_block(rng, per_seed):
        count = max(1, min(MAX_T, per_seed))
        vals = []
        mode = rng.randrange(4)
        for idx in range(count):
            if mode == 0:
                vals.append(rng.randint(0, MAX_N))
            elif mode == 1:
                vals.append(rng.randint(0, 25))
            elif mode == 2:
                vals.append(rng.randint(0, 120))
            else:
                vals.append(rng.randint(0, 25) if idx % 2 == 0 else rng.randint(21, MAX_N))
        return format_case(vals)

    suite.random_cases(make_random_block, seeds=36, per_seed=MAX_T)

    suite.add("07_exhaustive", "range_0_9", format_case(list(range(0, 10))))
    suite.add("07_exhaustive", "range_10_19", format_case(list(range(10, 20))))
    suite.add("07_exhaustive", "range_20_29", format_case(list(range(20, 30))))

    suite.add("08_max_input", "ten_million", format_case([1000000] * 10))
    suite.add("08_max_input", "ten_near_million", format_case([999991, 999992, 999993, 999994, 999995, 999996, 999997, 999998, 999999, 1000000]))

    suite.add("09_max_output", "ten_fives", format_case([5, 6, 5, 6, 5, 6, 5, 6, 5, 6]))
    suite.add("09_max_output", "ten_seventeens", format_case([17, 18, 19, 20, 17, 18, 19, 20, 17, 18]))

    suite.add("10_format", "blank_lines", "3\n\n2\n\n\n5\n\n11\n")
    suite.add("10_format", "spaces_and_crlf", " 4 \r\n 3 \r\n 7 \r\n 13 \r\n 17 \r\n", raw=True)

    suite.add("11_state", "mixed_reset", format_case([1000000, 2, 1000000, 5, 1000000, 11, 1000000, 17, 1000000, 3]))
    suite.add("11_state", "repeat_nonzero", format_case([11, 13, 17, 11, 13, 17, 5, 7, 3, 2]))

    suite.add("12_numeric", "mod_edges", format_case([0, 1, 2, 3, 4, 5, 7, 11, 13, 17]))
    suite.add("12_numeric", "exact_nine_pow", format_case([18, 19, 20, 21, 22, 23, 24, 25, 100, 500000]))

    suite.add("13_long_run", "distinct_high_primes", format_case([999983, 999979, 999961, 999959, 999953, 999931, 999917, 999907, 999883, 999863]))
    suite.add("13_long_run", "distinct_divisor_chain", format_case([781250, 390625, 156250, 78125, 31250, 15625, 6250, 3125, 1250, 625]))

    suite.add("14_extreme", "combined_max", format_case([5, 6, 11, 17, 20, 21, 999997, 999998, 999999, 1000000]))

    suite.add("15_envelope", "no_trailing_nl", "3\n2\n5\n1000000", expected="1024\n994140625\n0\n", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs", "\t3\t\n  00002 \t\n\t00005\n  01000000\n", expected="1024\n994140625\n0\n", raw=True)
    suite.add("15_envelope", "crlf_blank_mixed", "\r\n2\r\n\r\n00011   \r\n\t00017\t\r\n", expected="643787776\n959548416\n", raw=True)

    suite.skip("16_recursion", "The recurrence divides N by 5 and 10 per step, capping recursion depth at 9 for N <= 10^6.")
    suite.skip("17_memory", "Constraints cap T <= 10 and N <= 10^6 with one integer per line, using constant memory only.")
    suite.skip("18_precision", "Every calculation uses exact integers with ceiling division and modulo 10^9 without floats.")
    suite.skip("19_collision", "The algorithm runs a fixed recurrence on at most 10 integers without hash containers.")

    suite.add("20_heuristic_trap", "greedy_4_5_fails", format_case([5, 6, 7, 10, 11, 12, 13, 16, 17, 20]))

    suite.write()


if __name__ == "__main__":
    main()
