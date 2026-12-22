#!/usr/bin/env python3
from functools import lru_cache
from math import gcd
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD_TWO = 512
PHI_TWO = 256
MOD_FIVE = 1953125
PHI_FIVE = 1562500
MOD_ALL = 1000000000
INV_MOD_TWO_MOD_FIVE = pow(MOD_TWO, -1, MOD_FIVE)


def is_odd_prime(number):
    if number < 3 or number % 2 == 0:
        return False
    divisor = 3
    while divisor * divisor <= number:
        if number % divisor == 0:
            return False
        divisor += 2
    return True


def legendre_five(number):
    power = 5
    total = 0
    while power <= number:
        total += number // power
        power *= 5
    return total


def odd_prime_product(limit_value):
    if limit_value <= 2:
        return 1
    product = 1
    for candidate in range(3, limit_value + 1, 2):
        if is_odd_prime(candidate):
            product *= candidate
    return product


@lru_cache(maxsize=None)
def exact_small_f(number):
    if number <= 10:
        return odd_prime_product(number)
    exponent = legendre_five(number) % 25 + 1
    return (4 ** exponent) * exact_small_f(number // 5) * exact_small_f(number // 10)


@lru_cache(maxsize=None)
def crt_state(number):
    if number <= 10:
        base_value = odd_prime_product(number)
        five_count = 1 if number >= 5 else 0
        return (
            0,
            five_count,
            base_value % MOD_TWO,
            base_value % PHI_TWO,
            base_value % MOD_FIVE,
            base_value % PHI_FIVE,
            base_value >= 9,
        )
    exponent = legendre_five(number) % 25 + 1
    left = crt_state(number // 5)
    right = crt_state(number // 10)
    two_count = 2 * exponent + left[0] + right[0]
    five_count = left[1] + right[1]
    mod_two = (pow(4, exponent, MOD_TWO) * left[2] * right[2]) % MOD_TWO
    phi_two = (pow(4, exponent, PHI_TWO) * left[3] * right[3]) % PHI_TWO
    mod_five = (pow(4, exponent, MOD_FIVE) * left[4] * right[4]) % MOD_FIVE
    phi_five = (pow(4, exponent, PHI_FIVE) * left[5] * right[5]) % PHI_FIVE
    return (two_count, five_count, mod_two, phi_two, mod_five, phi_five, True)


def power_mod_two_nine(mult_a, mult_b, state):
    two_count, _, mod_two, phi_two, _, _, is_large = state
    if mult_a % 2 == 0 or two_count > 0:
        if is_large:
            return 0
        value = exact_small_f(0)
        return value
    base_val = (mult_a * mod_two) % MOD_TWO
    exp_val = (mult_b * phi_two) % PHI_TWO
    return pow(base_val, exp_val, MOD_TWO)


def power_mod_five_nine(mult_a, mult_b, state):
    _, five_count, _, _, mod_five, phi_five, is_large = state
    if mult_a % 5 == 0 or five_count > 0:
        if is_large:
            return 0
        return 0
    base_val = (mult_a * mod_five) % MOD_FIVE
    exp_val = (mult_b * phi_five) % PHI_FIVE
    return pow(base_val, exp_val, MOD_FIVE)


def oracle_single(number):
    if number <= 125:
        factor = exact_small_f(number)
        best = -1
        for mult_a in range(1, 6):
            for mult_b in range(1, 6):
                if gcd(mult_a * factor, mult_b * factor) == factor:
                    value = pow(mult_a * factor, mult_b * factor, MOD_ALL)
                    if value > best:
                        best = value
        return best
    state = crt_state(number)
    best = -1
    for mult_a in range(1, 6):
        for mult_b in range(1, 6):
            if gcd(mult_a, mult_b) != 1:
                continue
            rem_two = power_mod_two_nine(mult_a, mult_b, state)
            rem_five = power_mod_five_nine(mult_a, mult_b, state)
            adjust = ((rem_five - rem_two) * INV_MOD_TWO_MOD_FIVE) % MOD_FIVE
            combined = rem_two + MOD_TWO * adjust
            if combined > best:
                best = combined
    return best


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    test_count = int(tokens[0])
    numbers = [int(tokens[index + 1]) for index in range(min(test_count, len(tokens) - 1))]
    lines = [str(oracle_single(number)) for number in numbers]
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(numbers):
    return f"{len(numbers)}\n" + "\n".join(str(number) for number in numbers) + "\n"


def check_oracle_guards():
    assert exact_small_f(0) == 1
    assert exact_small_f(2) == 1
    assert exact_small_f(5) == 15
    assert exact_small_f(7) == 105
    assert exact_small_f(11) == 64
    assert exact_small_f(25) == 245760
    assert oracle("1\n2\n") == "1024\n"
    assert oracle("1\n11\n") == "990306816\n"
    assert oracle("1\n25\n") == "0\n"
    assert oracle("1\n124\n") == "956614656\n"
    assert oracle("1\n125\n") == "0\n"


def make_random_block(rng, per_seed):
    candidates = []
    for index in range(per_seed):
        if index < 80:
            candidates.append(rng.randint(0, 140))
        elif index < 140:
            candidates.append(rng.randint(100, 1000))
        else:
            candidates.append(rng.randint(0, 1000000))
    chosen = rng.sample(candidates, 10)
    return format_case(chosen)


def build_exhaustive():
    cases = []
    values = list(range(0, 127))
    chunk_index = 0
    for start in range(0, len(values), 10):
        chunk = values[start:start + 10]
        cases.append((f"e{chunk_index:02d}", format_case(chunk)))
        chunk_index += 1
    return cases


def main():
    check_oracle_guards()
    max_input_bytes = len(format_case([1000000] * 10).encode("utf-8"))
    max_output_bytes = len("990306816\n" * 10)
    suite = Suite(
        "DCEPC604",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )
    suite.sample("1\n2\n")

    suite.add("02_tiny", "zero", format_case([0]))
    suite.add("02_tiny", "one", format_case([1]))
    suite.add("02_tiny", "three", format_case([3]))
    suite.add("02_tiny", "five", format_case([5]))
    suite.add("02_tiny", "ten", format_case([10]))
    suite.add("02_tiny", "eleven", format_case([11]))

    suite.add("03_boundary", "low_transitions", format_case([0, 2, 3, 4, 5, 6, 7, 10, 11, 14]))
    suite.add("03_boundary", "mid_transitions", format_case([15, 19, 20, 24, 25, 109, 110, 114, 115, 119]))
    suite.add("03_boundary", "high_transitions", format_case([120, 124, 125, 126, 549, 550, 624, 625, 999999, 1000000]))

    suite.add("04_structured", "ascending_even", format_case([0, 2, 4, 6, 8, 10, 12, 14, 16, 18]))
    suite.add("04_structured", "descending_mid", format_case(list(range(24, 14, -1))))
    suite.add("04_structured", "all_equal_fifteen", format_case([15] * 10))
    suite.add("04_structured", "alternating_nz_z", format_case([11, 25, 15, 50, 20, 100, 110, 125, 124, 1000000]))
    suite.add("04_structured", "powers_of_five", format_case([1, 5, 25, 125, 625, 3125, 15625, 78125, 390625, 1000000]))

    suite.add("05_adversarial", "no_five_part1", format_case([0, 1, 2, 3, 4, 11, 12, 13, 14, 15]))
    suite.add("05_adversarial", "no_five_part2", format_case([16, 17, 18, 19, 20, 21, 22, 23, 24, 110]))
    suite.add("05_adversarial", "no_five_part3", format_case([111, 112, 113, 114, 115, 116, 117, 118, 119, 120]))
    suite.add("05_adversarial", "no_five_part4", format_case([121, 122, 123, 124, 5, 6, 7, 8, 9, 10]))
    suite.add("05_adversarial", "cycle_extremes", format_case([120, 124, 125, 129, 130, 134, 135, 1000, 999995, 1000000]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "ten_million", format_case([1000000] * 10))
    suite.add("08_max_input", "top_ten", format_case([1000000 - offset for offset in range(10)]))

    suite.add("09_max_output", "ten_eleven", format_case([11] * 10))
    suite.add("09_max_output", "distinct_nine_digits", format_case([3, 5, 7, 11, 15, 20, 110, 115, 120, 124]))

    suite.add("10_format", "blank_lines", "4\n\n2\n\n11\n\n110\n\n1000000\n")
    suite.add("10_format", "extra_spaces", "  5  \n   3   \n\t15\t\n  124  \n   125 \n  0  \n")

    suite.add("11_state", "mixed_reset", format_case([124, 1000000, 11, 125, 20, 25, 115, 0, 5, 110]))
    suite.add("11_state", "repeated_cycles", format_case([11, 11, 124, 124, 125, 125, 2, 2, 1000000, 1000000]))

    suite.add("12_numeric", "large_valid_f", format_case([110, 114, 115, 119, 120, 124, 125, 1000, 100000, 1000000]))
    suite.add("12_numeric", "fact_cycle_edges", format_case([100, 105, 110, 115, 120, 124, 125, 150, 200, 1000000]))

    suite.add("13_long_run", "max_mix", format_case([1000000, 999999, 999995, 999985, 999950, 876543, 500000, 124, 120, 115]))
    suite.add("13_long_run", "ten_max_nonzero", format_case([124] * 10))

    suite.add("14_extreme", "combined_max", format_case([1000000, 999999, 124, 120, 115, 110, 24, 19, 14, 11]))

    suite.add("15_envelope", "no_trailing_nl", "3\n2\n11\n124", expected="1024\n990306816\n956614656\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "00004\n0000002\n0000011\n0000110\n01000000\n")
    suite.add("15_envelope", "crlf_tabs", "3\r\n\t15\t\r\n  120  \r\n1000000\r\n", expected="942270976\n956614656\n0\n", raw=True)
    suite.add("15_envelope", "blank_only_sep", "2\n   \n\t\n5\n  \t \n1000000\n")

    suite.add("16_recursion", "deepest_chain", format_case([1000000, 999999, 976562, 781250, 500000, 390625, 195312, 125000, 124999, 125]))

    suite.skip("17_memory", "F(n) recursion uses O(log n) depth and O(1) memory; no table or dynamic array grows with N <= 10^6 or T <= 10.")
    suite.skip("18_precision", "All quantities (Fac, Fact, F(n), gcd, and a^b mod 10^9) are exact integers; the statement contains no floating-point values or rounding.")
    suite.skip("19_collision", "The algorithm uses no hash map, hash set, or key-bucketed container; each of the T <= 10 queries runs direct arithmetic.")

    suite.add("20_heuristic_trap", "non_four_five_best", format_case([5, 7, 11, 15, 20, 25, 110, 115, 120, 124]))

    suite.write()


if __name__ == "__main__":
    main()
