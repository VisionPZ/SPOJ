#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite


def is_prime(number):
    if number < 2:
        return False
    for prime in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if number % prime == 0:
            return number == prime
    odd_part = number - 1
    shift_count = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        shift_count += 1
    for base in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        observed = pow(base, odd_part, number)
        if observed in (1, number - 1):
            continue
        for _ in range(shift_count - 1):
            observed = observed * observed % number
            if observed == number - 1:
                break
        else:
            return False
    return True


def pollard_factor(number):
    if number % 2 == 0:
        return 2
    if number % 3 == 0:
        return 3
    constant = 1
    while True:
        tortoise = 2
        hare = 2
        divisor = 1
        while divisor == 1:
            tortoise = (tortoise * tortoise + constant) % number
            hare = (hare * hare + constant) % number
            hare = (hare * hare + constant) % number
            divisor = math.gcd(abs(tortoise - hare), number)
        if divisor != number:
            return divisor
        constant += 1


def collect_factors(number, output):
    if number <= 1:
        return
    if is_prime(number):
        output.append(number)
        return
    divisor = pollard_factor(number)
    collect_factors(divisor, output)
    collect_factors(number // divisor, output)


ORDER_CACHE = {}


def order_of_ten(reduced_divisor):
    if reduced_divisor in ORDER_CACHE:
        return ORDER_CACHE[reduced_divisor]
    modulus = 9 * reduced_divisor
    factors = []
    collect_factors(reduced_divisor, factors)
    factors.extend((3, 3))
    phi_value = modulus
    for prime in set(factors):
        phi_value = phi_value // prime * (prime - 1)
    phi_factors = []
    collect_factors(phi_value, phi_factors)
    order_value = phi_value
    for prime in set(phi_factors):
        while order_value % prime == 0 and pow(10, order_value // prime, modulus) == 1:
            order_value //= prime
    ORDER_CACHE[reduced_divisor] = order_value
    return order_value


def solve_case(max_digits, divisors):
    best_length = 1
    best_digit = 0
    for divisor in divisors:
        for digit in range(1, 10):
            shared = math.gcd(divisor, digit)
            reduced = divisor // shared
            if reduced % 2 == 0 or reduced % 5 == 0:
                continue
            if reduced == 1:
                candidate = max_digits
            else:
                period = order_of_ten(reduced)
                candidate = max_digits // period * period
            if candidate >= 1 and (candidate > best_length or
                                   (candidate == best_length and digit > best_digit)):
                best_length = candidate
                best_digit = digit
    return best_length, best_digit


def brute_case(max_digits, divisors):
    best_length = 1
    best_digit = 0
    for digit in range(1, 10):
        found = 0
        for divisor in divisors:
            remainder = 0
            for length in range(1, max_digits + 1):
                remainder = (remainder * 10 + 1) % divisor
                if digit * remainder % divisor == 0:
                    found = max(found, length)
        if found > best_length or (found == best_length and digit > best_digit):
            if found >= 1:
                best_length = found
                best_digit = digit
    return best_length, best_digit


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    lines = []
    for _ in range(case_count):
        max_digits = tokens[cursor]
        divisor_count = tokens[cursor + 1]
        cursor += 2
        divisors = tokens[cursor:cursor + divisor_count]
        cursor += divisor_count
        length, digit = solve_case(max_digits, divisors)
        lines.append(f"{length} {digit}")
    return "\n".join(lines) + "\n"


SAMPLE = """3

47 2
42
47

99 4
123
234
345
456

3 1
4700
"""
SAMPLE_OUT = """46 9
96 6
1 0
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert solve_case(47, [42, 47]) == (46, 9)
assert solve_case(99, [123, 234, 345, 456]) == (96, 6)
assert solve_case(3, [4700]) == (1, 0)
assert solve_case(1, [1]) == (1, 9)
assert solve_case(10, [2]) == (10, 8)
small_rng = random.Random(4242)
for _ in range(120):
    check_k = small_rng.randint(1, 80)
    check_divisors = [small_rng.randint(1, 500) for _ in range(small_rng.randint(1, 7))]
    assert solve_case(check_k, check_divisors) == brute_case(check_k, check_divisors)


def render(cases):
    lines = [str(len(cases))]
    for max_digits, divisors in cases:
        lines.append("")
        lines.append(f"{max_digits} {len(divisors)}")
        lines.extend(str(divisor) for divisor in divisors)
    return "\n".join(lines) + "\n"


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("KEQ", oracle, ROOT, level=2,
              max_input_bytes=1, max_output_bytes=1,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("one_digit", render([(1, [1]), (1, [2]), (1, [9]), (1, [10])])),
    ("no_positive", render([(1, [10]), (2, [10]), (3, [4700])])),
    ("small_k", render([(1, [1]), (2, [1]), (3, [1]), (4, [1]), (5, [1])])),
    ("divisor_one", render([(1, [1]), (10, [1]), (100, [1]), (1000, [1])])),
])

add_named("03_boundary", [
    ("max_k", render([(10 ** 9, [1]), (10 ** 9, [2]), (10 ** 9, [3]),
                      (10 ** 9, [10 ** 14])])),
    ("max_divisor", render([(10 ** 9, [10 ** 14]), (10 ** 9, [99999999999999]),
                            (10 ** 9, [99999999999991])])),
    ("two_and_five", render([(10 ** 9, [2]), (10 ** 9, [5]), (10 ** 9, [10]),
                             (10 ** 9, [4]), (10 ** 9, [25])])),
    ("k_edges", render([(1, [3]), (2, [3]), (3, [3]), (10 ** 9, [3])])),
])

add_named("04_structured", [
    ("repeated_divisor", render([(10 ** 9, [42]), (123456789, [42]),
                                 (999999999, [42])])),
    ("repunit_factors", render([(10 ** 9, [3]), (10 ** 9, [9]), (10 ** 9, [27]),
                                (10 ** 9, [37]), (10 ** 9, [111])])),
    ("powers", render([(10 ** 9, [2 ** power]) for power in range(1, 8)] +
                      [(10 ** 9, [3 ** power]) for power in range(1, 8)])),
    ("all_equal_divisors", render([(10 ** 9, [999983] * 7)])),
])

add_named("05_adversarial", [
    ("large_prime", render([(10 ** 9, [99999999999991])])),
    ("semiprime", render([(10 ** 9, [9999991 * 9999973])])),
    ("three_power", render([(10 ** 9, [3 ** 29])])),
    ("five_power", render([(10 ** 9, [5 ** 20])])),
    ("two_power", render([(10 ** 9, [2 ** 46])])),
    ("worst_seven", render([(10 ** 9, [9999991 * 9999973, 99999999999991,
                                       3 ** 29, 5 ** 20, 2 ** 46, 99999989,
                                       99999971])])),
    ("many_small", render([(10 ** 9, [2, 3, 5, 7, 11, 13, 17])])),
])

random_rng = random.Random(20261204)
for seed in range(32):
    block_rng = random.Random(730000 + seed * 7919)
    cases = []
    for _ in range(6):
        max_digits = block_rng.choice([1, 2, 3, 10, 1000, 10 ** 6, 10 ** 9])
        divisor_count = block_rng.randint(1, 7)
        divisors = [block_rng.randint(1, 10 ** 12) for _ in range(divisor_count)]
        cases.append((max_digits, divisors))
    suite.add("06_random", f"s{seed:02d}", render(cases), seed=seed)


def exhaustive_blocks():
    combinations = [(max_digits, [divisor])
                    for max_digits in range(1, 13)
                    for divisor in range(1, 13)]
    for start in range(0, len(combinations), 20):
        yield f"chunk{start // 20:02d}", render(combinations[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)

max_divisors = [9999991 * 9999973, 99999999999991, 3 ** 29, 5 ** 20,
                2 ** 46, 99999989, 99999971]
max_cases = [(10 ** 9, max_divisors) for _ in range(500)]
max_input_text = render(max_cases)
suite.add("08_max_input", "five_hundred_worst", max_input_text,
          expected=oracle(max_input_text))

hard_rng = random.Random(740001)
sieve_limit = 10 ** 7
sieve = bytearray(b"\x01") * (sieve_limit + 1)
sieve[0:2] = b"\x00\x00"
for value in range(2, int(sieve_limit ** 0.5) + 1):
    if sieve[value]:
        sieve[value * value:sieve_limit + 1:value] = b"\x00" * (((sieve_limit - value * value) // value) + 1)
prime_pool = [value for value in range(5 * 10 ** 6, sieve_limit) if sieve[value]]


def hard_divisors():
    chosen = []
    for _ in range(7):
        first = prime_pool[hard_rng.randrange(len(prime_pool))]
        second = prime_pool[hard_rng.randrange(len(prime_pool))]
        chosen.append(first * second)
    return chosen


long_run_cases = [(10 ** 9, hard_divisors()) for _ in range(500)]
long_run_text = render(long_run_cases)
suite.add("13_long_run", "five_hundred_hard", long_run_text, expected=oracle(long_run_text))
extreme_cases = [(10 ** 9 - 1, hard_divisors()) for _ in range(500)]
extreme_text = render(extreme_cases)
suite.add("14_extreme", "five_hundred_unique", extreme_text, expected=oracle(extreme_text))

output_divisors = [99999999999991, 3 ** 29, 5 ** 20, 2 ** 46, 99999989,
                   99999971, 99999959]
output_cases = [(10 ** 9 - index, output_divisors) for index in range(500)]
max_output_text = render(output_cases)
max_output_expected = oracle(max_output_text)
suite.add("09_max_output", "five_hundred_answers", max_output_text,
          expected=max_output_expected)

format_base = "2\n\n3 1\n4700\n\n47 2\n42\n47\n"
suite.add("10_format", "crlf", format_base.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", format_base.replace(" ", "\t"), raw=True)
suite.add("10_format", "no_blank_lines", "2\n3 1\n4700\n47 2\n42\n47\n", raw=True)
suite.add("10_format", "no_final_newline", format_base.rstrip("\n"), raw=True)
suite.add("10_format", "blank_runs", "\n\n\n2\n\n\n3 1\n\n4700\n\n47 2\n42\n47\n\n\n", raw=True)

suite.add("11_state", "repeat_case", render([(10 ** 9, [42, 47])] * 20))
suite.add("11_state", "mixed", render([(10 ** 9, [42, 47]), (1, [4700]),
                                       (10 ** 9, [3]), (100, [9])] * 5))
suite.add("11_state", "same_divisors", render([(10 ** 9 - index, [999983])
                                               for index in range(20)]))

add_named("12_numeric", [
    ("max_k_max_divisor", render([(10 ** 9, [10 ** 14]), (10 ** 9, [10 ** 14 - 1]),
                                  (10 ** 9, [10 ** 14 - 3])])),
    ("mod_edges", render([(10 ** 9, [99999999999999]), (10 ** 9, [99999999999998]),
                          (10 ** 9, [100000000000000])])),
    ("tiny_and_huge", render([(1, [10 ** 14]), (2, [10 ** 14]), (3, [10 ** 14]),
                              (10 ** 9, [10 ** 14])])),
])

suite.add("15_envelope", "leading_zeros",
          "2\n\n0000000003 0001\n0000004700\n\n0000000047 0002\n0000000042\n0000000047\n",
          raw=True)
suite.add("15_envelope", "crlf_no_newline",
          "1\r\n\r\n3 1\r\n4700", raw=True)
suite.add("15_envelope", "tabs_and_spaces",
          "1\n\t 47 \t 2 \n\t42\n 47 \t\n", raw=True)

suite.skip("16_recursion", "The only recursion is Pollard factor splitting on numbers below 10^15; its depth is bounded by the small prime count, not by an input-sized chain.")
suite.skip("17_memory", "The program keeps one factor list and one order cache; no array sized by K or by the divisor value is allocated.")
suite.skip("18_precision", "All divisibility and order computations use exact integer arithmetic; the statement has no floating-point value.")
suite.skip("19_collision", "The order cache is keyed by small integers with a general hash table, and even a collision only costs a lookup; no adversarial key set exists.")
suite.skip("20_heuristic_trap", "The answer is the exact maximum over every digit and divisor; the statement has no greedy or approximate choice.")

suite.max_input_bytes = len(max_input_text.encode("utf-8"))
suite.max_output_bytes = len(max_output_expected.encode("utf-8"))
report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
