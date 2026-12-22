#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_VALUE = 1000000
MAX_TESTS = 99999
MAX_INPUT_BYTES = 6 + MAX_TESTS * 15
MAX_OUTPUT_BYTES = MAX_TESTS * 3


def sieve_primes(limit: int) -> list[int]:
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0] = 0
    flags[1] = 0
    bound = int(limit ** 0.5)
    for factor in range(2, bound + 1):
        if flags[factor]:
            start = factor * factor
            count = (limit - start) // factor + 1
            flags[start:limit + 1:factor] = b"\x00" * count
    return [value for value, is_prime in enumerate(flags) if is_prime]


def euler_legendre(numerator: int, prime_modulus: int) -> int:
    reduced = numerator % prime_modulus
    if reduced == 0:
        return 0
    if prime_modulus == 2:
        return 1
    power_result = pow(reduced, (prime_modulus - 1) // 2, prime_modulus)
    return -1 if power_result == prime_modulus - 1 else 1


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    test_count = int(tokens[0])
    answers = []
    position = 1
    for _ in range(test_count):
        numerator = int(tokens[position])
        prime_modulus = int(tokens[position + 1])
        position += 2
        answers.append(str(euler_legendre(numerator, prime_modulus)))
    return ("\n".join(answers) + "\n") if answers else ""


def format_pairs(pairs: list[tuple[int, int]]) -> str:
    lines = [str(len(pairs))]
    lines.extend(f"{numerator} {prime_modulus}" for numerator, prime_modulus in pairs)
    return "\n".join(lines) + "\n"


def find_non_residues(prime_modulus: int, needed: int, start: int = 2) -> list[int]:
    found = []
    candidate = start
    while len(found) < needed and candidate < prime_modulus:
        if euler_legendre(candidate, prime_modulus) == -1:
            found.append(candidate)
        candidate += 1
    return found


def build_fibonacci_pairs(primes: list[int], count: int) -> list[tuple[int, int]]:
    large_primes = [prime for prime in primes if prime > 500000]
    pairs = []
    golden_num = 618033
    golden_den = 1000000
    for idx in range(count):
        prime_modulus = large_primes[len(large_primes) - 1 - (idx % len(large_primes))]
        numerator = (prime_modulus * golden_num) // golden_den
        numerator += (idx * 7) % 101 - 50
        if numerator < 1:
            numerator = 1
        elif numerator > MAX_VALUE:
            numerator = MAX_VALUE
        pairs.append((numerator, prime_modulus))
    return pairs


def verify_oracle_constants() -> None:
    assert euler_legendre(2, 7) == 1
    assert euler_legendre(5, 7) == -1
    assert euler_legendre(14, 7) == 0
    assert euler_legendre(3, 2) == 1
    assert euler_legendre(1, 2) == 1
    assert euler_legendre(2, 2) == 0
    assert euler_legendre(2, 3) == -1
    assert euler_legendre(2, 5) == -1
    assert euler_legendre(2, 17) == 1
    assert euler_legendre(999982, 999983) == -1
    assert euler_legendre(999983, 999983) == 0
    assert euler_legendre(1000000, 999983) == 1 or euler_legendre(1000000, 999983) == -1


def build_suite() -> None:
    verify_oracle_constants()
    primes = sieve_primes(MAX_VALUE)
    assert primes[0] == 2
    assert primes[-1] == 999983
    six_digit_primes = [prime for prime in primes if prime >= 100000]
    largest_primes = primes[-200:]
    suite = Suite(
        "LEGRENDS",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("4\n2 7\n5 7\n14 7\n3 2\n")

    tiny_cases = [
        ("t0", "0\n"),
        ("a1_p2", "1\n1 2\n"),
        ("a2_p2", "1\n2 2\n"),
        ("a3_p2", "1\n3 2\n"),
        ("a1_p3", "1\n1 3\n"),
        ("a2_p3", "1\n2 3\n"),
        ("a3_p3", "1\n3 3\n"),
        ("a4_p3", "1\n4 3\n"),
    ]
    for label, text in tiny_cases:
        suite.add("02_tiny", label, text)

    boundary_small = []
    for prime_modulus in primes[:12]:
        for numerator in (1, 2, prime_modulus - 1, prime_modulus, prime_modulus + 1, 2 * prime_modulus):
            if 1 <= numerator <= MAX_VALUE:
                boundary_small.append((numerator, prime_modulus))
    suite.add("03_boundary", "small_primes", format_pairs(boundary_small))

    boundary_large = []
    for prime_modulus in largest_primes[-12:]:
        for numerator in (1, 2, 3, 4, prime_modulus - 2, prime_modulus - 1, prime_modulus, prime_modulus + 1, MAX_VALUE):
            if 1 <= numerator <= MAX_VALUE:
                boundary_large.append((numerator, prime_modulus))
    suite.add("03_boundary", "large_primes", format_pairs(boundary_large))

    mod8_pairs = []
    for target_mod in (1, 3, 5, 7):
        matched = [prime for prime in primes[1:] if prime % 8 == target_mod][:10]
        matched.extend([prime for prime in largest_primes if prime % 8 == target_mod][-5:])
        for prime_modulus in matched:
            for numerator in (2, 4, 8, 16, prime_modulus - 1, prime_modulus - 2):
                if 1 <= numerator <= MAX_VALUE:
                    mod8_pairs.append((numerator, prime_modulus))
    suite.add("03_boundary", "mod8_classes", format_pairs(mod8_pairs))

    suite.add("04_structured", "residues_101_asc", format_pairs([(val, 101) for val in range(1, 101)]))
    suite.add("04_structured", "residues_101_desc", format_pairs([(val, 101) for val in range(100, 0, -1)]))
    suite.add("04_structured", "all_equal", format_pairs([(5, 7)] * 250))
    suite.add("04_structured", "p2_alternating", format_pairs([(val, 2) for val in range(1, 501)]))
    suite.add("04_structured", "powers_of_two", format_pairs([
        (1 << shift, prime_modulus)
        for prime_modulus in (3, 5, 7, 11, 13, 17, 19, 23, 999959, 999961, 999979, 999983)
        for shift in range(20)
        if (1 << shift) <= MAX_VALUE
    ]))
    suite.add("04_structured", "perfect_squares", format_pairs([
        (root * root, primes[(root * 13) % len(primes)])
        for root in range(1, 1001)
    ]))

    suite.add("05_adversarial", "fib_ratio", format_pairs(build_fibonacci_pairs(primes, 5000)))
    suite.add("05_adversarial", "all_divisible", format_pairs([
        (prime_modulus * ((MAX_VALUE // prime_modulus) or 1), prime_modulus)
        for prime_modulus in six_digit_primes[:5000]
    ]))
    suite.add("05_adversarial", "max_a_p2", format_pairs([(MAX_VALUE, 2)] * 2000))
    suite.add("05_adversarial", "odd_p2_ramp", format_pairs([(val, 2) for val in range(1, MAX_TESTS + 1)]))

    def make_random_block(rng, per_seed: int) -> str:
        pairs = []
        for idx in range(per_seed):
            mode = idx % 5
            if mode == 0:
                prime_modulus = primes[rng.randrange(len(primes))]
                numerator = rng.randint(1, MAX_VALUE)
            elif mode == 1:
                prime_modulus = primes[rng.randrange(30)]
                numerator = rng.randint(1, 200)
            elif mode == 2:
                prime_modulus = 2
                numerator = rng.randint(1, MAX_VALUE)
            elif mode == 3:
                prime_modulus = primes[rng.randrange(len(primes))]
                max_mult = MAX_VALUE // prime_modulus
                numerator = prime_modulus * rng.randint(1, max_mult)
            else:
                prime_modulus = primes[rng.randrange(len(primes))]
                root = rng.randint(1, 1000)
                numerator = root * root
            pairs.append((numerator, prime_modulus))
        return format_pairs(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    small_primes = primes[:11]
    suite.add(
        "07_exhaustive",
        "a1_20_first_11_primes",
        format_pairs([(val, prime_modulus) for prime_modulus in small_primes for val in range(1, 21)]),
    )
    suite.add("07_exhaustive", "all_mod_37", format_pairs([(val, 37) for val in range(1, 38)]))
    suite.add("07_exhaustive", "all_mod_43", format_pairs([(val, 43) for val in range(1, 44)]))

    max_input_pairs = [(MAX_VALUE, largest_primes[-(idx % 100) - 1]) for idx in range(MAX_TESTS)]
    suite.add("08_max_input", "max_bytes", format_pairs(max_input_pairs))

    non_residues_999983 = find_non_residues(999983, 64)
    max_output_pairs = [(non_residues_999983[idx % len(non_residues_999983)], 999983) for idx in range(MAX_TESTS)]
    suite.add("09_max_output", "all_minus_one", format_pairs(max_output_pairs))

    suite.add("10_format", "blank_lines", "4\n\n2 7\n\n5 7\n\n14 7\n\n3 2\n\n")
    suite.add("10_format", "leading_trailing_spaces", "  4  \n   2   7   \n  5    7 \n 14  7  \n  3 2 \n")
    suite.add("10_format", "extra_gaps", "5\n  1    2\n\t2\t\t3  \n  1000000   999983\n\n  999982\t999983\n  14\t7\n")
    suite.add("10_format", "crlf_lines", "4\r\n2 7\r\n5 7\r\n14 7\r\n3 2\r\n", expected="1\n-1\n0\n1\n", raw=True)

    repeated_block = [(2, 7), (5, 7), (14, 7), (3, 2), (1, 999983), (999982, 999983), (2, 3), (2, 5), (2, 17)]
    suite.add("11_state", "repeated_blocks", format_pairs(repeated_block * 200))
    sign_flip_pairs = []
    for idx in range(500):
        sign_flip_pairs.append((2, 3))
        sign_flip_pairs.append((2, 5))
        sign_flip_pairs.append((2, 7))
        sign_flip_pairs.append((2, 17))
        sign_flip_pairs.append((3, 2))
        sign_flip_pairs.append((6, 3))
    suite.add("11_state", "sign_flip_transitions", format_pairs(sign_flip_pairs))

    suite.add("12_numeric", "max_primes_window", format_pairs([
        (val, prime_modulus)
        for prime_modulus in largest_primes[-8:]
        for val in range(MAX_VALUE - 20, MAX_VALUE + 1)
    ]))
    suite.add("12_numeric", "half_modulus_edges", format_pairs([
        (prime_modulus // 2 + delta, prime_modulus)
        for prime_modulus in largest_primes[-40:]
        for delta in (-2, -1, 0, 1, 2)
    ]))
    suite.add("12_numeric", "large_multiples", format_pairs([
        (prime_modulus * (MAX_VALUE // prime_modulus), prime_modulus)
        for prime_modulus in primes[100:2500]
    ]))

    suite.add("13_long_run", "worst_reciprocity_99999", format_pairs(build_fibonacci_pairs(primes, MAX_TESTS)))

    extreme_pairs = []
    extreme_primes = largest_primes[-25:]
    extreme_non_res = {prime: find_non_residues(prime, 1, start=prime - 500)[0] for prime in extreme_primes}
    for idx in range(MAX_TESTS):
        prime_modulus = extreme_primes[idx % len(extreme_primes)]
        extreme_pairs.append((extreme_non_res[prime_modulus], prime_modulus))
    suite.add("14_extreme", "combined_max_nonres", format_pairs(extreme_pairs))

    suite.add("15_envelope", "no_trailing_newline", "4\n2 7\n5 7\n14 7\n3 2", expected="1\n-1\n0\n1\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "0004\n000002 000007\n005 007\n0000014 0007\n00003 00002\n")
    suite.add("15_envelope", "tabs_only", "4\n2\t7\n5\t7\n14\t7\n3\t2\n")
    suite.add("15_envelope", "crlf_no_eof_nl", "3\r\n2 7\r\n5 7\r\n3 2", expected="1\n-1\n1\n", raw=True)
    suite.add("15_envelope", "single_line_stream", "4 2 7 5 7 14 7 3 2\n")
    suite.add("15_envelope", "blank_only_separators", "  \n4\n   \n2 7\n\t\n5 7\n  \n14 7\n \n3 2\n  \n")

    memory_pairs = [
        (MAX_VALUE - (idx % 900000), six_digit_primes[-(idx % len(six_digit_primes)) - 1])
        for idx in range(MAX_TESTS)
    ]
    suite.add("17_memory", "full_buffer_99999", format_pairs(memory_pairs))

    suite.skip(
        "16_recursion",
        "The statement specifies independent integer pairs (a, p) with 1 <= a, p <= 1000000 and no graph, tree, or recursive structure; both Legendre symbol algorithms use flat loops.",
    )
    suite.skip(
        "18_precision",
        "The statement defines integer inputs (a, p) and exact integer Legendre symbol outputs in {-1, 0, 1} with no floating-point arithmetic, rounding, or tolerance.",
    )
    suite.skip(
        "19_collision",
        "The problem answers independent (a, p) queries directly using modular arithmetic and uses no hash table, dictionary, or key-lookup container that can collide.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The Legendre symbol (a/p) is a unique exact mathematical function with no optimization objective, approximation, or greedy heuristic choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, {report['random_seed_count']} random seeds, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    build_suite()
