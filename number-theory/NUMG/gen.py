#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_A = 10 ** 9
MAX_B = 10 ** 9
MAX_K = 5 * (10 ** 8)
MAX_T = 1000
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_A} {MAX_B} {MAX_K}\n")
MAX_OUTPUT_BYTES = MAX_T * len("999999936\n")

SIEVE_LIMIT = 31623


def build_odd_primes():
    flags = [False] * (SIEVE_LIMIT + 1)
    for factor in range(3, int(SIEVE_LIMIT ** 0.5) + 1, 2):
        if not flags[factor]:
            for multiple in range(factor * factor, SIEVE_LIMIT + 1, factor * 2):
                flags[multiple] = True
    return [val for val in range(3, SIEVE_LIMIT + 1, 2) if not flags[val]]


ODD_PRIMES = build_odd_primes()


def is_prime_odd(value):
    if value < 3 or value % 2 == 0:
        return False
    for prime in ODD_PRIMES:
        if prime * prime > value:
            break
        if value % prime == 0:
            return False
    return True


def largest_odd_primes(count, limit):
    found = []
    candidate = limit if limit % 2 == 1 else limit - 1
    while len(found) < count:
        if is_prime_odd(candidate):
            found.append(candidate)
        candidate -= 2
    return found


def brute_count(exponent_a, target_b, param_k):
    modulus = 2 * param_k + 1
    remainder = target_b % modulus
    total = 0
    for val in range(modulus):
        if pow(val, exponent_a, modulus) == remainder:
            total += 1
    return total


def factor_odd(value):
    factors = []
    remaining = value
    for prime in ODD_PRIMES:
        if prime * prime > remaining:
            break
        if remaining % prime == 0:
            exponent = 0
            while remaining % prime == 0:
                remaining //= prime
                exponent += 1
            factors.append((prime, exponent))
    if remaining > 1:
        factors.append((remaining, 1))
    return factors


