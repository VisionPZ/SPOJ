#!/usr/bin/env python3
from fractions import Fraction
import itertools
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1000000007
MAX_T = 19
MAX_N = 999999999
ORACLE_CACHE = {}


def ternary_pow2_mod(exponent):
    result = 1
    base = 2
    remaining = exponent
    while remaining > 0:
        digit = remaining % 3
        if digit == 1:
            result = (result * base) % MOD
        elif digit == 2:
            result = (result * base) % MOD
            result = (result * base) % MOD
        base = (base * base * base) % MOD
        remaining //= 3
    return result


def oracle_single(participant_count):
    cached = ORACLE_CACHE.get(participant_count)
    if cached is not None:
        return cached
    safe_seatings = ternary_pow2_mod(participant_count - 1)
    if participant_count <= 2:
        inferior_floor = 0
    else:
        exact_expectation = Fraction(2 * (participant_count - 2), 6)
        inferior_floor = exact_expectation.numerator // exact_expectation.denominator
    answer = (safe_seatings, inferior_floor)
    ORACLE_CACHE[participant_count] = answer
    return answer


def brute_force_single(participant_count):
    safe_count = 0
    total_inferior = 0
    total_perms = 0
    for seating in itertools.permutations(range(1, participant_count + 1)):
        inferior = 0
        for pos in range(1, participant_count - 1):
            if seating[pos - 1] < seating[pos] and seating[pos + 1] < seating[pos]:
                inferior += 1
        if inferior == 0:
            safe_count += 1
        total_inferior += inferior
        total_perms += 1
    exact_expectation = Fraction(total_inferior, total_perms)
    return (safe_count % MOD, exact_expectation.numerator // exact_expectation.denominator)


def binomial_sum_count(participant_count):
    return sum(math.comb(participant_count - 1, left_count) for left_count in range(participant_count)) % MOD


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0].lstrip("0") or "0")
    lines = []
    for idx in range(1, test_count + 1):
        value = int(tokens[idx].lstrip("0") or "0")
        safe_seatings, inferior_floor = oracle_single(value)
        lines.append(f"{safe_seatings} {inferior_floor}")
    return "\n".join(lines) + "\n"


def format_case(values):
    lines = [str(len(values))]
    lines.extend(str(value) for value in values)
    return "\n".join(lines) + "\n"


