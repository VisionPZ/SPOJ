#!/usr/bin/env python3
import itertools
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
    71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
    151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229,
    233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313,
    317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409,
    419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499,
    503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601,
    607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691,
    701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797, 809,
    811, 821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887, 907,
    911, 919, 929, 937, 941, 947, 953, 967, 971, 977, 983, 991, 997,
)


def is_prime(value):
    if value < 2:
        return False
    for prime in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % prime == 0:
            return value == prime
    remainder = value - 1
    shift = 0
    while remainder % 2 == 0:
        shift += 1
        remainder //= 2
    for base in (2, 3, 5, 7):
        witness = pow(base, remainder, value)
        if witness == 1 or witness == value - 1:
            continue
        for _ in range(shift - 1):
            witness = witness * witness % value
            if witness == value - 1:
                break
        else:
            return False
    return True


def pollard_factor(value):
    if value % 2 == 0:
        return 2
    while True:
        constant = random.randrange(1, value - 1)
        first = random.randrange(0, value - 1)
        second = first
        divisor = 1
        while divisor == 1:
            first = (first * first + constant) % value
            second = (second * second + constant) % value
            second = (second * second + constant) % value
            divisor = math.gcd(abs(first - second), value)
        if divisor != value:
            return divisor


def factorization(value):
    factors = {}
    if value < 2:
        return factors
    for prime in SMALL_PRIMES:
        if prime * prime > value:
            break
        while value % prime == 0:
            factors[prime] = factors.get(prime, 0) + 1
            value //= prime
    if value > 1:
        if is_prime(value):
            factors[value] = factors.get(value, 0) + 1
        else:
            left = pollard_factor(value)
            right = value // left
            for prime, exponent in factorization(left).items():
                factors[prime] = factors.get(prime, 0) + exponent
            for prime, exponent in factorization(right).items():
                factors[prime] = factors.get(prime, 0) + exponent
    return factors


FACTOR_CACHE = {}


def divisor_data(value):
    cached = FACTOR_CACHE.get(value)
    if cached is not None:
        return cached
    if value == 0:
        answer = (0, 0)
    else:
        count = 1
        total = 1
        for prime, exponent in factorization(value).items():
            count *= exponent + 1
            total *= (prime ** (exponent + 1) - 1) // (prime - 1)
        answer = (count, total)
    FACTOR_CACHE[value] = answer
    return answer


def oracle(text):
    numbers = [int(token) for token in text.split()]
    answers = []
    cursor = 0
    while cursor < len(numbers):
        digit_count = numbers[cursor]
        cursor += 1
        digits = numbers[cursor:cursor + digit_count]
        cursor += digit_count
        best_count = (-1, 0)
        best_sum = (-1, 0)
        for arrangement in set(itertools.permutations(digits)):
            assembled = 0
            for digit in arrangement:
                assembled = assembled * 10 + digit
            count, total = divisor_data(assembled)
            if (count, -assembled) > (best_count[0], -best_count[1]):
                best_count = (count, assembled)
            if (total, -assembled) > (best_sum[0], -best_sum[1]):
                best_sum = (total, assembled)
        answers.append(f"{best_count[1]} {best_sum[1]}")
    return "\n".join(answers) + "\n"


SAMPLE = "1\n5\n"
SAMPLE_OUT = "5 5\n"

assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3\n1 1 0\n") == "110 110\n"
assert oracle("2\n3 4\n") == "34 34\n"
assert oracle("3\n4 8 2\n") == "248 824\n"
assert oracle("4\n1 3 5 7\n") == "7315 7315\n"
assert oracle("5\n1 2 3 4 5\n") == "43512 51324\n"
assert oracle("6\n2 2 3 3 4 4\n") == "432432 432432\n"
assert oracle("7\n1 2 3 4 5 6 7\n") == "3124576 7516432\n"


def case_text(digits):
    return str(len(digits)) + "\n" + " ".join(str(value) for value in digits) + "\n"


