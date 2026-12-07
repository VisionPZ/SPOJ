#!/usr/bin/env python3
import math
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_THRESHOLD = 10 ** 12
MAX_TESTS = 1000
MAX_INPUT_BYTES = 14005
MAX_OUTPUT_BYTES = 14000
TABLE_LIMIT = 200000
TABLE_HEIGHT = TABLE_LIMIT + 2000
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
MILLER_RABIN_BASES = (2, 3, 5, 7, 11, 13)
LONG_GAP_START = 738832927927
LONG_GAP_END = 738832928467
CARMICHAEL_THRESHOLDS = (559, 1103, 1727, 2463, 2819, 6599, 8909)
STRONG_PSEUDOPRIME_THRESHOLDS = tuple(
    value - 2
    for value in (2047, 3277, 4033, 4681, 8321, 15841, 29341, 42799, 49141,
                  52633, 65281, 74665, 80581, 85489, 88357, 90751))


def is_prime(value):
    if value < 2:
        return False
    for prime in SMALL_PRIMES:
        if value % prime == 0:
            return value == prime
    odd_part = value - 1
    power_of_two = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        power_of_two += 1
    for base in MILLER_RABIN_BASES:
        residue = pow(base, odd_part, value)
        if residue == 1 or residue == value - 1:
            continue
        for _ in range(power_of_two - 1):
            residue = residue * residue % value
            if residue == value - 1:
                break
        else:
            return False
    return True


def smallest_prime_above(threshold):
    candidate = threshold + 2
    if candidate % 2 == 0:
        candidate += 1
    while not is_prime(candidate):
        candidate += 2
    return candidate


def smallest_prime_factors(limit):
    factors = list(range(limit + 1))
    for value in range(2, math.isqrt(limit) + 1):
        if factors[value] == value:
            for multiple in range(value * value, limit + 1, value):
                if factors[multiple] == multiple:
                    factors[multiple] = value
    return factors


def absolute_products(limit):
    factors = smallest_prime_factors(limit)
    products = [0] * (limit + 1)
    products[1] = 1
    for value in range(2, limit + 1):
        prime = factors[value]
        rest = value // prime
        if rest % prime == 0:
            products[value] = products[rest]
        else:
            products[value] = products[rest] * (prime - 1)
    return products


def brute_answers(limit, height):
    products = absolute_products(height)
    answers = [0] * (limit + 1)
    next_threshold = 0
    for value in range(1, height + 1):
        while next_threshold < products[value] and next_threshold <= limit:
            answers[next_threshold] = value
            next_threshold += 1
        if next_threshold > limit:
            break
    return answers


def prime_sieve(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0] = 0
    flags[1] = 0
    for value in range(2, math.isqrt(limit) + 1):
        if flags[value]:
            flags[value * value::value] = bytearray(
                len(flags[value * value::value]))
    return [value for value in range(2, limit + 1) if flags[value]]


