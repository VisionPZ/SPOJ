#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 100
MAX_N = 10**18
MAX_P = 100000
MAX_INPUT_BYTES = 4 + MAX_T * (19 + 1 + 18 + 1 + 5 + 1)
MAX_OUTPUT_BYTES = MAX_T * 6

SAMPLE_INPUT = """8
2 1 2
2 1 5
5 3 13
5 2 3
6 5 11
7 6 3
6 5 7
6 5 5
"""


def sieve_primes(limit):
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0] = 0
    flags[1] = 0
    step = 2
    while step * step <= limit:
        if flags[step]:
            flags[step * step : limit + 1 : step] = bytearray(
                (limit - step * step) // step + 1
            )
        step += 1
    return [value for value in range(2, limit + 1) if flags[value]]


ALL_PRIMES = sieve_primes(MAX_P)
TOP_PRIMES = ALL_PRIMES[-MAX_T:]
LARGE_PRIME = ALL_PRIMES[-1]
assert LARGE_PRIME == 99991
assert len(TOP_PRIMES) == MAX_T


def extended_gcd(first, second):
    old_r, rem = first, second
    old_s, cur_s = 1, 0
    while rem != 0:
        quot = old_r // rem
        old_r, rem = rem, old_r - quot * rem
        old_s, cur_s = cur_s, old_s - quot * cur_s
    return old_s


def oracle_digit_binom(top_digit, choose_digit, prime):
    if choose_digit > top_digit:
        return 0
    if choose_digit == 0 or choose_digit == top_digit:
        return 1
    if top_digit <= 400:
        return math.comb(top_digit, choose_digit) % prime
    numerator = 1
    denominator = 1
    count = min(choose_digit, top_digit - choose_digit)
    for offset in range(1, count + 1):
        numerator = (numerator * (top_digit - offset + 1)) % prime
        denominator = (denominator * offset) % prime
    inverse = extended_gcd(denominator, prime) % prime
    return (numerator * inverse) % prime


def oracle_single_case(word_count, drop_count, prime):
    if word_count <= 200:
        total = 0
        for length in range(drop_count, word_count + 1):
            total += math.comb(length, length - drop_count)
        return total % prime
    top_value = word_count + 1
    choose_value = drop_count + 1
    result = 1
    while top_value > 0 or choose_value > 0:
        top_digit = top_value % prime
        choose_digit = choose_value % prime
        if choose_digit > top_digit:
            return 0
        result = (result * oracle_digit_binom(top_digit, choose_digit, prime)) % prime
        if result == 0:
            return 0
        top_value //= prime
        choose_value //= prime
    return result


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    answers = []
    cursor = 1
    for _ in range(case_count):
        word_count = int(tokens[cursor])
        drop_count = int(tokens[cursor + 1])
        prime = int(tokens[cursor + 2])
        cursor += 3
        answers.append(str(oracle_single_case(word_count, drop_count, prime)))
    return "\n".join(answers) + "\n"


def format_cases(triples, line_ending="\n", sep=" ", blank_between=False):
    lines = [f"{len(triples)}"]
    for word_count, drop_count, prime in triples:
        lines.append(f"{word_count}{sep}{drop_count}{sep}{prime}")
        if blank_between:
            lines.append("")
    return line_ending.join(lines) + line_ending