def main():
    assert oracle_single(1) == (1, 0)
    assert oracle_single(2) == (2, 0)
    assert oracle_single(3) == (4, 0)
    assert oracle_single(5) == (16, 1)
    assert oracle_single(MAX_N) == (pow(2, MAX_N - 1, MOD), 333333332)
    for small_n in range(1, 9):
        assert oracle_single(small_n) == brute_force_single(small_n)
    for medium_n in range(1, 31):
        assert oracle_single(medium_n)[0] == binomial_sum_count(medium_n)
        assert oracle_single(medium_n)[0] == pow(2, medium_n - 1, MOD)

    max_input_bytes = len(str(MAX_T)) + 1 + MAX_T * (len(str(MAX_N)) + 1)
    max_output_bytes = MAX_T * (len(str(MOD - 1)) + 1 + len(str((MAX_N - 2) // 3)) + 1)
    suite = Suite(
        "KINDERPC",
        oracle,
        HERE,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("2\n1\n3\n")

    suite.add("02_tiny", "pair_11", format_case([1, 1]))
    suite.add("02_tiny", "pair_12", format_case([1, 2]))
    suite.add("02_tiny", "pair_22", format_case([2, 2]))
    suite.add("02_tiny", "pair_23", format_case([2, 3]))
    suite.add("02_tiny", "triple_123", format_case([1, 2, 3]))

    suite.add("03_boundary", "t_max_low_edges", format_case(list(range(1, 20))))
    suite.add("03_boundary", "t_max_high_edges", format_case(list(range(MAX_N - 18, MAX_N + 1))))
    power_ten_vals = [
        1, 9, 10, 11, 99, 100, 101, 999, 1000, 1001,
        9999, 10000, 100000, 1000000, 10000000, 100000000, 100000001,
        MAX_N - 1, MAX_N,
    ]
    suite.add("03_boundary", "powers_of_10", format_case(power_ten_vals))
    power_two_vals = [
        (1 << 20) - 1, 1 << 20, (1 << 20) + 1,
        (1 << 24) - 1, 1 << 24, (1 << 24) + 1,
        (1 << 27) - 1, 1 << 27, (1 << 27) + 1,
        (1 << 28) - 1, 1 << 28, (1 << 28) + 1,
        (1 << 29) - 1, 1 << 29, (1 << 29) + 1,
        (1 << 29) + (1 << 28) - 1, (1 << 29) + (1 << 28),
        MAX_N - 2, MAX_N,
    ]
    suite.add("03_boundary", "powers_of_2", format_case(power_two_vals))
    mod3_edges = [
        1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
        MAX_N - 8, MAX_N - 7, MAX_N - 6, MAX_N - 5,
        MAX_N - 4, MAX_N - 3, MAX_N - 2, MAX_N - 1, MAX_N,
    ]
    suite.add("03_boundary", "expectation_mod3_edges", format_case(mod3_edges))

    suite.add("04_structured", "ascending_2_to_20", format_case(list(range(2, 21))))
    suite.add("04_structured", "descending_19_to_1", format_case(list(range(19, 0, -1))))
    suite.add("04_structured", "all_equal_min", format_case([1] * MAX_T))
    suite.add("04_structured", "all_equal_mid", format_case([123456789] * MAX_T))
    suite.add(
        "04_structured",
        "alternating_minmax",
        format_case([1 if idx % 2 == 0 else MAX_N for idx in range(MAX_T)]),
    )
    suite.add("04_structured", "multiples_of_3", format_case([3 * idx for idx in range(1, MAX_T + 1)]))
    suite.add("04_structured", "geometric_2", format_case([1 << bit for bit in range(MAX_T)]))

    dense_bits = [(1 << bit) - 1 for bit in range(11, 30)]
    suite.add("05_adversarial", "dense_bits", format_case(dense_bits))
    sparse_bits = [1 << bit for bit in range(11, 30)]
    suite.add("05_adversarial", "sparse_bits", format_case(sparse_bits))
    alternating_bits = [0x2AAAAAAA + idx * 2 for idx in range(MAX_T)]
    suite.add("05_adversarial", "alternating_bits", format_case(alternating_bits))

    def make_random_block(rng, count):
        values = []
        for idx in range(count):
            bucket = idx % 4
            if bucket == 0:
                values.append(rng.randint(1, MAX_N))
            elif bucket == 1:
                values.append(rng.randint(1, 50))
            elif bucket == 2:
                values.append(rng.randint(MAX_N - 1000000, MAX_N))
            else:
                bit = rng.randint(1, 29)
                delta = rng.randint(-3, 3)
                values.append(max(1, min(MAX_N, (1 << bit) + delta)))
        return format_case(values)

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_T)

    def make_exhaustive():
        return [(f"single_{small_n:02d}", format_case([small_n])) for small_n in range(1, 13)]

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_max_19", format_case([MAX_N] * MAX_T))

    wide_output_vals = []
    candidate = MAX_N
    while len(wide_output_vals) < MAX_T:
        safe_val, floor_val = oracle_single(candidate)
        if safe_val >= 100000000 and floor_val >= 100000000:
            wide_output_vals.append(candidate)
        candidate -= 1
    suite.add("09_max_output", "wide_9_plus_9_digits", format_case(wide_output_vals))

    suite.add("10_format", "blank_and_spaces", "\n  3  \n\n  1\n   2   \n\n5   \n\n", raw=True)

    state_block = [MAX_N, 1, 2, 3, 5, MAX_N - 1]
    suite.add("11_state", "repeated_mixed_blocks", format_case((state_block * 3) + [1]))

    numeric_vals = [
        1, 2, 3, 4, 5, 30, 31, 32, 33, 62, 63, 64,
        300000001, 300000002, 300000003,
        MAX_N - 3, MAX_N - 2, MAX_N - 1, MAX_N,
    ]
    suite.add("12_numeric", "overflow_and_div3_edges", format_case(numeric_vals))

    suite.add("13_long_run", "distinct_top_19", format_case([MAX_N - idx * 17 for idx in range(MAX_T)]))
    suite.add("13_long_run", "dense_30bit_19", format_case([((1 << 29) - 1) + idx * 131072 for idx in range(MAX_T)]))

    extreme_vals = [MAX_N, MAX_N - 1, MAX_N - 2, 1, 2, 3, 5]
    candidate = MAX_N - 500
    while len(extreme_vals) < MAX_T:
        safe_val, floor_val = oracle_single(candidate)
        if safe_val >= 100000000 and floor_val >= 100000000 and (candidate % 3 == 2):
            extreme_vals.append(candidate)
        candidate -= 1
    suite.add("14_extreme", "combined_max_19", format_case(extreme_vals))

    suite.add("15_envelope", "no_trailing_newline", "2\n1\n3", raw=True)
    suite.add("15_envelope", "crlf_lines", "3\r\n1\r\n3\r\n999999999\r\n", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs", "0003\t \r\n\t00001 \r\n00000000000003\t\r\n   \r\n000000999999999\r\n", raw=True)
    suite.add("15_envelope", "long_leading_zeros_token", "2\n" + ("0" * 5000) + "1\n" + ("0" * 5000) + str(MAX_N) + "\n", raw=True)
    suite.add("15_envelope", "huge_blank_separators", "\n\t \n  \n3\n\t\n1\n   \t  \n" + (" " * 200) + "\n5\n\n" + str(MAX_N) + "\t \n", raw=True)

    suite.skip("16_recursion", "Purely iterative binary exponentiation over a 30-bit exponent; the problem has no graph, tree, or recursive structure.")
    suite.skip("17_memory", "Constant O(1) algorithm state plus bounded I/O buffers; the statement gives only single scalar integers N with no array or graph.")
    suite.skip("18_precision", "Exact integer arithmetic for 2^(N-1) mod 1000000007 and exact integer floor (N-2)/3; no floating-point input, tolerance, or rounding chain.")
    suite.skip("19_collision", "No hash map, hash set, or key lookup is needed; each scalar query N is computed independently by arithmetic.")
    suite.skip("20_heuristic_trap", "Exact closed-form combinatorics and linearity of expectation with no optimization, greedy choice, or approximation in the statement.")

    suite.write()


if __name__ == "__main__":
    main()
