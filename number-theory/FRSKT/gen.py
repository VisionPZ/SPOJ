#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def trial_factor(value):
    factors = {}
    while value % 2 == 0:
        factors[2] = factors.get(2, 0) + 1
        value //= 2
    divisor = 3
    while divisor * divisor <= value:
        while value % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            value //= divisor
        divisor += 2
    if value > 1:
        factors[value] = factors.get(value, 0) + 1
    return factors


def mat_mul(left, right, modulus):
    return (
        (left[0] * right[0] + left[1] * right[2]) % modulus,
        (left[0] * right[1] + left[1] * right[3]) % modulus,
        (left[2] * right[0] + left[3] * right[2]) % modulus,
        (left[2] * right[1] + left[3] * right[3]) % modulus,
    )


def fib_matrix_pair(index_val, modulus):
    if modulus == 1:
        return 0, 0
    if index_val == 0:
        return 0, 1
    result = (1, 0, 0, 1)
    base = (1, 1, 1, 0)
    remaining = index_val
    while remaining > 0:
        if remaining & 1:
            result = mat_mul(result, base, modulus)
        base = mat_mul(base, base, modulus)
        remaining >>= 1
    return result[1], result[0]


def direct_pisano(modulus):
    prev_val, cur_val = 0, 1
    for step in range(1, 6 * modulus + 10):
        prev_val, cur_val = cur_val, (prev_val + cur_val) % modulus
        if prev_val == 0 and cur_val == 1:
            return step
    raise RuntimeError(f"period not found for {modulus}")


PRIME_PERIOD_CACHE = {2: {3: 1}, 3: {2: 3}, 5: {2: 2, 5: 1}}


def pisano_prime_factors(prime_val):
    if prime_val in PRIME_PERIOD_CACHE:
        return PRIME_PERIOD_CACHE[prime_val]
    bound = prime_val - 1 if prime_val % 5 in (1, 4) else 2 * (prime_val + 1)
    bound_factors = trial_factor(bound)
    period = bound
    for factor_prime in bound_factors:
        while period % factor_prime == 0:
            candidate = period // factor_prime
            fib_cur, fib_next = fib_matrix_pair(candidate, prime_val)
            if fib_cur == 0 and fib_next == 1:
                period = candidate
            else:
                break
    result = trial_factor(period)
    PRIME_PERIOD_CACHE[prime_val] = result
    return result


def next_pisano_factors(current_factors):
    merged = {}
    for prime_val, exp_val in current_factors.items():
        prime_period = pisano_prime_factors(prime_val)
        for factor_prime, factor_exp in prime_period.items():
            total_exp = factor_exp
            if factor_prime == prime_val and exp_val > 1:
                total_exp += exp_val - 1
            if total_exp > merged.get(factor_prime, 0):
                merged[factor_prime] = total_exp
        if prime_val not in prime_period and exp_val > 1:
            if exp_val - 1 > merged.get(prime_val, 0):
                merged[prime_val] = exp_val - 1
    return merged


def factor_product(factors):
    value = 1
    for prime_val, exp_val in factors.items():
        value *= prime_val ** exp_val
    return value


def oracle_case(step_count, start_val, modulus_val):
    if modulus_val == 1:
        return 0
    if step_count == 0:
        return start_val % modulus_val
    if start_val <= 1:
        return start_val
    if start_val == 5:
        return 5 % modulus_val
    mod_chain = [modulus_val]
    factors = trial_factor(modulus_val)
    for _ in range(step_count):
        factors = next_pisano_factors(factors)
        next_mod = factor_product(factors)
        mod_chain.append(next_mod)
        if next_mod == mod_chain[-2]:
            while len(mod_chain) <= step_count:
                mod_chain.append(next_mod)
            break
    current_val = start_val % mod_chain[step_count]
    for rev_idx in range(step_count - 1, -1, -1):
        if current_val <= 1:
            return current_val
        current_val = fib_matrix_pair(current_val, mod_chain[rev_idx])[0]
    return current_val


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(test_count):
        step_count = int(tokens[pos])
        start_val = int(tokens[pos + 1])
        modulus_val = int(tokens[pos + 2])
        pos += 3
        out_lines.append(str(oracle_case(step_count, start_val, modulus_val)))
    return "\n".join(out_lines) + "\n"


def format_cases(triples):
    lines = [str(len(triples))]
    for step_count, start_val, modulus_val in triples:
        lines.append(f"{step_count} {start_val} {modulus_val}")
    return "\n".join(lines) + "\n"


