#!/usr/bin/env python3
from collections import Counter
from itertools import combinations_with_replacement
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_CLUB_SIZE = 2000000
MAX_CLUBS = 200000
MAX_INPUT_BYTES = 1600007
MAX_OUTPUT_BYTES = 13


def build_spf(limit):
    spf = list(range(limit + 1))
    i = 2
    while i * i <= limit:
        if spf[i] == i:
            step = i * i
            for j in range(step, limit + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf


SPF = build_spf(MAX_CLUB_SIZE)


def oracle_values(sizes):
    freq = Counter(sizes)
    divisor_counts = {}
    for value, count in freq.items():
        divisors = [1]
        remaining = value
        while remaining > 1:
            prime = SPF[remaining]
            exponent = 0
            while remaining % prime == 0:
                remaining //= prime
                exponent += 1
            current_len = len(divisors)
            power = 1
            for _ in range(exponent):
                power *= prime
                for idx in range(current_len):
                    divisors.append(divisors[idx] * power)
        for divisor in divisors:
            divisor_counts[divisor] = divisor_counts.get(divisor, 0) + count
    best = 0
    for divisor, count in divisor_counts.items():
        if count >= 2:
            finalists = divisor * count
            if finalists > best:
                best = finalists
    return best


def oracle(text):
    tokens = text.split()
    club_count = int(tokens[0])
    sizes = [int(tokens[idx + 1]) for idx in range(club_count)]
    return f"{oracle_values(sizes)}\n"


def format_case(sizes, sep=" "):
    return f"{len(sizes)}\n{sep.join(str(value) for value in sizes)}\n"


def brute_values(sizes):
    best = 0
    max_val = max(sizes)
    for team_size in range(1, max_val + 1):
        matching = sum(1 for value in sizes if value % team_size == 0)
        if matching >= 2:
            finalists = team_size * matching
            if finalists > best:
                best = finalists
    return best


def verify_oracle():
    assert oracle_values([1, 2, 4]) == 4
    assert oracle_values([1, 5]) == 2
    assert oracle_values([6, 6]) == 12
    assert oracle_values([12, 18, 24]) == 24
    for sizes in ([1, 1], [6, 6, 12, 18], [10, 10, 11], [2, 3, 5, 7, 11]):
        assert oracle_values(sizes) == brute_values(sizes)


def make_primes(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = 0
    sieve[1] = 0
    p = 2
    while p * p <= limit:
        if sieve[p]:
            sieve[p * p:limit + 1:p] = b"\x00" * (((limit - p * p) // p) + 1)
        p += 1
    return [i for i in range(2, limit + 1) if sieve[i]]


def main():
    verify_oracle()
    suite = Suite(
        "ORGNZ",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(format_case([1, 2, 4]))
    suite.add("01_sample", "sample2", format_case([1, 5]))

    tiny_cases = [
        ("two_ones", [1, 1]),
        ("two_twos", [2, 2]),
        ("two_coprime", [2, 3]),
        ("two_multiple", [3, 6]),
        ("two_even", [4, 6]),
        ("one_two", [1, 2]),
    ]
    for label, sizes in tiny_cases:
        suite.add("02_tiny", label, format_case(sizes))

    boundary_cases = [
        ("one_and_max", [1, MAX_CLUB_SIZE]),
        ("two_max", [MAX_CLUB_SIZE, MAX_CLUB_SIZE]),
        ("half_and_max", [MAX_CLUB_SIZE // 2, MAX_CLUB_SIZE]),
        ("above_half_and_max", [MAX_CLUB_SIZE // 2 + 1, MAX_CLUB_SIZE]),
        ("two_max_minus_one", [MAX_CLUB_SIZE - 1, MAX_CLUB_SIZE - 1]),
        ("max_minus_one_and_max", [MAX_CLUB_SIZE - 1, MAX_CLUB_SIZE]),
        ("max_n_all_ones", [1] * MAX_CLUBS),
        ("max_n_all_twos", [2] * MAX_CLUBS),
    ]
    for label, sizes in boundary_cases:
        suite.add("03_boundary", label, format_case(sizes))

    primes_top = make_primes(MAX_CLUB_SIZE)[-5000:]
    powers_of_two = [1 << (i % 21) for i in range(400)]
    structured_cases = [
        ("sorted_asc", list(range(1, 2001))),
        ("sorted_desc", list(range(2000, 0, -1))),
        ("all_equal_prime", [999983] * 1000),
        ("powers_of_two", powers_of_two),
        ("top_primes", primes_top),
        ("alternating_pair", [999983 if i % 2 == 0 else 1999966 for i in range(1000)]),
        ("hcn_duplicates", [1441440 if i % 2 == 0 else 1965600 for i in range(2000)]),
    ]
    for label, sizes in structured_cases:
        suite.add("04_structured", label, format_case(sizes))

    all_primes = make_primes(MAX_CLUB_SIZE)
    prime_pad = list(range(1, 1 + (MAX_CLUBS - len(all_primes))))
    semiprime_pad = [2 * x + 1 for x in range(500000, 500000 + (MAX_CLUBS - len(all_primes)))]
    adv_primes_full = (all_primes + semiprime_pad)[:MAX_CLUBS]
    adv_cases = [
        ("distinct_top_band", list(range(MAX_CLUB_SIZE - MAX_CLUBS + 1, MAX_CLUB_SIZE + 1))),
        ("primes_plus_odds", adv_primes_full),
        ("hcn_max_n", [1441440] * 100000 + [1965600] * 100000),
        ("many_ones_two_large", [1] * (MAX_CLUBS - 2) + [999999, 999999]),
        ("exact_half_wins", [1] * 100 + [1000000, 2000000]),
    ]
    del prime_pad
    for label, sizes in adv_cases:
        suite.add("05_adversarial", label, format_case(sizes))

    def make_random_block(rng, per_seed):
        mode = rng.randrange(4)
        if mode == 0:
            sizes = [rng.randint(1, MAX_CLUB_SIZE) for _ in range(per_seed)]
        elif mode == 1:
            sizes = [rng.randint(1, 50) for _ in range(per_seed)]
        elif mode == 2:
            sizes = [rng.randint(1, 5000) for _ in range(per_seed)]
        else:
            base = rng.choice([2, 3, 6, 12, 30, 60, 420])
            max_mult = MAX_CLUB_SIZE // base
            sizes = [base * rng.randint(1, max_mult) for _ in range(per_seed)]
        return format_case(sizes)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        for idx, combo in enumerate(combinations_with_replacement((1, 2, 3, 4), 4)):
            yield f"quad{idx:02d}", format_case(list(combo))

    suite.exhaustive_cases(make_exhaustive)

    max_input_sizes = list(range(MAX_CLUB_SIZE - MAX_CLUBS + 1, MAX_CLUB_SIZE + 1))
    max_input_sizes.reverse()
    suite.add("08_max_input", "top_band_rev", format_case(max_input_sizes))

    suite.add("09_max_output", "all_two_million", format_case([MAX_CLUB_SIZE] * MAX_CLUBS))

    suite.add("10_format", "blank_lines", "3\n\n1   2   4\n\n", raw=True)
    suite.add("10_format", "leading_trailing", "   4  \n  6   12  18  24   \n", raw=True)
    suite.add("10_format", "crlf_spaces", "3\r\n 10  20  30 \r\n", raw=True)

    suite.add("11_state", "repeat_like_a", format_case([1000000] * 500 + [2000000] * 500))
    suite.add("11_state", "repeat_like_b", format_case([999983] * 500 + [1999966] * 500))

    numeric_cases = [
        ("just_below_int32", [MAX_CLUB_SIZE] * 1073),
        ("just_above_int32", [MAX_CLUB_SIZE] * 1074),
        ("above_int32_half", [1000000] * 2148),
        ("hundred_thousand_max", [MAX_CLUB_SIZE] * 100000),
        ("near_max_prime_like", [MAX_CLUB_SIZE - 1] * (MAX_CLUBS - 1) + [1]),
    ]
    for label, sizes in numeric_cases:
        suite.add("12_numeric", label, format_case(sizes))

    long_run_step10 = [10 * i for i in range(1, MAX_CLUBS + 1)]
    suite.add("13_long_run", "dense_step10", format_case(long_run_step10))
    long_run_mixed = list(range(1, MAX_CLUBS)) + [MAX_CLUB_SIZE]
    suite.add("13_long_run", "dense_low_plus_max", format_case(long_run_mixed))

    extreme_sizes = [1999998] * (MAX_CLUBS - 2) + [1999999, MAX_CLUB_SIZE]
    suite.add("14_extreme", "max_n_max_val_huge_out", format_case(extreme_sizes))

    suite.add("15_envelope", "no_trailing_nl", "4\n12 18 24 30", raw=True)
    suite.add("15_envelope", "leading_zeros", "00003\n0001 000002 0000004\n", raw=True)
    suite.add("15_envelope", "tabs_and_crlf", "004\t\r\n\t5\t10\t15\t20  \r\n", raw=True)

    suite.skip(
        "16_recursion",
        "Statement defines a flat list of club sizes with no tree, graph, or recursive structure; solution is strictly iterative.",
    )

    memory_sizes = [1] + [10 * i for i in range(1, MAX_CLUBS)]
    suite.add("17_memory", "full_table_and_max_n", format_case(memory_sizes))

    suite.skip(
        "18_precision",
        "All club counts, club sizes, team sizes, and finalist totals in the statement are exact positive integers with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Algorithm indexes a direct dense array by club size in [1, 2000000] and uses no hash table or hash-based container.",
    )

    heuristic_cases = [
        ("largest_k_loses_to_one", [1] * 10 + [4, 4]),
        ("most_clubs_loses", [2, 2, 2, 5, 5]),
        ("gcd_loses", [1, 1000, 1000]),
        ("repeated_size_loses", [6, 6, 12, 18]),
        ("max_divisors_only_loses", [10, 10, 11]),
    ]
    for label, sizes in heuristic_cases:
        suite.add("20_heuristic_trap", label, format_case(sizes))

    report = suite.write()
    print(f"wrote {report['case_count']} cases for ORGNZ")


if __name__ == "__main__":
    main()