def build_random_case(rng):
    length = rng.randint(4, 9)
    return case_text([rng.randrange(10) for _ in range(length)])


def build_exhaustive():
    cases = []
    for length in range(2, 4):
        for combination in itertools.combinations_with_replacement(range(10), length):
            digits = list(combination)
            cases.append((f"d{length}_" + "".join(map(str, digits)),
                          case_text(digits)))
    return cases


def build():
    suite = Suite("ADADIGIT", oracle, ROOT, level=2,
                  max_input_bytes=20, max_output_bytes=20)
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_zero", case_text([0]))
    suite.add("02_tiny", "single_one", case_text([1]))
    suite.add("02_tiny", "single_nine", case_text([9]))
    suite.add("02_tiny", "single_seven", case_text([7]))

    suite.add("03_boundary", "all_nines", case_text([9] * 9))
    suite.add("03_boundary", "all_zeros", case_text([0] * 9))
    suite.add("03_boundary", "zero_with_digits", case_text([0, 0, 0, 1, 2, 3, 4, 5, 6]))

    suite.add("04_structured", "sorted", case_text([0, 1, 2, 3, 4, 5, 6, 7, 8]))
    suite.add("04_structured", "reverse", case_text([9, 8, 7, 6, 5, 4, 3, 2, 1]))
    suite.add("04_structured", "all_equal", case_text([7] * 9))
    suite.add("04_structured", "alternating", case_text([1, 9, 1, 9, 1, 9, 1, 9, 1]))
    suite.add("04_structured", "duplicates", case_text([2, 2, 3, 3, 4, 4, 5, 5, 6]))

    suite.add("05_adversarial", "all_permutations", case_text([1, 2, 3, 4, 5, 6, 7, 8, 9]))

    suite.random_cases(lambda rng, count: build_random_case(rng), seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "nine_digits", case_text([9, 9, 8, 8, 7, 7, 6, 5, 4]))
    suite.add("09_max_output", "nine_with_zero", case_text([9, 8, 7, 6, 5, 4, 3, 2, 0]))

    suite.add("10_format", "crlf_tabs", "3\r\n1\t2\t3\r\n")
    suite.add("10_format", "blank_separators", "\n\n1\n\n7\n\n")

    suite.add("11_state", "duplicate_blocks", case_text([1, 1, 1, 1, 2, 2, 2, 2, 3]))
    suite.add("11_state", "palindrome", case_text([9, 8, 7, 6, 5, 6, 7, 8, 9]))
    suite.add("11_state", "repeated_digits", case_text([1, 2, 3, 1, 2, 3, 1, 2, 3]))

    suite.add("12_numeric", "maximum_value", case_text([9] * 8 + [8]))
    suite.add("12_numeric", "zero_heavy", case_text([0, 0, 0, 0, 9, 9, 9, 9, 9]))

    suite.add("13_long_run", "full_permutation_set", case_text([1, 2, 3, 4, 5, 6, 7, 8, 0]))
    suite.add("14_extreme", "combined_maxima", case_text([9, 9, 9, 9, 9, 9, 9, 9, 0]))

    suite.add("15_envelope", "no_trailing_newline", "1\n4", raw=True)
    suite.add("15_envelope", "tabs_crlf", "\t1\r\n\r\n9\r\n")

    suite.skip("16_recursion", "the input is one flat digit list and the solution scans permutations iteratively")
    suite.add("17_memory", "maximum_permutation_table", case_text([8, 7, 6, 5, 4, 3, 2, 1, 0]))
    suite.skip("18_precision", "digits, divisor counts and divisor sums are integers with no floating-point value")
    suite.add("19_collision", "all_equal_digits", case_text([3] * 9))
    suite.skip("20_heuristic_trap", "the statement requires every permutation to be scored, so no greedy choice exists")

    report = suite.write()
    print(f"ADADIGIT suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()