def count_prime_power(prime, prime_exp, exponent_a, target_b):
    power_mod = prime ** prime_exp
    reduced_b = target_b % power_mod
    if reduced_b == 0:
        min_val = (prime_exp + exponent_a - 1) // exponent_a
        return prime ** (prime_exp - min_val)
    val_b = 0
    unit_b = reduced_b
    while unit_b % prime == 0:
        unit_b //= prime
        val_b += 1
    if val_b % exponent_a != 0:
        return 0
    val_x = val_b // exponent_a
    rem_exp = prime_exp - val_b
    reduced_mod = prime ** rem_exp
    totient = (prime ** (rem_exp - 1)) * (prime - 1)
    root_count = math.gcd(exponent_a, totient)
    if pow(unit_b, totient // root_count, reduced_mod) != 1:
        return 0
    return root_count * (prime ** (val_b - val_x))


def solve_one(exponent_a, target_b, param_k):
    modulus = 2 * param_k + 1
    if modulus <= 401:
        return brute_count(exponent_a, target_b, param_k)
    total = 1
    for prime, prime_exp in factor_odd(modulus):
        total *= count_prime_power(prime, prime_exp, exponent_a, target_b)
        if total == 0:
            return 0
    return total


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        exponent_a = int(tokens[pos])
        target_b = int(tokens[pos + 1])
        param_k = int(tokens[pos + 2])
        pos += 3
        out_lines.append(str(solve_one(exponent_a, target_b, param_k)))
    return "\n".join(out_lines) + "\n"


def format_cases(rows):
    return f"{len(rows)}\n" + "\n".join(f"{a} {b} {k}" for a, b, k in rows) + "\n"


def verify_oracle():
    assert solve_one(213, 46290770, 80175784) == 27
    assert solve_one(3, 46290770, 80175784) == 27
    assert solve_one(3333, 46290770, 80175784) == 297
    for param_k in (1, 2, 3, 4, 12, 13, 22):
        modulus = 2 * param_k + 1
        for exponent_a in (1, 2, 3, 4, 6):
            for target_b in (1, modulus, modulus + 1, 3, 9, 10):
                crt = 1
                for prime, prime_exp in factor_odd(modulus):
                    crt *= count_prime_power(prime, prime_exp, exponent_a, target_b)
                assert crt == brute_count(exponent_a, target_b, param_k)


def main():
    verify_oracle()
    suite = Suite(
        "NUMG",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = (
        "3\n"
        "213 46290770 80175784\n"
        "3 46290770 80175784\n"
        "3333 46290770 80175784\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "min_all", format_cases([(1, 1, 1)]))
    suite.add("02_tiny", "sq_mod3", format_cases([(2, 1, 1), (2, 2, 1), (2, 3, 1)]))
    suite.add("02_tiny", "small_mix", format_cases([(1, 5, 1), (3, 1, 1), (5, 2, 1)]))
    suite.add("02_tiny", "mod5_squares", format_cases([(2, 1, 2), (2, 2, 2), (2, 3, 2), (2, 4, 2), (2, 5, 2)]))
    suite.add("02_tiny", "mod9_cubes", format_cases([(3, b, 4) for b in range(1, 10)]))

    suite.add("03_boundary", "max_endpoints", format_cases([
        (MAX_A, MAX_B, MAX_K),
        (1, MAX_B, MAX_K),
        (MAX_A, 1, MAX_K),
        (1, 1, MAX_K),
        (MAX_A, 1, 1),
        (1, MAX_B, 1),
    ]))
    suite.add("03_boundary", "prime_max_phi", format_cases([
        (999999936, 1, 499999968),
        (999999935, 1, 499999968),
        (999999936, 999999937, 499999968),
        (999999936, 999999938, 499999968),
    ]))
    suite.add("03_boundary", "b_mult_of_m", format_cases([
        (1, 999999999, 499999999),
        (2, 999999999, 499999999),
        (3, 999999999, 499999999),
        (4, 999999999, 499999999),
        (MAX_A, 999999999, 499999999),
    ]))
    suite.add("03_boundary", "b_one_less_and_more", format_cases([
        (2, 999999998, 499999999),
        (2, 1000000000, 499999999),
        (3, 999999998, 499999999),
        (3, 1000000000, 499999999),
    ]))

    suite.add("04_structured", "powers_of_three", format_cases([
        (exponent_a, target_b, (3 ** power - 1) // 2)
        for power in (3, 6, 10, 14, 18)
        for exponent_a in (1, 2, 3, 4, 6, 9, 18, 1000000)
        for target_b in (1, 3, 9, 27, 3 ** power, 3 ** (power - 1))
    ]))
    suite.add("04_structured", "prime_squares_and_cubes", format_cases([
        (exponent_a, target_b, (prime ** power - 1) // 2)
        for prime, power in ((5, 12), (7, 10), (11, 8), (31607, 2), (997, 3))
        for exponent_a in (1, 2, 3, 5, 10, 100)
        for target_b in (1, prime, prime * prime, prime ** power, 2 * prime)
    ]))
    suite.add("04_structured", "many_small_primes", format_cases([
        (exponent_a, target_b, (111546435 - 1) // 2)
        for exponent_a in (1, 2, 3, 4, 6, 12, 30, 210, 1000000000)
        for target_b in (1, 3, 15, 105, 111546435, 2, 7, 19)
    ]))
    suite.add("04_structured", "composite_primorial_powers", format_cases([
        (exponent_a, target_b, (modulus - 1) // 2)
        for modulus in (334639305, 557732175)
        for exponent_a in (2, 3, 4, 6, 10, 12, 15)
        for target_b in (1, 9, 25, 45, modulus)
    ]))
    suite.add("04_structured", "carmichael_like_moduli", format_cases([
        (exponent_a, target_b, (modulus - 1) // 2)
        for modulus in (561, 1105, 1729, 2465, 2821, 6601, 8911)
        for exponent_a in (2, 3, 5, 6, 10, 12, 560, 1728)
        for target_b in (1, 2, 3, modulus)
    ]))

    top_primes = largest_odd_primes(MAX_T, MAX_K * 2 + 1)
    suite.add("05_adversarial", "thousand_large_primes", format_cases([
        (prime - 1 - (idx % 5), 1 + (idx % 13), (prime - 1) // 2)
        for idx, prime in enumerate(top_primes)
    ]))
    suite.add("05_adversarial", "non_residues_and_valuations", format_cases([
        (exponent_a, (prime ** val_b) * mult, (prime ** 5 - 1) // 2)
        for prime in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31)
        for exponent_a in (2, 3, 4, 6)
        for val_b in (1, 2, 3, 4)
        for mult in (1, 2)
    ]))
    suite.add("05_adversarial", "semiprimes_near_sqrt", format_cases([
        (exponent_a, target_b, (p1 * p2 - 1) // 2)
        for p1, p2 in ((31607, 31627), (31583, 31607), (31547, 31573), (31607, 31607))
        for exponent_a in (2, 3, 5, 6, 31606, 31626, 999999)
        for target_b in (1, 2, p1, p2, p1 * p2)
    ]))
    suite.add("05_adversarial", "high_gcd_with_phi", format_cases([
        (exponent_a, target_b, (modulus - 1) // 2)
        for modulus in (3 * 5 * 7 * 13 * 19 * 37 * 73, 3 ** 12 * 19 * 37)
        for exponent_a in (36, 72, 216, 648, 1296)
        for target_b in (1, 2, 3, 9, 27, 81, modulus)
    ]))

    def make_random_block(rng, per_seed):
        rows = []
        for idx in range(per_seed):
            bucket = idx % 5
            if bucket == 0:
                param_k = rng.randint(1, 200)
                exponent_a = rng.randint(1, 30)
                target_b = rng.randint(1, 2 * param_k + 5)
            elif bucket == 1:
                param_k = rng.randint(1, MAX_K)
                exponent_a = rng.randint(1, MAX_A)
                target_b = rng.randint(1, MAX_B)
            elif bucket == 2:
                modulus = rng.choice([3 ** 18, 5 ** 12, 7 ** 10, 11 ** 8, 13 ** 7, 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23])
                param_k = (modulus - 1) // 2
                exponent_a = rng.choice([1, 2, 3, 4, 6, 12, rng.randint(1, 1000)])
                target_b = rng.choice([1, modulus, 3 ** rng.randint(0, 6), rng.randint(1, MAX_B)])
            elif bucket == 3:
                prime = rng.choice(top_primes[:100])
                param_k = (prime - 1) // 2
                exponent_a = rng.choice([prime - 1, (prime - 1) // 2, rng.randint(1, MAX_A)])
                target_b = rng.choice([1, prime - 1, rng.randint(1, MAX_B)])
            else:
                param_k = rng.randint(1, 100000)
                exponent_a = rng.randint(1, 100000)
                target_b = rng.randint(1, MAX_B)
            rows.append((exponent_a, target_b, param_k))
        return format_cases(rows)

    suite.random_cases(make_random_block, seeds=32, per_seed=40)

    def make_exhaustive():
        rows_low = []
        for param_k in (1, 2, 3, 4):
            modulus = 2 * param_k + 1
            for exponent_a in range(1, 7):
                for target_b in range(1, modulus + 1):
                    rows_low.append((exponent_a, target_b, param_k))
        rows_mid = []
        for param_k in (7, 12, 13):
            modulus = 2 * param_k + 1
            for exponent_a in (1, 2, 3, 4, 5, 6, 9, 12):
                for target_b in range(1, modulus + 1):
                    rows_mid.append((exponent_a, target_b, param_k))
        return [("small_grid", format_cases(rows_low)), ("prime_power_grid", format_cases(rows_mid))]

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "thousand_max_width", format_cases([
        (MAX_A - idx, MAX_B - (idx * 7), MAX_K - idx)
        for idx in range(MAX_T)
    ]))

    suite.add("09_max_output", "thousand_prime_phi", format_cases([
        (prime - 1, 1, (prime - 1) // 2)
        for prime in top_primes
    ]))

    fmt_text = (
        "\n   3  \n\n"
        "  213\t\t46290770   80175784  \n"
        "\n"
        "3    46290770\t80175784\n\n"
        "   3333   46290770   80175784   \n\n"
    )
    suite.add("10_format", "blank_lines_and_tabs", fmt_text, raw=True)

    state_rows = []
    for rep in range(10):
        state_rows.extend([
            (1, 1, 1),
            (999999936, 1, 499999968),
            (2, 2, 1),
            (3, 9, 13),
            (MAX_A, MAX_B, MAX_K - rep),
        ])
    suite.add("11_state", "interleaved_repeats", format_cases(state_rows))

    suite.add("12_numeric", "overflow_and_powers", format_cases([
        (1, 1, 499999999),
        (2, 1, 499999999),
        (MAX_A, 999999936, 499999968),
        (MAX_A, 999999937, 499999968),
        (999999999, 1000000000, 500000000),
        (18, 3 ** 18, (3 ** 18 - 1) // 2),
        (17, 3 ** 17, (3 ** 18 - 1) // 2),
        (19, 3 ** 18, (3 ** 18 - 1) // 2),
        (2, 3 ** 16, (3 ** 18 - 1) // 2),
        (2, 2 * (3 ** 16), (3 ** 18 - 1) // 2),
    ]))

    suite.add("13_long_run", "thousand_coprime_composites", format_cases([
        (1 + (idx * 997) % 1000000, 1 + (idx * 100003) % MAX_B, MAX_K - (idx % 500))
        for idx in range(MAX_T)
    ]))

    suite.add("14_extreme", "max_t_large_prime_powers", format_cases([
        (
            MAX_A - (idx % 100000),
            1 if idx % 2 == 0 else MAX_B - idx,
            (top_primes[idx] - 1) // 2 if idx % 3 == 0 else MAX_K - idx,
        )
        for idx in range(MAX_T)
    ]))

    envelope_text = (
        "0003\r\n"
        "00000213\t0046290770 0080175784   \r\n"
        "00000003   0046290770\t0080175784\r\n"
        "00003333 0046290770 0080175784"
    )
    suite.add(
        "15_envelope",
        "crlf_leading_zeros_no_eof_nl",
        envelope_text,
        expected=oracle(envelope_text),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Iterative prime factorization and modular exponentiation use zero recursion; input has no tree, graph, or nested structure.",
    )
    suite.skip(
        "17_memory",
        "The odd-prime sieve stops at sqrt(10^9+1)=31623 (3400 ints), and each test case uses O(1) extra memory with no array input.",
    )
    suite.skip(
        "18_precision",
        "All values are exact integers with no floating-point arithmetic; modular products stay below 1.01e18 inside signed 64-bit integers.",
    )
    suite.skip(
        "19_collision",
        "The solver uses no hash table, map, or keyed lookup structure; it factors each odd modulus directly by trial division.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Counting solutions to X^A = B (mod 2K+1) is an exact CRT product over prime powers with no greedy step or heuristic choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}/{MAX_INPUT_BYTES}B, "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}B"
    )


if __name__ == "__main__":
    main()
