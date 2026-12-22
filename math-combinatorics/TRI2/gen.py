#!/usr/bin/env python3
from math import gcd, isqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 5000000
MOD = 1000000007
MAX_CASES = 50000


def build_small_primes(limit):
    sieve = [True] * (limit + 1)
    primes = []
    for candidate in range(2, limit + 1):
        if sieve[candidate]:
            primes.append(candidate)
            for multiple in range(candidate * candidate, limit + 1, candidate):
                sieve[multiple] = False
    return primes


SMALL_PRIMES = build_small_primes(isqrt(MAX_N) + 1)
ANSWER_CACHE = {}


def total_triangles(perimeter):
    shifted = perimeter + (perimeter & 1) * 3
    return (shifted * shifted + 24) // 48


def factorize(value):
    factors = []
    rem = value
    for prime in SMALL_PRIMES:
        if prime * prime > rem:
            break
        if rem % prime == 0:
            exponent = 0
            while rem % prime == 0:
                rem //= prime
                exponent += 1
            factors.append((prime, exponent))
    if rem > 1:
        factors.append((rem, 1))
    return factors


def solve_one(value):
    cached = ANSWER_CACHE.get(value)
    if cached is not None:
        return cached
    factors = factorize(value)
    divisors = [1]
    for prime, exponent in factors:
        current_count = len(divisors)
        power = 1
        for _ in range(exponent):
            power *= prime
            for idx in range(current_count):
                divisors.append(divisors[idx] * power)
    primitive = {d: total_triangles(d) for d in divisors}
    for prime, _ in factors:
        for d in sorted(divisors, reverse=True):
            if d % prime == 0:
                primitive[d] -= primitive[d // prime]
    total = 0
    for d in divisors:
        count = primitive[d] % MOD
        if count:
            total = (total + count * pow(2, value // d - 1, MOD)) % MOD
    ANSWER_CACHE[value] = total
    return total


def oracle(text):
    tokens = text.split()
    lines = []
    for idx, token in enumerate(tokens, 1):
        lines.append(f"Case {idx}: {solve_one(int(token))}")
    return ("\n".join(lines) + "\n") if lines else ""


def brute_one(value):
    primitive_counts = {}
    for side_a in range(1, value // 3 + 1):
        for side_b in range(side_a, (value - side_a) // 2 + 1):
            for side_c in range(side_b, side_a + side_b):
                perimeter = side_a + side_b + side_c
                if perimeter > value:
                    break
                if value % perimeter == 0 and gcd(gcd(side_a, side_b), side_c) == 1:
                    primitive_counts[perimeter] = primitive_counts.get(perimeter, 0) + 1
    total = 0
    for perimeter, count in primitive_counts.items():
        total = (total + count * pow(2, value // perimeter - 1, MOD)) % MOD
    return total


def run_oracle_checks():
    for value in range(1, 61):
        assert solve_one(value) == brute_one(value), f"mismatch at n={value}"
    sample_expected = [
        (1, 0), (2, 0), (3, 1), (4, 0), (5, 1), (6, 2), (8, 1), (9, 6),
        (10, 3), (11, 4), (12, 10), (15, 25), (19, 10), (20, 16),
        (100, 525236), (1000, 523080925),
    ]
    for value, expected in sample_expected:
        assert solve_one(value) == expected, f"sample mismatch at n={value}"


def fmt(values):
    return "\n".join(str(v) for v in values) + "\n"


def main():
    run_oracle_checks()
    suite = Suite(
        "TRI2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_CASES * 8,
        max_output_bytes=1000000,
    )

    sample_vals = [1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 15, 19, 20, 100, 1000]
    suite.sample(fmt(sample_vals))

    suite.add("02_tiny", "n1", "1\n")
    suite.add("02_tiny", "n2", "2\n")
    suite.add("02_tiny", "n3", "3\n")
    suite.add("02_tiny", "n4", "4\n")
    suite.add("02_tiny", "n5", "5\n")
    suite.add("02_tiny", "n6", "6\n")
    suite.add("02_tiny", "n7", "7\n")
    suite.add("02_tiny", "first_ten", fmt(range(1, 11)))

    suite.add("03_boundary", "max", f"{MAX_N}\n")
    suite.add("03_boundary", "max_minus_1", f"{MAX_N - 1}\n")
    suite.add("03_boundary", "half_edges", fmt([MAX_N // 2 - 1, MAX_N // 2, MAX_N // 2 + 1]))
    suite.add("03_boundary", "third_edges", fmt([MAX_N // 3 - 1, MAX_N // 3, MAX_N // 3 + 1]))
    suite.add("03_boundary", "low_and_high", fmt([1, 2, 3, 4, 5, MAX_N - 3, MAX_N - 2, MAX_N - 1, MAX_N]))

    suite.add("04_structured", "sorted_small", fmt(range(1, 201)))
    suite.add("04_structured", "reverse_small", fmt(range(200, 0, -1)))
    suite.add("04_structured", "all_equal_max", fmt([MAX_N] * 100))
    suite.add("04_structured", "alternating_min_max", fmt([1 if i % 2 == 0 else MAX_N for i in range(200)]))
    suite.add("04_structured", "powers_of_two", fmt([1 << e for e in range(23)]))
    suite.add("04_structured", "multiples_of_12", fmt([12 * k for k in range(1, 201)]))
    suite.add("04_structured", "primes_under_300", fmt([p for p in SMALL_PRIMES if p < 300]))
    suite.add("04_structured", "odd_near_max", fmt([MAX_N - 1 - 2 * k for k in range(100)]))
    suite.add("04_structured", "even_near_max", fmt([MAX_N - 2 * k for k in range(100)]))

    highly_composite = [
        360360, 720720, 1081080, 1441440, 1801800, 2162160, 2522520,
        2882880, 3243240, 3603600, 3963960, 4324320, 4684680, 4804800, 4989600,
    ]
    suite.add("05_adversarial", "highly_composite", fmt(highly_composite))
    suite.add("05_adversarial", "large_primes", fmt([4999999, 4999981, 4999969, 4999963, 4999949, 4999937]))
    suite.add("05_adversarial", "max_divisors_repeat", fmt([4989600, 4324320] * 100))
    suite.add("05_adversarial", "smooth_2357", fmt([2**a * 3**b * 5 * 7 for a in range(1, 10) for b in range(1, 6) if 2**a * 3**b * 35 <= MAX_N]))

    def make_random_block(rng, count):
        mode = rng.randrange(4)
        vals = []
        if mode == 0:
            for _ in range(count):
                vals.append(rng.randint(1, MAX_N))
        elif mode == 1:
            for _ in range(count):
                vals.append(rng.randint(1, 2000))
        elif mode == 2:
            for _ in range(count):
                vals.append(rng.randint(MAX_N - 50000, MAX_N))
        else:
            for _ in range(count):
                step = rng.choice([1, 2, 3, 6, 12, 30, 60, 210])
                vals.append(rng.randint(1, MAX_N // step) * step)
        return fmt(vals)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        return [
            ("all_1_to_60", fmt(range(1, 61))),
            ("slice_1_to_20", fmt(range(1, 21))),
            ("slice_21_to_40", fmt(range(21, 41))),
            ("slice_41_to_60", fmt(range(41, 61))),
        ]

    suite.exhaustive_cases(make_exhaustive)

    max_in_vals = [MAX_N - (i % 100) for i in range(MAX_CASES)]
    suite.add("08_max_input", "fifty_k_seven_digit", fmt(max_in_vals))

    max_out_pool = [4989600, 4999999, 4324320, 5000000, 4804800, 4684680, 4999998, 4999992]
    max_out_vals = [max_out_pool[i % len(max_out_pool)] for i in range(MAX_CASES)]
    suite.add("09_max_output", "fifty_k_long_lines", fmt(max_out_vals))

    suite.add("10_format", "blank_lines", "\n1\n\n9\n\n\n12\n\n1000\n\n", raw=True)
    suite.add("10_format", "spaces_and_multi", "  3   6  \n 9\t12\n   5000000  \n", raw=True)
    suite.add("10_format", "crlf_lines", "1\r\n9\r\n15\r\n100\r\n1000\r\n", raw=True)

    state_block = [3, 6, 9, 12, 15, 100, 1000, 4989600, 5000000, 1, 2, 4]
    suite.add("11_state", "repeated_blocks", fmt(state_block * 20))
    suite.add("11_state", "mixed_reset", fmt([5000000, 1, 4989600, 2, 4324320, 4, 3, 4999999] * 25))

    prime_powers = [
        2**22, 3**14, 5**9, 7**7, 11**6, 13**6, 17**5, 19**5, 23**4, 29**4,
        31**4, 37**4, 41**4, 43**4, 47**4, 2237**2,
    ]
    suite.add("12_numeric", "prime_powers", fmt([v for v in prime_powers if v <= MAX_N]))
    suite.add("12_numeric", "mod_wrap_edges", fmt([MAX_N - k for k in range(25)]))

    long_run_pool = [4989600, 4324320, 4804800, 4684680, 4999999, 5000000]
    suite.add("13_long_run", "fifty_k_heavy", fmt([long_run_pool[i % len(long_run_pool)] for i in range(MAX_CASES)]))

    extreme_vals = [MAX_N if i % 2 == 0 else 4989600 for i in range(MAX_CASES)]
    suite.add("14_extreme", "max_n_and_max_div", fmt(extreme_vals))

    env_no_nl = "9\n12\n5000000"
    suite.add("15_envelope", "no_trailing_nl", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_zeros = "0000001\n0000009\n0000012\n0005000000\n"
    suite.add("15_envelope", "leading_zeros", env_zeros, expected=oracle(env_zeros), raw=True)
    env_tabs_crlf = "\t 3 \t\r\n\r\n  00009  \r\n\t5000000"
    suite.add("15_envelope", "tabs_crlf_no_nl", env_tabs_crlf, expected=oracle(env_tabs_crlf), raw=True)

    suite.skip(
        "16_recursion",
        "The problem has no graph, tree, or recursive structure; input lines are independent integers from 1 to 5000000.",
    )

    mem_vals = [MAX_N, MAX_N - 1, 1, 2, 3, 2500000, 4989600, 4194304, 4782969]
    suite.add("17_memory", "full_table_touch", fmt(mem_vals))

    suite.skip(
        "18_precision",
        "All counts and intermediate terms are exact integers modulo 1000000007 with no floating-point arithmetic required.",
    )
    suite.skip(
        "19_collision",
        "Answers are indexed directly in a dense array from 1 to 5000000 with no hash table or dictionary lookup.",
    )

    trap_vals = [6, 9, 12, 15, 18, 24, 27, 30, 36, 45, 48, 60, 72, 90, 120, 360]
    suite.add("20_heuristic_trap", "non_primitive_overcount", fmt(trap_vals))

    suite.write()


if __name__ == "__main__":
    main()
