#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def primes_up_to(limit):
    primes = []
    for candidate in range(2, limit + 1):
        divisor = 2
        is_prime = True
        while divisor * divisor <= candidate:
            if candidate % divisor == 0:
                is_prime = False
                break
            divisor += 1
        if is_prime:
            primes.append(candidate)
    return primes


def build_products_by_sum(limit):
    buckets = [[] for _ in range(limit + 1)]
    buckets[0].append(1)
    for prime in primes_up_to(limit):
        for total in range(limit, prime - 1, -1):
            factor = prime
            cost = prime
            while cost <= total:
                prev = total - cost
                for val in buckets[prev]:
                    buckets[total].append(val * factor)
                factor *= prime
                cost += prime
    prefix = []
    current = []
    for total in range(limit + 1):
        current = current + buckets[total]
        prefix.append(current)
    return prefix


PRODUCTS_BY_N = build_products_by_sum(70)


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    lines = []
    for idx in range(test_count):
        stone_count = int(tokens[1 + 2 * idx])
        modulus = int(tokens[2 + 2 * idx])
        distinct = len({val % modulus for val in PRODUCTS_BY_N[stone_count]})
        lines.append(str(distinct))
    return "\n".join(lines) + "\n"


def brute_partition_oracle(stone_count, modulus):
    seen = set()

    def walk(remaining, min_part, product):
        if remaining == 0:
            seen.add(product % modulus)
            return
        for part in range(min_part, remaining + 1):
            walk(remaining - part, part, product * part)

    walk(stone_count, 1, 1)
    return len(seen)


def verify_oracle():
    assert len(PRODUCTS_BY_N[70]) == 55090
    assert len(set(PRODUCTS_BY_N[70])) == 55090
    assert oracle("2\n3 1000\n5 1000\n") == "3\n6\n"
    for stone_count in range(2, 11):
        for modulus in (2, 3, 4, 5, 7, 11, 100):
            expected = brute_partition_oracle(stone_count, modulus)
            got = int(oracle(f"1\n{stone_count} {modulus}\n").strip())
            assert got == expected


def format_block(pairs):
    body = [f"{stone_count} {modulus}" for stone_count, modulus in pairs]
    return f"{len(pairs)}\n" + "\n".join(body) + "\n"


def is_prime(value):
    if value < 2:
        return False
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 1
    return True


def primes_below(start, count):
    found = []
    candidate = start
    while len(found) < count and candidate >= 2:
        if is_prime(candidate):
            found.append(candidate)
        candidate -= 1
    return found


def make_random_block(rng, per_seed):
    test_count = 20
    pairs = []
    special_moduli = [
        2, 3, 4, 7, 1000, 65535, 65536, 262143, 262144, 262145,
        1048575, 1048576, 1048577, 999999937, 1000000000,
    ]
    for idx in range(test_count):
        if rng.random() < 0.35:
            stone_count = rng.choice([2, 3, 4, 5, 6, 68, 69, 70])
        else:
            stone_count = rng.randint(2, 70)
        mode = rng.random()
        if mode < 0.25:
            modulus = rng.choice(special_moduli)
        elif mode < 0.5:
            modulus = rng.randint(2, 262144)
        elif mode < 0.75:
            modulus = rng.randint(262145, 1048576)
        else:
            modulus = rng.randint(1048577, 1000000000)
        pairs.append((stone_count, modulus))
    return format_block(pairs)


