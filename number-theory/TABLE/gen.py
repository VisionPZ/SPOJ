#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 20101009
INV3 = pow(3, MOD - 2, MOD)
SIEVE_LIMIT = 50000
MAX_INPUT_BYTES = 18
MAX_OUTPUT_BYTES = 9


def build_mobius_prefix(limit):
    mobius = [0] * (limit + 1)
    mobius[1] = 1
    composite = bytearray(limit + 1)
    primes = []
    for num in range(2, limit + 1):
        if not composite[num]:
            primes.append(num)
            mobius[num] = -1
        for prime in primes:
            product = num * prime
            if product > limit:
                break
            composite[product] = 1
            if num % prime == 0:
                break
            mobius[product] = -mobius[num]
    prefix = [0] * (limit + 1)
    running = 0
    for num in range(1, limit + 1):
        running = (running + mobius[num] * num * num) % MOD
        prefix[num] = running
    return prefix


MOBIUS_PREFIX = build_mobius_prefix(SIEVE_LIMIT)
MOBIUS_MEMO = {}


def tri_sum(count):
    return (count * (count + 1) // 2) % MOD


def square_sum(count):
    return (count * (count + 1) // 2) % MOD * ((2 * count + 1) % MOD) % MOD * INV3 % MOD


def mobius_sq_prefix(value):
    if value <= SIEVE_LIMIT:
        return MOBIUS_PREFIX[value]
    if value in MOBIUS_MEMO:
        return MOBIUS_MEMO[value]
    total = 1
    prev_sq = 1
    left = 2
    while left <= value:
        quotient = value // left
        right = value // quotient
        cur_sq = square_sum(right)
        total = (total - (cur_sq - prev_sq) * mobius_sq_prefix(quotient)) % MOD
        prev_sq = cur_sq
        left = right + 1
    MOBIUS_MEMO[value] = total
    return total


def coprime_pair_sum(rows, cols):
    if rows > cols:
        rows, cols = cols, rows
    total = 0
    prev = 0
    left = 1
    while left <= rows:
        q_rows = rows // left
        q_cols = cols // left
        r_rows = rows // q_rows
        r_cols = cols // q_cols
        right = r_rows if r_rows < r_cols else r_cols
        cur = mobius_sq_prefix(right)
        total = (total + (cur - prev) * tri_sum(q_rows) % MOD * tri_sum(q_cols)) % MOD
        prev = cur
        left = right + 1
    return total


def oracle_pair(rows, cols):
    if rows > cols:
        rows, cols = cols, rows
    total = 0
    prev_tri = 0
    left = 1
    while left <= rows:
        q_rows = rows // left
        q_cols = cols // left
        r_rows = rows // q_rows
        r_cols = cols // q_cols
        right = r_rows if r_rows < r_cols else r_cols
        cur_tri = tri_sum(right)
        total = (total + (cur_tri - prev_tri) * coprime_pair_sum(q_rows, q_cols)) % MOD
        prev_tri = cur_tri
        left = right + 1
    return total % MOD


def brute_pair(rows, cols):
    total = 0
    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            total = (total + i * j // math.gcd(i, j)) % MOD
    return total


def oracle(text):
    tokens = text.split()
    rows = int(tokens[0])
    cols = int(tokens[1])
    if rows * cols <= 10000:
        return f"{brute_pair(rows, cols)}\n"
    return f"{oracle_pair(rows, cols)}\n"


def check_oracle():
    assert brute_pair(4, 5) == 122
    assert oracle_pair(4, 5) == 122
    assert oracle_pair(1, 1) == 1
    assert oracle_pair(37, 53) == brute_pair(37, 53)


def fmt_pair(rows, cols):
    return f"{rows} {cols}"


def make_random_block(rng, _per_seed):
    bucket = rng.randint(0, 4)
    if bucket == 0:
        rows = rng.randint(1, 1000)
        cols = rng.randint(1, 1000)
    elif bucket == 1:
        rows = rng.randint(1000, 100000)
        cols = rng.randint(1000, 100000)
    elif bucket == 2:
        rows = rng.randint(1, 100000)
        cols = rng.randint(100000, 10000000)
    elif bucket == 3:
        rows = rng.randint(100000, 10000000)
        cols = rng.randint(100000, 10000000)
    else:
        rows = rng.randint(5000000, 10000000)
        cols = rng.randint(5000000, 10000000)
    if rng.randint(0, 1) == 1:
        rows, cols = cols, rows
    return fmt_pair(rows, cols)


def build_suite():
    check_oracle()
    suite = Suite(
        "TABLE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample("4 5")
    suite.add_many("02_tiny", [
        ("r1_c5", fmt_pair(1, 5), ""),
        ("r5_c1", fmt_pair(5, 1), ""),
        ("r1_c10", fmt_pair(1, 10), ""),
        ("r10_c1", fmt_pair(10, 1), ""),
        ("r5_c5", fmt_pair(5, 5), ""),
        ("r6_c6", fmt_pair(6, 6), ""),
    ])
    suite.add_many("03_boundary", [
        ("one_max", fmt_pair(1, 10000000), ""),
        ("max_one", fmt_pair(10000000, 1), ""),
        ("max_minus_one_left", fmt_pair(9999999, 10000000), ""),
        ("max_minus_one_right", fmt_pair(10000000, 9999999), ""),
        ("sieve_below", fmt_pair(99999, 99999), ""),
        ("sieve_exact", fmt_pair(100000, 100000), ""),
        ("sieve_above", fmt_pair(100001, 100001), ""),
        ("sieve_asym_above", fmt_pair(100001, 10000000), ""),
        ("sqrt_max", fmt_pair(3162, 3163), ""),
    ])
    suite.add_many("04_structured", [
        ("sq_100", fmt_pair(100, 100), ""),
        ("sq_1000", fmt_pair(1000, 1000), ""),
        ("sq_10000", fmt_pair(10000, 10000), ""),
        ("sq_1000000", fmt_pair(1000000, 1000000), ""),
        ("pow2_small", fmt_pair(1024, 2048), ""),
        ("pow2_mid", fmt_pair(65536, 131072), ""),
        ("pow2_large", fmt_pair(4194304, 8388608), ""),
        ("pow10_asym_a", fmt_pair(1000, 1000000), ""),
        ("pow10_asym_b", fmt_pair(10000, 10000000), ""),
        ("adjacent_million", fmt_pair(999999, 1000000), ""),
    ])
    suite.add_many("05_adversarial", [
        ("large_primes_pair", fmt_pair(9999991, 9999973), ""),
        ("large_prime_sq", fmt_pair(9999991, 9999991), ""),
        ("highly_comp_sq", fmt_pair(8648640, 8648640), ""),
        ("highly_comp_asym", fmt_pair(9729720, 7207200), ""),
        ("max_prime", fmt_pair(10000000, 9999991), ""),
    ])
    suite.random_cases(make_random_block, seeds=32, per_seed=1)
    suite.exhaustive_cases(lambda: [
        (f"r{rows}_c{cols}", fmt_pair(rows, cols))
        for rows in range(1, 5)
        for cols in range(1, 5)
    ])
    suite.add("08_max_input", "max_10m_10m", fmt_pair(10000000, 10000000))
    suite.add("09_max_output", "eight_digits", fmt_pair(9999979, 9999979))
    suite.add_many("10_format", [
        ("extra_spaces", "   4    5   ", ""),
        ("blank_lines", "\n\n4\n\n5\n\n", ""),
        ("newline_sep", "4\n5", ""),
        ("tabs_sep", "4\t\t5", ""),
    ])
    suite.add_many("11_state", [
        ("pair_a", fmt_pair(7777777, 8888888), ""),
        ("pair_b", fmt_pair(1234567, 7654321), ""),
    ])
    suite.add_many("12_numeric", [
        ("near_max_sq", fmt_pair(9999999, 9999999), ""),
        ("half_max_a", fmt_pair(10000000, 5000000), ""),
        ("half_max_b", fmt_pair(5000000, 10000000), ""),
        ("root_4e13", fmt_pair(6324555, 6324555), ""),
        ("two_max", fmt_pair(2, 10000000), ""),
        ("max_two", fmt_pair(10000000, 2), ""),
        ("three_near_max", fmt_pair(3, 9999999), ""),
        ("sqrt_mod_pair", fmt_pair(4483, 4484), ""),
        ("sqrt_mod_sq", fmt_pair(4484, 4484), ""),
    ])
    suite.add_many("13_long_run", [
        ("near_top_a", fmt_pair(9999997, 9999997), ""),
        ("near_top_b", fmt_pair(9999995, 9999995), ""),
        ("near_top_c", fmt_pair(9999993, 9999993), ""),
    ])
    suite.add_many("14_extreme", [
        ("max_even_a", fmt_pair(10000000, 9999998), ""),
        ("max_even_b", fmt_pair(9999998, 10000000), ""),
    ])
    suite.add("15_envelope", "no_eof_newline", "4 5", expected="122\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "00004 00005")
    suite.add("15_envelope", "crlf", "100 200\r\n", expected=f"{brute_pair(100, 200)}\n", raw=True)
    suite.add("15_envelope", "tabs_trailing_crlf", "\t7\t 11  \t\r\n", expected=f"{brute_pair(7, 11)}\n", raw=True)
    suite.add("15_envelope", "leading_zeros_max", "010000000 009999999")
    suite.skip("16_recursion", "The statement gives only two integers N and M with no tree, graph, or nested expression to recurse on.")
    suite.skip("17_memory", "The input has only two scalar integers N and M up to 10^7 and never grows with a list or matrix.")
    suite.skip("18_precision", "All outputs are exact integers modulo 20101009 with no floating-point input, rounding, or tolerance.")
    suite.skip("19_collision", "The input contains only two positive integers N and M with no keys, strings, or hash-table lookup.")
    suite.skip("20_heuristic_trap", "The problem asks for one exact LCM table sum modulo 20101009 with no choice, ranking, or optimization.")
    return suite


if __name__ == "__main__":
    report = build_suite().write()
    print(f"generated {report['case_count']} cases ({report['random_seed_count']} seeds)")