def craft_all_high_digits(prime, max_n):
    top_limit = max_n + 1
    digit_limit = prime - 1
    digits = []
    value = top_limit
    while value > 0:
        digits.append(value % prime)
        value //= prime
    top_digits = list(digits)
    top_digits[-1] -= 1
    if top_digits[-1] == 0:
        top_digits.pop()
    for index in range(len(top_digits) - 1):
        top_digits[index] = digit_limit
    choose_digits = [digit // 2 for digit in top_digits]
    top_val = 0
    choose_val = 0
    for index in range(len(top_digits) - 1, -1, -1):
        top_val = top_val * prime + top_digits[index]
        choose_val = choose_val * prime + choose_digits[index]
    word_count = top_val - 1
    drop_count = choose_val - 1
    if drop_count <= 0:
        drop_count = 1
    if drop_count >= word_count:
        drop_count = word_count - 1
    return word_count, drop_count


def assert_oracle_constants():
    assert oracle(SAMPLE_INPUT) == "1\n3\n2\n2\n7\n2\n0\n2\n"
    assert oracle_single_case(2, 1, 5) == math.comb(3, 2) % 5
    assert oracle_single_case(10, 4, 97) == sum(
        math.comb(length, length - 4) for length in range(4, 11)
    ) % 97
    assert oracle_single_case(10**18, 10**18 - 1, 99991) == (10**18 + 1) % 99991
    assert oracle_single_case(99990, 1, 99991) == 0


def build_suite():
    assert_oracle_constants()
    suite = Suite(
        "AJOB",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_p2", format_cases([(2, 1, 2)]))
    suite.add("02_tiny", "n2_p3", format_cases([(2, 1, 3)]))
    suite.add("02_tiny", "n3_all", format_cases([(3, 1, 2), (3, 2, 2), (3, 1, 5), (3, 2, 5)]))
    suite.add("02_tiny", "n4_small", format_cases([(4, 1, 2), (4, 2, 3), (4, 3, 5), (4, 3, 7)]))

    suite.add(
        "03_boundary",
        "max_n_edges",
        format_cases([
            (MAX_N, 1, 2),
            (MAX_N, 1, LARGE_PRIME),
            (MAX_N, MAX_N - 1, 2),
            (MAX_N, MAX_N - 1, LARGE_PRIME),
            (MAX_N, MAX_N // 2, 2),
            (MAX_N, MAX_N // 2, LARGE_PRIME),
            (MAX_N - 1, 1, LARGE_PRIME),
            (MAX_N - 1, MAX_N - 2, LARGE_PRIME),
        ]),
    )
    suite.add(
        "03_boundary",
        "around_prime",
        format_cases([
            (LARGE_PRIME - 2, 1, LARGE_PRIME),
            (LARGE_PRIME - 1, 1, LARGE_PRIME),
            (LARGE_PRIME, 1, LARGE_PRIME),
            (LARGE_PRIME + 1, 1, LARGE_PRIME),
            (LARGE_PRIME - 1, LARGE_PRIME - 2, LARGE_PRIME),
            (LARGE_PRIME, LARGE_PRIME - 1, LARGE_PRIME),
            (LARGE_PRIME + 1, LARGE_PRIME, LARGE_PRIME),
            (LARGE_PRIME, LARGE_PRIME // 2, LARGE_PRIME),
            (LARGE_PRIME * 2 - 1, LARGE_PRIME - 1, LARGE_PRIME),
            (LARGE_PRIME * 2, LARGE_PRIME, LARGE_PRIME),
        ]),
    )
    suite.add(
        "03_boundary",
        "powers_of_primes",
        format_cases([
            (2**59 - 1, 2**58 - 1, 2),
            (2**59, 2**58, 2),
            (3**37 - 1, 3**36, 3),
            (3**37, 3**36, 3),
            (5**25 - 1, 5**24, 5),
            (10**18, 10**9, 99991),
            (10**18, 10**12, 99989),
            (LARGE_PRIME**3 - 1, LARGE_PRIME**2, LARGE_PRIME),
            (LARGE_PRIME**3, LARGE_PRIME**2, LARGE_PRIME),
            (LARGE_PRIME**3 + 1, LARGE_PRIME**2 + 1, LARGE_PRIME),
        ]),
    )
    suite.add(
        "03_boundary",
        "zero_binom_digits",
        format_cases([
            (100, 99, 101),
            (100, 1, 101),
            (101, 50, 101),
            (201, 101, 101),
            (99991 * 5 - 1, 99991 * 2, 99991),
            (99991 * 5, 99991 * 2 + 1, 99991),
            (99991 * 5 + 10, 99991 * 2 + 12, 99991),
            (99991**2 - 1, 99991 - 1, 99991),
        ]),
    )

    suite.add(
        "04_structured",
        "all_k_1",
        format_cases([(10**15 + idx * 7919, 1, TOP_PRIMES[idx]) for idx in range(MAX_T)]),
    )
    suite.add(
        "04_structured",
        "all_k_n_minus_1",
        format_cases([(10**17 + idx * 10007, 10**17 + idx * 10007 - 1, TOP_PRIMES[idx]) for idx in range(MAX_T)]),
    )
    suite.add(
        "04_structured",
        "same_large_prime",
        format_cases([(10**16 + idx * 99991 + 50000, 5 * 10**15 + idx * 49991, LARGE_PRIME) for idx in range(MAX_T)]),
    )
    suite.add(
        "04_structured",
        "all_prime_2",
        format_cases([(MAX_N - idx, (MAX_N - idx) // 2 + (idx % 3), 2) for idx in range(MAX_T)]),
    )

    bit_heavy_primes = sorted(ALL_PRIMES[-2000:], key=lambda prime: (bin(prime - 2).count("1"), prime), reverse=True)[:MAX_T]
    suite.add(
        "05_adversarial",
        "distinct_top_primes_mid_k",
        format_cases([craft_all_high_digits(prime, MAX_N) + (prime,) for prime in TOP_PRIMES]),
    )
    suite.add(
        "05_adversarial",
        "bit_heavy_primes",
        format_cases([craft_all_high_digits(prime, MAX_N) + (prime,) for prime in bit_heavy_primes]),
    )
    suite.add(
        "05_adversarial",
        "lucas_last_digit_zero",
        format_cases([
            (TOP_PRIMES[idx] * (TOP_PRIMES[idx] - 1) - 1, TOP_PRIMES[idx] * (TOP_PRIMES[idx] // 2), TOP_PRIMES[idx])
            for idx in range(MAX_T)
        ]),
    )

    def make_random_block(rng, per_seed):
        count = min(per_seed, MAX_T)
        triples = []
        for idx in range(count):
            mode = idx % 5
            if mode == 0:
                prime = rng.choice(ALL_PRIMES[:10])
                word_count = rng.randint(2, 200)
                drop_count = rng.randint(1, word_count - 1)
            elif mode == 1:
                prime = rng.choice(ALL_PRIMES)
                word_count = rng.randint(2, MAX_N)
                drop_count = rng.randint(1, word_count - 1)
            elif mode == 2:
                prime = rng.choice(TOP_PRIMES)
                word_count = rng.randint(MAX_N // 2, MAX_N)
                drop_count = rng.randint(word_count // 4, (3 * word_count) // 4)
            elif mode == 3:
                prime = rng.choice(ALL_PRIMES[:100])
                word_count = rng.randint(2, 10**12)
                drop_count = rng.choice([1, 2, word_count - 1, word_count - 2, word_count // 2])
            else:
                prime = rng.choice(TOP_PRIMES[:10])
                word_count = rng.randint(prime, prime * prime * 2)
                drop_count = rng.randint(1, word_count - 1)
            drop_count = max(1, min(word_count - 1, drop_count))
            triples.append((word_count, drop_count, prime))
        return format_cases(triples)

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_T)

    for prime in (2, 3, 5, 7, 11, 13):
        triples = [
            (word_count, drop_count, prime)
            for word_count in range(2, 7)
            for drop_count in range(1, word_count)
        ]
        suite.add("07_exhaustive", f"n2_6_p{prime}", format_cases(triples))
    for prime in (2, 3, 5):
        triples = [
            (word_count, drop_count, prime)
            for word_count in range(7, 9)
            for drop_count in range(1, word_count)
        ]
        suite.add("07_exhaustive", f"n7_8_p{prime}", format_cases(triples))

    max_input_triples = [(MAX_N, MAX_N - 1 - idx, TOP_PRIMES[idx]) for idx in range(MAX_T)]
    max_input_text = format_cases(max_input_triples)
    assert len(max_input_text.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "max_width_100", max_input_text)
    max_input_mid = [(MAX_N, 5 * 10**17 + idx * 1234567, TOP_PRIMES[idx]) for idx in range(MAX_T)]
    suite.add("08_max_input", "max_width_mid_k", format_cases(max_input_mid))

    max_output_triples = [(LARGE_PRIME - 2 - idx, LARGE_PRIME - 3 - idx, LARGE_PRIME) for idx in range(MAX_T)]
    max_output_text = format_cases(max_output_triples)
    suite.add("09_max_output", "all_5_digits", max_output_text)
    assert len(oracle(max_output_text).encode("utf-8")) == MAX_OUTPUT_BYTES
    max_output_distinct = [
        (TOP_PRIMES[idx] - 2, TOP_PRIMES[idx] - 3, TOP_PRIMES[idx]) for idx in range(MAX_T)
    ]
    suite.add("09_max_output", "all_5_digits_distinct_p", format_cases(max_output_distinct))

    suite.add("10_format", "blank_lines", format_cases([(2, 1, 2), (5, 3, 13), (10**18, 10**18 - 1, 99991)], blank_between=True))
    suite.add("10_format", "crlf", format_cases([(5, 2, 3), (6, 5, 11), (10**18, 1, 99991)], line_ending="\r\n"), expected=oracle(format_cases([(5, 2, 3), (6, 5, 11), (10**18, 1, 99991)])), raw=True)
    suite.add("10_format", "extra_spaces", "  4  \n  2   1   5  \n\n  7   6   3  \n   6   5   7   \n  1000000000000000000   1   99991  \n")

    alternating = []
    for idx in range(MAX_T):
        prime = LARGE_PRIME if idx % 2 == 0 else (2 if idx % 4 == 1 else ALL_PRIMES[-2])
        word_count = MAX_N - (idx // 3)
        drop_count = 10000 + idx * 1000 if idx % 3 == 0 else word_count // 2
        alternating.append((word_count, drop_count, prime))
    suite.add("11_state", "alternating_primes", format_cases(alternating))
    repeated = [(123456789012345678, 98765432109876543, 99991), (5, 3, 13)] * 50
    suite.add("11_state", "repeated_pairs", format_cases(repeated))

    suite.add(
        "12_numeric",
        "int32_and_int64_edges",
        format_cases([
            (2**31 - 1, 1, 99991),
            (2**31, 2**30, 99991),
            (2**32 - 1, 2**31 - 1, 99989),
            (2**32, 2**31, 99971),
            (2**53 - 1, 2**52, 99961),
            (2**53, 2**52 - 1, 99929),
            (10**18 - 1, 5 * 10**17, 99991),
            (10**18, 5 * 10**17 - 1, 99991),
            (10**18, 10**18 - 1, 99991),
            (10**18, 1, 99991),
            (99990, 49995, 99991),
            (99989, 49994, 99991),
        ]),
    )
    suite.add(
        "12_numeric",
        "prime_square_overflow_guard",
        format_cases([
            (TOP_PRIMES[idx] * 99999 + 99990, TOP_PRIMES[idx] * 49999 + 49995, TOP_PRIMES[idx])
            for idx in range(MAX_T)
        ]),
    )

    long_run_a = [craft_all_high_digits(ALL_PRIMES[-1 - idx], MAX_N) + (ALL_PRIMES[-1 - idx],) for idx in range(MAX_T)]
    long_run_b = [craft_all_high_digits(ALL_PRIMES[-101 - idx], MAX_N) + (ALL_PRIMES[-101 - idx],) for idx in range(MAX_T)]
    suite.add("13_long_run", "distinct_primes_block_a", format_cases(long_run_a))
    suite.add("13_long_run", "distinct_primes_block_b", format_cases(long_run_b))

    extreme_triples = [(MAX_N, 5 * 10**17 + idx * 99991, TOP_PRIMES[idx]) for idx in range(MAX_T)]
    suite.add("14_extreme", "max_n_mid_k_top_primes", format_cases(extreme_triples))
    extreme_rev = [(MAX_N, 4 * 10**17 + idx * 100003, TOP_PRIMES[MAX_T - 1 - idx]) for idx in range(MAX_T)]
    suite.add("14_extreme", "max_n_rev_top_primes", format_cases(extreme_rev))

    no_nl_body = format_cases([(2, 1, 2), (6, 5, 11), (MAX_N, MAX_N - 1, LARGE_PRIME)]).rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", no_nl_body, expected=oracle(no_nl_body), raw=True)
    suite.add("15_envelope", "leading_zeros", "0003\n000002 00001 00005\n000005 00003 00013\n001000000000000000000 000000000000000001 099991\n")
    tabs_body = "3\t\r\n5\t2\t3   \r\n\t\r\n6\t5\t7\t \r\n\r\n7\t6\t3\r\n"
    suite.add("15_envelope", "tabs_crlf_blanks", tabs_body, expected=oracle(tabs_body), raw=True)
    suite.add("15_envelope", "single_huge_token_lines", format_cases([(MAX_N, MAX_N - 1, LARGE_PRIME)], sep="\t"))

    suite.skip(
        "16_recursion",
        "Purely iterative Lucas theorem and factorial prefix loop; the problem has no graph, tree, or recursive state.",
    )
    suite.add(
        "17_memory",
        "full_factorial_table_99991",
        format_cases([
            (LARGE_PRIME * 2 - 2 - idx, LARGE_PRIME // 2 + idx, LARGE_PRIME) for idx in range(MAX_T)
        ]),
    )
    suite.skip(
        "18_precision",
        "Exact integer combinatorics modulo a prime p; the statement has no floating-point values, ratios, or rounding.",
    )
    suite.skip(
        "19_collision",
        "Uses a flat array indexed directly by residue modulo p; the statement requires no hash table or dynamic key set.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Exact closed-form binomial sum modulo prime p; the statement has no greedy choice, optimization, or approximation.",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