def main():
    verify_oracle()
    suite = Suite(
        "AMR10I",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=283,
        max_output_bytes=120,
    )

    suite.sample("2\n3 1000\n5 1000\n")

    suite.add("02_tiny", "n2_p2", format_block([(2, 2)]))
    suite.add("02_tiny", "n2_p3", format_block([(2, 3)]))
    suite.add("02_tiny", "n2_pmax", format_block([(2, 1000000000)]))
    suite.add("02_tiny", "n3_p2", format_block([(3, 2)]))
    suite.add("02_tiny", "n4_p4", format_block([(4, 4)]))

    suite.add("03_boundary", "radix_thresholds", format_block([
        (2, 2), (2, 1000000000), (70, 2), (70, 3),
        (70, 262143), (70, 262144), (70, 262145),
        (70, 1048575), (70, 1048576), (70, 1048577),
        (70, 999999999), (70, 1000000000),
    ]))
    suite.add("03_boundary", "n_edges", format_block([
        (2, 262144), (2, 262145), (3, 3), (4, 5),
        (5, 6), (6, 7), (69, 262144), (69, 262145),
        (69, 1048576), (69, 1048577), (70, 55089), (70, 55090), (70, 55091),
    ]))

    suite.add("04_structured", "all_equal_n70_asc", format_block([
        (70, 100000000 + idx * 10000000) for idx in range(20)
    ]))
    suite.add("04_structured", "desc_n", format_block([
        (70 - idx, 1000000000 - idx * 37) for idx in range(20)
    ]))
    suite.add("04_structured", "alternating", format_block([
        (2 if idx % 2 == 0 else 70, 2 if idx % 2 == 0 else 999999937)
        for idx in range(20)
    ]))
    suite.add("04_structured", "duplicates", format_block([(70, 999999937)] * 20))

    adv_primes = primes_below(999999797, 20)
    suite.add("05_adversarial", "distinct_large_primes", format_block([
        (70, prime) for prime in adv_primes
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=20)

    exhaustive_pairs = [
        (stone_count, modulus)
        for stone_count in range(2, 10)
        for modulus in range(2, 11)
    ]
    for block_idx in range(0, len(exhaustive_pairs), 20):
        chunk = exhaustive_pairs[block_idx:block_idx + 20]
        suite.add("07_exhaustive", f"grid_{block_idx // 20}", format_block(chunk))

    suite.add("08_max_input", "all_max", format_block([(70, 1000000000)] * 20))

    max_out_primes = primes_below(999999937, 20)
    suite.add("09_max_output", "max_digits", format_block([
        (70, prime) for prime in max_out_primes
    ]))

    suite.add("10_format", "blank_lines", "\n3\n\n  3   1000 \n\n5    1000\n\n  70  999999937  \n\n")
    suite.add("10_format", "wide_indent", "   2\n     70     262144\n\n     70     1048577\n")

    suite.add("11_state", "mixed_paths_a", format_block([
        (70, 262144), (2, 2), (70, 1048577), (3, 1048576),
        (70, 262145), (5, 1000), (70, 5), (69, 999999937),
        (4, 262144), (70, 1000000000), (2, 1000000000), (70, 2),
        (6, 7), (70, 1048576), (50, 999999929), (70, 262144),
        (10, 1048577), (70, 3), (70, 55090), (2, 3),
    ]))
    suite.add("11_state", "mixed_paths_b", format_block([
        (70, 2), (70, 2), (70, 262144), (70, 262144),
        (70, 262145), (70, 1048576), (70, 1048577), (70, 1000000000),
        (30, 1000000000), (30, 262144), (40, 1000000000), (50, 1000000000),
        (60, 1000000000), (20, 999999937), (15, 2), (15, 1000000000),
        (7, 100), (7, 1000), (70, 71), (70, 72),
    ]))

    suite.add("12_numeric", "int32_overflow_trap", format_block([
        (20, 1000000000), (30, 1000000000), (40, 1000000000), (50, 1000000000),
        (55, 1000000000), (60, 1000000000), (62, 1000000000), (64, 1000000000),
        (65, 999999999), (66, 999999997), (67, 1000000000), (68, 1000000000),
        (69, 999999998), (70, 1000000000), (70, 999999999), (70, 999999998),
        (70, 999999997), (70, 1073741824 // 2), (70, 214748364), (70, 100000000),
    ]))
    suite.add("12_numeric", "product_gt_mod", format_block([
        (54, 1000000000), (55, 1000000000), (56, 1000000000), (57, 1000000000),
        (58, 1000000000), (59, 1000000000), (60, 999999937), (61, 999999937),
        (62, 999999937), (63, 999999937), (64, 999999937), (65, 999999937),
    ]))

    suite.add("13_long_run", "composite_large", format_block([
        (70, 999999900 + idx * 4) for idx in range(20)
    ]))

    extreme_primes = primes_below(999999500, 20)
    suite.add("14_extreme", "all_max_primes", format_block([
        (70, prime) for prime in extreme_primes
    ]))

    suite.add("15_envelope", "crlf_tabs_leading_zeros",
              "00003\r\n\t00070\t0000999999937 \r\n\t00005\t0000001000\r\n00070   000262144\r\n",
              raw=True)
    suite.add("15_envelope", "no_eof_newline", "2\n70 1000000000\n5 1000", raw=True)

    suite.skip(
        "16_recursion",
        "Constraints cap N <= 70 with flat integer pairs and no tree or nested structure requiring recursion.",
    )

    mem_primes = primes_below(999999000, 10)
    suite.add("17_memory", "stamp_and_radix", format_block([
        (70, 262144 if idx % 2 == 0 else mem_primes[idx // 2]) for idx in range(20)
    ]))

    suite.skip(
        "18_precision",
        "Statement defines exact integer products modulo P <= 1e9 with no floating point or rounding output.",
    )

    suite.add("19_collision", "smooth_moduli", format_block([
        (70, 2 ** 18), (70, 2 ** 19), (70, 2 ** 20), (70, 2 ** 29),
        (70, 3 ** 18), (70, 6 ** 11), (70, 2 * 3 * 5 * 7 * 11 * 13 * 17 * 19),
        (70, (2 ** 10) * (3 ** 10)), (70, (2 ** 15) * (3 ** 5)),
        (70, (2 ** 12) * (5 ** 6)), (70, 999999999), (70, 999999990),
        (70, 999999960), (70, 999999900), (70, 999999840),
        (70, 999999720), (70, 999999600), (70, 999999360),
        (70, 999999000), (70, 1000000000),
    ]))

    suite.add("20_heuristic_trap", "prime_gaps", format_block([
        (6, 7), (10, 11), (12, 13), (16, 17), (18, 19),
        (22, 23), (28, 29), (30, 31), (36, 37), (40, 41),
        (42, 43), (46, 47), (52, 53), (58, 59), (60, 61),
        (66, 67), (70, 71), (6, 6), (6, 8), (6, 9),
    ]))
    suite.add("20_heuristic_trap", "reachable_zero_and_gaps", format_block([
        (4, 4), (5, 4), (5, 5), (5, 6), (5, 7),
        (8, 8), (8, 9), (8, 10), (8, 11), (8, 13),
        (9, 11), (10, 13), (11, 13), (12, 17), (14, 17),
        (16, 19), (20, 23), (70, 73), (70, 79), (70, 83),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