def window_products(low, high):
    size = high - low + 1
    remaining = [low + index for index in range(size)]
    products = [1] * size
    for prime in prime_sieve(math.isqrt(high)):
        first = ((low + prime - 1) // prime) * prime
        for multiple in range(first, high + 1, prime):
            offset = multiple - low
            if remaining[offset] % prime == 0:
                products[offset] *= prime - 1
                while remaining[offset] % prime == 0:
                    remaining[offset] //= prime
    for offset in range(size):
        if remaining[offset] > 1:
            products[offset] *= remaining[offset] - 1
    return products


def mobius_sieve(limit):
    mobius = [1] * (limit + 1)
    prime_flags = [True] * (limit + 1)
    prime_flags[0] = prime_flags[1] = False
    for value in range(2, limit + 1):
        if prime_flags[value]:
            for multiple in range(value, limit + 1, value):
                mobius[multiple] = -mobius[multiple]
                if multiple != value:
                    prime_flags[multiple] = False
            square = value * value
            if square <= limit:
                for multiple in range(square, limit + 1, square):
                    mobius[multiple] = 0
    mobius[0] = 0
    return mobius


def distinct_primes(value):
    primes = []
    remaining = value
    divisor = 2
    while divisor * divisor <= remaining:
        if remaining % divisor == 0:
            primes.append(divisor)
            while remaining % divisor == 0:
                remaining //= divisor
        divisor += 1
    if remaining > 1:
        primes.append(remaining)
    return primes


def signed_function(value):
    product = 1
    for prime in distinct_primes(value):
        product *= 1 - prime
    return product


def divisor_sum(value, mobius):
    total = 0
    for divisor in range(1, value + 1):
        if value % divisor == 0:
            total += divisor * mobius[divisor]
    return total


mobius = mobius_sieve(3000)
assert mobius[:8] == [0, 1, -1, -1, 0, -1, 1, -1]
assert all(divisor_sum(value, mobius) == signed_function(value)
           for value in range(1, 3001))

table = brute_answers(TABLE_LIMIT, TABLE_HEIGHT)
assert table[0] == 1
assert table[1] == 3
assert table[2] == 5
assert table[10] == 13
assert table[10 ** 5] == 100003
assert all(is_prime(table[threshold]) for threshold in range(1, TABLE_LIMIT + 1))
assert all(smallest_prime_above(threshold) == table[threshold]
           for threshold in range(1, 5000))
assert all(smallest_prime_above(threshold) == table[threshold]
           for threshold in range(1, TABLE_LIMIT + 1, 13))
assert smallest_prime_above(LONG_GAP_START) == LONG_GAP_END
gap_products = window_products(LONG_GAP_START + 2, LONG_GAP_END - 1)
assert all(product <= LONG_GAP_START for product in gap_products)
assert all(smallest_prime_above(threshold) == smallest_prime_above(LONG_GAP_START)
           for threshold in range(LONG_GAP_START, LONG_GAP_END - 1))


@lru_cache(maxsize=None)
def answer(threshold):
    if threshold <= TABLE_LIMIT:
        return table[threshold]
    return smallest_prime_above(threshold)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    count = tokens[0]
    return "".join(str(answer(value)) + "\n" for value in tokens[1:1 + count])


def input_block(values):
    return str(len(values)) + "\n" + "".join(str(value) + "\n" for value in values)


def random_block(rng, per_seed):
    values = []
    for _ in range(per_seed):
        mode = rng.random()
        if mode < 0.25:
            values.append(rng.randint(0, 10 ** 6))
        elif mode < 0.5:
            values.append(rng.randint(10 ** 6, 10 ** 9))
        elif mode < 0.75:
            values.append(rng.randint(10 ** 9, MAX_THRESHOLD))
        else:
            values.append(rng.choice((0, 1, 2, MAX_THRESHOLD, MAX_THRESHOLD - 1)))
    return input_block(values)


def add_cases(class_name, items):
    for label, text in items:
        suite.add(class_name, label, text)


SAMPLE = """2
1
2
"""

suite = Suite("IOPC1204", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
assert oracle(SAMPLE) == "3\n5\n"
suite.sample(SAMPLE)

add_cases("02_tiny", [
    ("single_zero", input_block([0])),
    ("single_one", input_block([1])),
    ("single_two", input_block([2])),
    ("single_three", input_block([3])),
    ("pair_zero_one", input_block([0, 1])),
    ("zero_run", input_block([0, 0, 0])),
    ("one_run", input_block([1, 1, 1])),
    ("ascending_four", input_block([0, 1, 2, 3])),
    ("prime_edges", input_block([10, 11, 12, 13])),
    ("single_max", input_block([MAX_THRESHOLD])),
])

add_cases("03_boundary", [
    ("max_threshold_pair", input_block([MAX_THRESHOLD, MAX_THRESHOLD - 3])),
    ("max_minus_one", input_block([MAX_THRESHOLD - 1])),
    ("max_minus_two", input_block([MAX_THRESHOLD - 2])),
    ("zero_and_max", input_block([0, MAX_THRESHOLD])),
    ("one_and_max_minus_one", input_block([1, MAX_THRESHOLD - 1])),
    ("two_and_max_minus_two", input_block([2, MAX_THRESHOLD - 2])),
    ("billion_edges", input_block([10 ** 9, 10 ** 9 + 1, 10 ** 9 + 2])),
    ("million_edges", input_block([10 ** 6 - 1, 10 ** 6, 10 ** 6 + 1])),
    ("below_max_gap", input_block([MAX_THRESHOLD - 540, MAX_THRESHOLD - 539])),
    ("top_six", input_block([MAX_THRESHOLD - step for step in range(6)])),
])

add_cases("04_structured", [
    ("ascending", input_block(list(range(0, 500, 10)))),
    ("descending", input_block(list(range(490, -10, -10)))),
    ("all_equal", input_block([123456789] * 50)),
    ("alternating", input_block([0, MAX_THRESHOLD] * 25)),
    ("clustered", input_block([MAX_THRESHOLD - step for step in range(50)])),
    ("squares", input_block([value * value for value in range(1, 60)])),
    ("arithmetic", input_block([10 ** 11 + value * 999983 for value in range(40)])),
    ("powers_of_two", input_block([2 ** value for value in range(1, 41)])),
])

add_cases("05_adversarial", [
    ("zeros", input_block([0] * MAX_TESTS)),
    ("zero_max_mix", input_block([0, MAX_THRESHOLD] * (MAX_TESTS // 2))),
    ("long_gap_start", input_block([LONG_GAP_START] * 300)),
    ("long_gap_offsets",
     input_block([LONG_GAP_START + step for step in range(30)])),
    ("gap_end_edges",
     input_block([LONG_GAP_END - 2, LONG_GAP_END - 1, LONG_GAP_END])),
    ("pseudoprime_scan", input_block([3215031749] * 20)),
    ("carmichael_scan", input_block(list(CARMICHAEL_THRESHOLDS) * 10)),
    ("strong_pseudoprimes",
     input_block(list(STRONG_PSEUDOPRIME_THRESHOLDS) * 20)),
])

suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for start in range(0, 1024, 32):
        yield (f"values_{start:04d}",
               input_block(list(range(start, start + 32))))


suite.exhaustive_cases(exhaustive_blocks)

maximum_input_text = input_block([MAX_THRESHOLD] * MAX_TESTS)
assert len(maximum_input_text) == MAX_INPUT_BYTES
suite.add("08_max_input", "thousand_max_thresholds", maximum_input_text)

maximum_output_values = [MAX_THRESHOLD - (index % 4)
                         for index in range(MAX_TESTS)]
maximum_output_text = input_block(maximum_output_values)
maximum_output_answer = oracle(maximum_output_text)
assert len(maximum_output_answer) == MAX_OUTPUT_BYTES
suite.add("09_max_output", "thousand_wide_answers", maximum_output_text)

for label, text in [
    ("crlf", "2\r\n1\r\n2\r\n"),
    ("no_final_newline", "3\n5\n0\n1"),
    ("spaces", "3\n 0 \n 1 \n 2 \n"),
    ("blank_lines", "3\n\n1\n\n2\n\n0\n\n"),
    ("tabs", "2\n\t1\n\t2\n"),
    ("repeated", "3\n2\n2\n2\n"),
    ("leading_zeros", "002\n000001\n000000000002\n"),
]:
    suite.add("10_format", label, text, raw=True)

add_cases("11_state", [
    ("repeat_max", input_block([MAX_THRESHOLD] * 200)),
    ("repeat_zero", input_block([0] * 200)),
    ("mixed", input_block([0, MAX_THRESHOLD, 1, MAX_THRESHOLD - 1] * 250)),
    ("blocks", input_block(([7] * 20 + [10 ** 9] * 20) * 25)),
    ("reset_probe",
     input_block([MAX_THRESHOLD, 0, MAX_THRESHOLD - 1, 1,
                  MAX_THRESHOLD - 2, 2] * 160)),
])

add_cases("12_numeric", [
    ("max_edges",
     input_block([MAX_THRESHOLD, MAX_THRESHOLD - 1, MAX_THRESHOLD - 2,
                  MAX_THRESHOLD - 3])),
    ("pseudoprime_region",
     input_block([3215031749, 3215031750, 3215031751, 3215031752])),
    ("carmichael_list", input_block(list(CARMICHAEL_THRESHOLDS))),
    ("powers",
     input_block([2 ** 39, 2 ** 39 - 1, 2 ** 40 - 1, 2 ** 40, 10 ** 11 + 1,
                  MAX_THRESHOLD - 10 ** 6])),
    ("sign_mix",
     input_block([0, 1, 2, MAX_THRESHOLD, 999999999999])),
    ("over_32_bit",
     input_block([2 ** 32, 2 ** 32 - 1, 3 * 10 ** 9, 3 * 10 ** 9 + 1,
                  3 * 10 ** 9 + 2, 5 * 10 ** 11])),
    ("near_twelve",
     input_block([999999999989, 999999999990, 999999999991, 999999999992,
                  MAX_THRESHOLD])),
])

long_run_values = [LONG_GAP_START + (index * 7) % 300
                   for index in range(300)]
suite.add("13_long_run", "gap_sweep", input_block(long_run_values))

extreme_values = ([LONG_GAP_START] * 150 +
                  [LONG_GAP_START + 1 + index for index in range(150)])
suite.add("14_extreme", "gap_maximum_load", input_block(extreme_values))

for label, text in [
    ("crlf_no_final_newline", "2\r\n1\r\n2"),
    ("leading_zeros_max", "0002\n000000000000\n000000000001\n"),
    ("tabs_and_spaces", "1\n\t 999999999999 \t\n"),
    ("single_line_values", "3 0 1 999999999999"),
    ("blank_everywhere", "\n\n2\n\n0\n\n999999999999\n\n"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion",
           "The statement defines a divisor sum over prime factors with no "
           "recursive structure or bounded call depth to exercise.")
suite.add("17_memory", "thousand_distant_thresholds",
          input_block([MAX_THRESHOLD - index * 999983
                       for index in range(MAX_TESTS)]))
suite.skip("18_precision",
           "Every threshold and answer is an exact integer bounded by 10^12 "
           "plus a short prime gap, so no fractional value is ever formed.")
suite.skip("19_collision",
           "The algorithm keeps no hash table or associative container, so "
           "no key collision can change an answer.")

add_cases("20_heuristic_trap", [
    ("zero_needs_one", input_block([0, 0, 1, 0])),
    ("two_needs_five", input_block([2, 2, 2, 1])),
    ("prime_above_threshold_plus_one",
     input_block([10, 12, 16, 18, 22, 28])),
    ("base_two_pseudoprime", input_block([2045, 3275, 4031, 4679])),
    ("carmichael_trap", input_block([559, 1103, 1727])),
    ("gap_end_edges",
     input_block([LONG_GAP_END - 3, LONG_GAP_END - 2, LONG_GAP_END - 1])),
    ("even_candidate_start", input_block([3, 5, 7, 9, 11, 13])),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
