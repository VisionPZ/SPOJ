#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 100_000_000_000
MAX_T = 1000
SIEVE_LIMIT = 812_000
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_N}\n")
MAX_OUTPUT_BYTES = MAX_T * 14


def build_totient_table(limit):
    phi = list(range(limit + 1))
    for value in range(2, limit + 1):
        if phi[value] == value:
            for multiple in range(value, limit + 1, value):
                phi[multiple] -= phi[multiple] // value
    return phi


def distinct_prime_factors(number):
    factors = []
    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            factors.append(divisor)
            while number % divisor == 0:
                number //= divisor
        divisor += 1
    if number > 1:
        factors.append(number)
    return factors


def find_kth_coprimes(group_sum, ranks):
    upper = (group_sum - 1) // 2
    composite = bytearray(upper + 1)
    for prime in distinct_prime_factors(group_sum):
        composite[prime::prime] = b"\x01" * (upper // prime)
    sorted_ranks = sorted(set(ranks))
    answers = {}
    need_idx = 0
    seen = 0
    block_size = 1024
    pos = 1
    while need_idx < len(sorted_ranks) and pos <= upper:
        end = pos + block_size
        if end > upper + 1:
            end = upper + 1
        target = sorted_ranks[need_idx]
        block_free = composite.count(0, pos, end)
        if seen + block_free < target:
            seen += block_free
            pos = end
            continue
        for candidate in range(pos, end):
            if composite[candidate] == 0:
                seen += 1
                while need_idx < len(sorted_ranks) and sorted_ranks[need_idx] == seen:
                    answers[sorted_ranks[need_idx]] = candidate
                    need_idx += 1
                if need_idx >= len(sorted_ranks):
                    break
        pos = end
    if need_idx < len(sorted_ranks):
        raise AssertionError((group_sum, sorted_ranks[need_idx], seen))
    return answers


PHI = build_totient_table(SIEVE_LIMIT)


def resolve_queries(queries):
    if not queries:
        return []
    indexed = sorted((val, idx) for idx, val in enumerate(queries))
    grouped = {}
    running = 0
    group_sum = 3
    for val, orig_idx in indexed:
        if val < 1:
            raise ValueError(f"query out of range: {val}")
        while running + (PHI[group_sum] >> 1) < val:
            running += PHI[group_sum] >> 1
            group_sum += 1
            if group_sum > SIEVE_LIMIT:
                raise ValueError(f"query exceeds sieve limit: {val}")
        rank = val - running
        grouped.setdefault(group_sum, []).append((rank, orig_idx))
    results = [None] * len(queries)
    for gsum, items in grouped.items():
        ranks = [rank for rank, _ in items]
        mapped = find_kth_coprimes(gsum, ranks)
        for rank, orig_idx in items:
            numerator = mapped[rank]
            results[orig_idx] = f"{numerator} {gsum - numerator}"
    return results


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    queries = [int(tok) for tok in tokens[1 : 1 + count]]
    lines = resolve_queries(queries)
    return "".join(f"{line}\n" for line in lines)


def brute_force_sequence(max_sum):
    items = []
    for denominator in range(2, max_sum):
        for numerator in range(1, denominator):
            if numerator + denominator <= max_sum and math.gcd(numerator, denominator) == 1:
                items.append((numerator + denominator, numerator, denominator))
    items.sort()
    return [f"{numerator} {denominator}" for _, numerator, denominator in items]


def verify_oracle():
    assert oracle("2\n3\n6\n") == "1 4\n1 6\n"
    assert oracle("5\n1\n2\n3\n4\n5\n") == "1 2\n1 3\n1 4\n2 3\n1 5\n"
    brute = brute_force_sequence(60)
    limit = min(len(brute), 250)
    expected = "\n".join(brute[:limit]) + "\n"
    query_text = f"{limit}\n" + "\n".join(str(i) for i in range(1, limit + 1)) + "\n"
    assert oracle(query_text) == expected
    assert oracle("1\n100000000000\n") == "208971 602185\n"


def format_case(queries):
    return f"{len(queries)}\n" + "\n".join(str(val) for val in queries) + "\n"


def group_prefix_sums(target_sums):
    wanted = set(target_sums)
    running = 0
    mapping = {}
    for gsum in range(3, SIEVE_LIMIT + 1):
        count = PHI[gsum] >> 1
        if gsum in wanted:
            mapping[gsum] = (running + 1, running + count)
            if len(mapping) == len(wanted):
                break
        running += count
    return mapping


def find_highly_composite_sums(limit, min_factors):
    hits = []
    for value in range(3, limit + 1):
        if len(distinct_prime_factors(value)) >= min_factors:
            hits.append(value)
    return hits


def main():
    verify_oracle()
    suite = Suite(
        "ENUMRTNL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n3\n6\n")

    suite.add("02_tiny", "min_n_one", format_case([1]))
    suite.add("02_tiny", "n_two", format_case([2]))
    suite.add("02_tiny", "n_seven", format_case([7]))
    suite.add("02_tiny", "first_ten", format_case(list(range(1, 11))))
    suite.add("02_tiny", "single_mid", format_case([100]))

    boundary_sums = [3, 4, 5, 6, 7, 8, 9, 10, 100, 101, 1000, 10000, 100000, 510510, 811155]
    bounds = group_prefix_sums(boundary_sums)
    boundary_queries = [1, 2, MAX_N - 1, MAX_N]
    for gsum in boundary_sums:
        first_idx, last_idx = bounds[gsum]
        boundary_queries.append(first_idx)
        if last_idx != first_idx:
            boundary_queries.append(last_idx)
        if last_idx < MAX_N:
            boundary_queries.append(last_idx + 1)
    suite.add("03_boundary", "group_edges", format_case(boundary_queries))
    suite.add("03_boundary", "near_max_window", format_case(list(range(MAX_N - 99, MAX_N + 1))))
    suite.add("03_boundary", "exact_max_single", format_case([MAX_N]))
    suite.add("03_boundary", "group_811156_start", format_case([99999896292, 99999896293, 99999896294]))

    suite.add("04_structured", "ascending_spread", format_case([1 + i * 100_000_000 for i in range(1000)]))
    suite.add("04_structured", "descending_spread", format_case([MAX_N - i * 100_000_000 for i in range(1000)]))
    suite.add("04_structured", "all_max", format_case([MAX_N] * 200))
    suite.add("04_structured", "all_one", format_case([1] * 200))
    suite.add("04_structured", "alternating_ends", format_case([1 if i % 2 == 0 else MAX_N for i in range(500)]))
    powers_of_two = []
    power = 1
    while power <= MAX_N:
        powers_of_two.append(power)
        power *= 2
    suite.add("04_structured", "powers_of_two", format_case(powers_of_two))

    seven_prime_sums = find_highly_composite_sums(811155, 7)
    seven_bounds = group_prefix_sums(seven_prime_sums)
    adv_queries = []
    for gsum in seven_prime_sums:
        first_idx, last_idx = seven_bounds[gsum]
        mid_idx = (first_idx + last_idx) // 2
        adv_queries.extend([first_idx, mid_idx, last_idx])
        adv_queries.extend([max(first_idx, last_idx - offset) for offset in range(1, 30)])
    adv_queries = adv_queries[:MAX_T]
    suite.add("05_adversarial", "seven_prime_sums", format_case(adv_queries))
    adv_repeat = []
    while len(adv_repeat) < MAX_T:
        for gsum in seven_prime_sums:
            _, last_idx = seven_bounds[gsum]
            adv_repeat.append(last_idx - (len(adv_repeat) % 500))
            if len(adv_repeat) >= MAX_T:
                break
    suite.add("05_adversarial", "seven_prime_max_rank", format_case(adv_repeat))

    def make_random_block(rng, per_seed):
        queries = []
        for idx in range(per_seed):
            bucket = idx % 4
            if bucket == 0:
                queries.append(rng.randint(1, 5000))
            elif bucket == 1:
                queries.append(rng.randint(5001, 10_000_000))
            elif bucket == 2:
                queries.append(rng.randint(10_000_001, MAX_N))
            else:
                queries.append(rng.randint(MAX_N - 10_000_000, MAX_N))
        return format_case(queries)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("n_1_to_1000", format_case(list(range(1, 1001)))),
        ("n_1_to_50", format_case(list(range(1, 51)))),
        ("n_51_to_150", format_case(list(range(51, 151)))),
        ("n_151_to_300", format_case(list(range(151, 301)))),
        ("n_1001_to_1500", format_case(list(range(1001, 1501)))),
    ])

    max_input_queries = [MAX_N - i for i in range(MAX_T)]
    suite.add("08_max_input", "thousand_max_len", format_case(max_input_queries))

    six_digit_sums = list(range(811155, 811155 - MAX_T, -1))
    six_bounds = group_prefix_sums(six_digit_sums)
    max_output_queries = [six_bounds[gsum][1] for gsum in six_digit_sums]
    suite.add("09_max_output", "thousand_six_digit", format_case(max_output_queries))

    suite.add("10_format", "blank_lines", "4\n\n3\n\n6\n\n10\n\n100000\n", raw=True)
    suite.add("10_format", "spaces_around", "  3  \n   1   \n\t12\t\n  100000000000  \n", raw=True)
    suite.add("10_format", "crlf_lines", "3\r\n3\r\n6\r\n100000000000\r\n", raw=True)

    state_queries = [1, MAX_N, 3, 6, MAX_N, 2, 510510, 1, 99999896292, 100000000000, 3, 1]
    suite.add("11_state", "mixed_repeats", format_case(state_queries * 40))

    numeric_queries = [10 ** exp for exp in range(0, 12)]
    numeric_queries.extend([10 ** exp - 1 for exp in range(1, 12)])
    numeric_queries.extend([10 ** exp + 1 for exp in range(1, 11)])
    for shift in range(1, 37):
        val = 1 << shift
        if val <= MAX_N:
            numeric_queries.extend([val - 1, val])
            if val + 1 <= MAX_N:
                numeric_queries.append(val + 1)
    suite.add("12_numeric", "powers_and_edges", format_case(numeric_queries))

    long_run_sums = [811155 - i * 3 for i in range(MAX_T)]
    long_bounds = group_prefix_sums(long_run_sums)
    long_run_queries = [
        (long_bounds[gsum][0] + long_bounds[gsum][1]) // 2 for gsum in long_run_sums
    ]
    suite.add("13_long_run", "thousand_distinct_top", format_case(long_run_queries))

    extreme_queries = []
    for idx in range(MAX_T):
        if idx < len(seven_prime_sums) * 2:
            gsum = seven_prime_sums[idx % len(seven_prime_sums)]
            _, last_idx = seven_bounds[gsum]
            extreme_queries.append(last_idx - idx)
        else:
            extreme_queries.append(MAX_N - idx * 37)
    suite.add("14_extreme", "combined_max", format_case(extreme_queries))

    suite.add("15_envelope", "no_trailing_newline", "3\n3\n6\n100000000000", raw=True)
    suite.add("15_envelope", "leading_zeros", "0003\n00003\n00000006\n00100000000000\n", raw=True)
    suite.add("15_envelope", "tabs_and_crlf", "  0002\t\r\n\t\r\n000001\r\n   000100000000000  ", raw=True)

    suite.skip(
        "16_recursion",
        "The statement asks for independent term lookups with no tree, graph, or recursive structure.",
    )
    memory_queries = [MAX_N] + [1 + i * 99_999_999 for i in range(1, MAX_T)]
    suite.add("17_memory", "full_sieve_bound", format_case(memory_queries))
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers; enumeration uses exact coprime counting without floating-point output.",
    )
    suite.skip(
        "19_collision",
        "Queries are independent integer indices up to 10^11 solved with dense arrays and no hash container or key hashing.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Each query maps to a single unique reduced fraction by exact sort order, with no optimization or greedy choice.",
    )

    suite.write()


if __name__ == "__main__":
    main()