def is_prime_py(value):
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value == small:
            return True
        if value % small == 0:
            return False
    odd_part = value - 1
    two_exp = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        two_exp += 1
    for base in (2, 7, 61):
        if base >= value:
            continue
        witness = pow(base, odd_part, value)
        if witness == 1 or witness == value - 1:
            continue
        for _ in range(two_exp - 1):
            witness = (witness * witness) % value
            if witness == value - 1:
                break
        else:
            return False
    return True


def collect_primes_down(start_val, count, predicate=None):
    found = []
    candidate = start_val
    while len(found) < count and candidate >= 2:
        if is_prime_py(candidate) and (predicate is None or predicate(candidate)):
            found.append(candidate)
        candidate -= 1
    return found


def fib_direct_loop(index_val, modulus):
    if modulus == 1:
        return 0
    if index_val == 0:
        return 0
    prev_val, cur_val = 0, 1
    for _ in range(index_val - 1):
        prev_val, cur_val = cur_val, (prev_val + cur_val) % modulus
    return cur_val


def sanity_checks():
    assert oracle_case(4, 5, 1000) == 5
    assert oracle_case(3, 4, 1000) == 1
    assert oracle_case(2, 6, 1000) == 21
    assert oracle_case(2, 7, 1000) == 233
    assert oracle_case(3, 6, 1000000000) == 10946
    assert oracle_case(1, 2, 2) == 1
    assert oracle_case(1, 5, 3) == 2
    assert oracle_case(1, 1000, 1000) == 875
    assert oracle_case(1, 10**9, 10**9) == fib_matrix_pair(10**9, 10**9)[0]
    for modulus in range(2, 200):
        computed = factor_product(next_pisano_factors(trial_factor(modulus)))
        assert computed == direct_pisano(modulus), f"mismatch at {modulus}: {computed}"
    for start_val in range(0, 16):
        for modulus in range(2, 16):
            assert oracle_case(1, start_val, modulus) == fib_direct_loop(start_val, modulus)
    assert oracle_case(2, 6, 5) == fib_direct_loop(fib_direct_loop(6, 20), 5)
    assert oracle_case(2, 10, 3) == fib_direct_loop(fib_direct_loop(10, 8), 3)
    assert oracle_case(0, 10**9, 10**9) == 0
    assert oracle_case(0, 10**9 - 1, 10**9) == 10**9 - 1


def build_suite():
    sanity_checks()
    suite = Suite(
        "FRSKT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=26005,
        max_output_bytes=10000,
    )

    suite.sample("3\n4 5 1000\n3 4 1000\n2 6 1000\n")

    suite.add("02_tiny", "zero_k", format_cases([
        (0, 0, 2), (0, 1, 2), (0, 2, 2), (0, 5, 3), (0, 10, 7),
    ]))
    suite.add("02_tiny", "zero_and_one_n", format_cases([
        (1, 0, 2), (1, 1, 2), (2, 0, 5), (5, 1, 9), (100, 0, 10**9), (100, 1, 10**9),
    ]))
    suite.add("02_tiny", "small_fib_fixed", format_cases([
        (1, 2, 2), (2, 2, 2), (1, 3, 2), (2, 3, 2), (1, 4, 3), (3, 4, 3), (100, 5, 2), (100, 5, 3), (100, 5, 4), (100, 5, 7),
    ]))

    suite.add("03_boundary", "k_edges", format_cases([
        (0, 10**9, 10**9), (0, 10**9 - 1, 10**9), (0, 0, 2),
        (1, 0, 2), (1, 10**9, 2), (1, 10**9, 10**9),
        (2, 10**9, 10**9), (2, 10**9 - 1, 10**9 - 1),
        (99, 10**9, 10**9), (100, 10**9, 10**9),
        (99, 10**9 - 7, 999999937), (100, 10**9, 999999937),
    ]))
    suite.add("03_boundary", "n_and_m_edges", format_cases([
        (1, 6, 2), (2, 6, 2), (3, 6, 2), (10, 6, 10**9),
        (1, 7, 10**9), (2, 7, 10**9), (3, 7, 10**9),
        (1, 8, 10**9), (2, 8, 10**9), (1, 9, 10**9), (2, 9, 10**9),
        (100, 10**9, 2), (100, 10**9, 3), (100, 10**9, 4), (100, 10**9, 5),
        (100, 10**9 - 1, 10**9 - 1), (100, 10**9, 10**9 - 2),
    ]))
    suite.add("03_boundary", "prime_residues_mod5", format_cases([
        (k, n, m)
        for k in (1, 2, 3, 5, 10, 100)
        for n in (6, 7, 1000000000)
        for m in (7, 11, 13, 17, 19, 23, 29, 31)
    ]))

    suite.add("04_structured", "powers_of_2_3_5", format_cases([
        (k, 999999999, m)
        for k in (1, 2, 3, 4, 10, 27, 28, 100)
        for m in (2**29, 2**28, 3**18, 3**17, 5**12, 2 * 5**12, 3 * 5**12, 4 * 5**12)
    ]))
    suite.add("04_structured", "ascending_k_same_nm", format_cases([
        (k, 123456789, 1000000000) for k in range(101)
    ]))
    suite.add("04_structured", "descending_k_same_nm", format_cases([
        (k, 987654321, 999999937) for k in range(100, -1, -1)
    ]))
    suite.add("04_structured", "squarefree_and_prime_powers", format_cases([
        (k, 543210987, m)
        for k in (1, 2, 3, 5, 20, 100)
        for m in (
            2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23,
            3 * 5 * 7 * 11 * 13 * 17 * 19 * 23,
            7**10, 11**8, 13**7, 17**7, 19**6,
            31607**2, 31601**2, 997**3,
        )
    ]))

    suite.add("05_adversarial", "pisano_24x_blowup", format_cases([
        (k, n, m)
        for m in (5**12, 2 * 5**12, 3 * 5**12, 4 * 5**12, 5**11 * 17, 5**11 * 19, 5**11 * 13, 5**11 * 11)
        for k in (1, 2, 3, 4, 5, 10, 50, 100)
        for n in (10**9 - 1, 10**9)
    ]))
    suite.add("05_adversarial", "longest_chains_and_large_primes", format_cases([
        (k, 999999997, m)
        for m in (
            2**29, 2**28 * 3, 2**27 * 5, 2**27 * 7, 2**26 * 9,
            3**18, 999999893, 999999929, 999999937, 999999797,
            999999739, 999999733, 999999599, 999999587,
        )
        for k in (1, 2, 3, 15, 27, 28, 29, 100)
    ]))
    large_squares = [p * p for p in collect_primes_down(31622, 25)]
    suite.add("05_adversarial", "large_prime_squares", format_cases([
        (k, 10**9 - idx, sq)
        for idx, sq in enumerate(large_squares)
        for k in (1, 2, 3, 10, 100)
    ]))
    suite.add("05_adversarial", "index_between_mod_and_period", format_cases([
        (1, 2, 2), (1, 3, 2), (1, 4, 2), (1, 5, 3), (1, 6, 3), (1, 7, 3),
    ] + [
        (1, m, m) for m in (2, 3, 4, 5, 6, 7, 10, 12, 100, 1000, 244140625, 999999937, 10**9)
    ] + [
        (1, m + 1, m) for m in (2, 3, 4, 5, 6, 7, 10, 12, 100, 1000, 244140625, 999999937, 10**9 - 1)
    ] + [
        (2, m, m) for m in (2, 3, 4, 5, 10, 100, 1000, 244140625, 999999937, 10**9)
    ] + [
        (2, 1500, 1000), (2, 2999, 1000), (3, 3000, 1000), (2, 976562500, 244140625),
    ]))

    def make_random(rng, per_seed):
        triples = []
        for idx in range(per_seed):
            if idx < per_seed // 5:
                k = rng.randint(0, 10)
                n = rng.randint(0, 1000)
                m = rng.randint(2, 1000)
            elif idx < 2 * per_seed // 5:
                k = rng.randint(0, 100)
                n = rng.randint(0, 10**9)
                m = rng.randint(2, 10**9)
            elif idx < 3 * per_seed // 5:
                k = rng.randint(50, 100)
                n = rng.randint(10**8, 10**9)
                m = rng.choice([5**12, 2 * 5**12, 3 * 5**12, 4 * 5**12, 10**9, 2**29, 3**18])
            elif idx < 4 * per_seed // 5:
                k = rng.randint(0, 100)
                n = rng.randint(10**8, 10**9)
                m = rng.randint(9 * 10**8, 10**9)
            else:
                k = rng.randint(0, 100)
                n = rng.choice([0, 1, 2, 3, 4, 5, 6, 7, rng.randint(8, 10**9)])
                m = rng.randint(2, 10**9)
            triples.append((k, n, m))
        return format_cases(triples)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("k0_4_n0_6_m2_6", format_cases([
            (k, n, m) for k in range(5) for n in range(7) for m in range(2, 7)
        ])),
        ("k0_2_n0_12_m2_12", format_cases([
            (k, n, m) for k in range(3) for n in range(13) for m in range(2, 13)
        ])),
        ("k3_5_n0_5_m2_8", format_cases([
            (k, n, m) for k in range(3, 6) for n in range(6) for m in range(2, 9)
        ])),
    ])

    max_in_triples = [
        (100, 1000000000 - (idx % 97), 1000000000 - (idx % 131))
        for idx in range(1000)
    ]
    suite.add("08_max_input", "thousand_max_width", format_cases(max_in_triples))

    max_out_triples = [
        (0, 999999999 - idx, 1000000000)
        for idx in range(1000)
    ]
    suite.add("09_max_output", "thousand_nine_digit_k0", format_cases(max_out_triples))

    k100_max_out_triples = []
    candidate_n = 1000000000
    while len(k100_max_out_triples) < 1000:
        if oracle_case(100, candidate_n, 1000000000) >= 100000000:
            k100_max_out_triples.append((100, candidate_n, 1000000000))
        candidate_n -= 1
    suite.add("09_max_output", "thousand_nine_digit_k100", format_cases(k100_max_out_triples))

    suite.add("10_format", "blank_lines_and_spaces",
              "  3  \n\n  4   5   1000  \n\n3\t4\t1000\n   2   6    1000   \n\n", raw=False)
    suite.add("10_format", "crlf_lines",
              "3\r\n4 5 1000\r\n3 4 1000\r\n2 6 1000\r\n", raw=True)

    suite.add("11_state", "mixed_reset_blocks", format_cases([
        (100, 999999999, 5**12),
        (0, 42, 100),
        (1, 0, 2),
        (100, 999999999, 5**12),
        (1, 1, 2),
        (0, 999999999, 1000000000),
        (100, 999999999, 4 * 5**12),
        (2, 6, 1000),
        (100, 999999999, 5**12),
        (3, 4, 1000),
        (100, 999999999, 2**29),
        (4, 5, 1000),
        (100, 5, 2),
        (100, 10**9, 999999893),
        (0, 10**9, 999999893),
    ]))

    suite.add("12_numeric", "overflow_boundaries", format_cases([
        (k, n, m)
        for m in (
            244140625, 488281250, 732421875, 976562500,
            1000000000, 999999999, 999999937, 999999893,
            31607 * 31607, 31601 * 31601,
        )
        for k in (0, 1, 2, 3, 4, 5, 10, 100)
        for n in (0, 1, 5, 10**9 - 1, 10**9)
    ]))

    suite.add("13_long_run", "fixed_point_5e12_x1000", format_cases([
        (100, 1000000000 - idx, 244140625)
        for idx in range(1000)
    ]))
    distinct_primes = collect_primes_down(1000000000, 1000)
    suite.add("13_long_run", "distinct_primes_x1000", format_cases([
        (100, 999999999 - idx, prime_val)
        for idx, prime_val in enumerate(distinct_primes)
    ]))
    distinct_composites = [
        1000000000 - 2 * idx - 1 for idx in range(1000)
    ]
    suite.add("13_long_run", "distinct_odds_x1000", format_cases([
        (100, 1000000000 - idx, modulus_val)
        for idx, modulus_val in enumerate(distinct_composites)
    ]))

    extreme_triples = []
    for idx in range(1000):
        if idx < 250:
            modulus_val = (idx % 4 + 1) * 5**12
        elif idx < 750:
            modulus_val = distinct_primes[idx - 250]
        else:
            modulus_val = 1000000000 - (idx - 750)
        extreme_triples.append((100, 1000000000 - idx, modulus_val))
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_triples))

    suite.add("15_envelope", "no_trailing_newline", "3\n4 5 1000\n3 4 1000\n2 6 1000", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs_crlf",
              "0004\r\n\t0004\t0005\t001000  \r\n  \r\n0000\t0000000000\t0000000002\r\n0100 0000000006 0000001000\r\n0002 0000000006 0000001000   ",
              raw=True)

    collision_primes = collect_primes_down(999999999, 1000, lambda p: p % 256 == 17)
    suite.add("19_collision", "same_low_byte_primes", format_cases([
        (100, 1000000000 - idx, prime_val)
        for idx, prime_val in enumerate(collision_primes)
    ]))

    suite.skip(
        "16_recursion",
        "Recursion depth is bounded by K <= 100, and the solution computes the Pisano chain and Fibonacci doubling iteratively with zero recursion.",
    )
    suite.skip(
        "17_memory",
        "Constraints cap T <= 10^3 and K <= 10^2 with no array or graph input, so the algorithm holds only a 101-element modulus list and a small prime cache.",
    )
    suite.skip(
        "18_precision",
        "All inputs, Fibonacci values, Pisano periods, and modulo outputs are exact non-negative integers; the statement contains no floating-point quantities or rounding tolerances.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem computes an exact deterministic iterated Fibonacci recurrence modulo M with no optimization objective, approximation, or greedy choice.",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
