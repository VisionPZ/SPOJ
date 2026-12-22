#!/usr/bin/env python3
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1000000007
FULL_CYCLE_CACHE: dict[tuple[int, int], list[int]] = {}
RANGE_POLY_CACHE: dict[tuple[int, int, int], list[int]] = {}


def poly_mul(left: list[int], right: list[int], degree: int) -> list[int]:
    out = [0] * (degree + 1)
    for i in range(degree + 1):
        lv = left[i]
        if lv == 0:
            continue
        limit = degree - i + 1
        for j in range(limit):
            out[i + j] = (out[i + j] + lv * right[j]) % MOD
    return out


def poly_pow(base: list[int], exp: int, degree: int) -> list[int]:
    result = [0] * (degree + 1)
    result[0] = 1
    cur = base[:]
    while exp > 0:
        if exp & 1:
            result = poly_mul(result, cur, degree)
        exp >>= 1
        if exp > 0:
            cur = poly_mul(cur, cur, degree)
    return result


def poly_from_values(values: list[int], degree: int) -> list[int]:
    dp = [0] * (degree + 1)
    dp[0] = 1
    if degree == 20:
        d1 = d2 = d3 = d4 = d5 = d6 = d7 = d8 = d9 = d10 = 0
        d11 = d12 = d13 = d14 = d15 = d16 = d17 = d18 = d19 = d20 = 0
        mod = MOD
        for x in values:
            if x == 0:
                continue
            d20 = (d20 + d19 * x) % mod
            d19 = (d19 + d18 * x) % mod
            d18 = (d18 + d17 * x) % mod
            d17 = (d17 + d16 * x) % mod
            d16 = (d16 + d15 * x) % mod
            d15 = (d15 + d14 * x) % mod
            d14 = (d14 + d13 * x) % mod
            d13 = (d13 + d12 * x) % mod
            d12 = (d12 + d11 * x) % mod
            d11 = (d11 + d10 * x) % mod
            d10 = (d10 + d9 * x) % mod
            d9 = (d9 + d8 * x) % mod
            d8 = (d8 + d7 * x) % mod
            d7 = (d7 + d6 * x) % mod
            d6 = (d6 + d5 * x) % mod
            d5 = (d5 + d4 * x) % mod
            d4 = (d4 + d3 * x) % mod
            d3 = (d3 + d2 * x) % mod
            d2 = (d2 + d1 * x) % mod
            d1 = (d1 + x) % mod
        return [
            1, d1, d2, d3, d4, d5, d6, d7, d8, d9, d10,
            d11, d12, d13, d14, d15, d16, d17, d18, d19, d20,
        ]
    mod = MOD
    for x in values:
        if x == 0:
            continue
        for j in range(degree, 0, -1):
            dp[j] = (dp[j] + dp[j - 1] * x) % mod
    return dp


def poly_from_range(start: int, stop: int, degree: int) -> list[int]:
    key = (start, stop, degree)
    cached = RANGE_POLY_CACHE.get(key)
    if cached is not None:
        return cached
    if degree == 20:
        d1 = d2 = d3 = d4 = d5 = d6 = d7 = d8 = d9 = d10 = 0
        d11 = d12 = d13 = d14 = d15 = d16 = d17 = d18 = d19 = d20 = 0
        mod = MOD
        for x in range(max(1, start), stop):
            d20 = (d20 + d19 * x) % mod
            d19 = (d19 + d18 * x) % mod
            d18 = (d18 + d17 * x) % mod
            d17 = (d17 + d16 * x) % mod
            d16 = (d16 + d15 * x) % mod
            d15 = (d15 + d14 * x) % mod
            d14 = (d14 + d13 * x) % mod
            d13 = (d13 + d12 * x) % mod
            d12 = (d12 + d11 * x) % mod
            d11 = (d11 + d10 * x) % mod
            d10 = (d10 + d9 * x) % mod
            d9 = (d9 + d8 * x) % mod
            d8 = (d8 + d7 * x) % mod
            d7 = (d7 + d6 * x) % mod
            d6 = (d6 + d5 * x) % mod
            d5 = (d5 + d4 * x) % mod
            d4 = (d4 + d3 * x) % mod
            d3 = (d3 + d2 * x) % mod
            d2 = (d2 + d1 * x) % mod
            d1 = (d1 + x) % mod
        res = [
            1, d1, d2, d3, d4, d5, d6, d7, d8, d9, d10,
            d11, d12, d13, d14, d15, d16, d17, d18, d19, d20,
        ]
    else:
        res = [0] * (degree + 1)
        res[0] = 1
        mod = MOD
        for x in range(max(1, start), stop):
            for j in range(degree, 0, -1):
                res[j] = (res[j] + res[j - 1] * x) % mod
    RANGE_POLY_CACHE[key] = res
    return res


def poly_div_linear(poly: list[int], root_val: int, degree: int) -> list[int]:
    if root_val == 0:
        return poly[:]
    out = [0] * (degree + 1)
    out[0] = 1
    mod = MOD
    for j in range(1, degree + 1):
        out[j] = (poly[j] - root_val * out[j - 1]) % mod
    return out


def brute_case(n: int, k: int, a: int, b: int, c: int, m: int) -> int:
    if k > n or m <= 1:
        return 0
    dp = [0] * (k + 1)
    dp[0] = 1
    x = a % m
    for _ in range(n):
        if x != 0:
            for j in range(k, 0, -1):
                dp[j] = (dp[j] + dp[j - 1] * x) % MOD
        x = (b * x + c) % m
    return dp[k]


def is_prime(value: int) -> bool:
    if value < 2:
        return False
    if value % 2 == 0:
        return value == 2
    d = 3
    while d * d <= value:
        if value % d == 0:
            return False
        d += 2
    return True


def prime_factors(value: int) -> list[int]:
    factors = []
    temp = value
    d = 2
    while d * d <= temp:
        if temp % d == 0:
            factors.append(d)
            while temp % d == 0:
                temp //= d
        d += 1
    if temp > 1:
        factors.append(temp)
    return factors


def is_primitive_root(base: int, prime: int) -> bool:
    if base % prime == 0 or not is_prime(prime):
        return False
    phi = prime - 1
    for factor in prime_factors(phi):
        if pow(base, phi // factor, prime) == 1:
            return False
    return True


def solve_case(n: int, k: int, a: int, b: int, c: int, m: int) -> int:
    if k > n or m <= 1:
        return 0
    if n <= 2000:
        return brute_case(n, k, a, b, c, m)
    if b == 1 and math.gcd(c, m) == 1:
        full_key = (m, k)
        cycle_poly = FULL_CYCLE_CACHE.get(full_key)
        if cycle_poly is None:
            cycle_poly = poly_from_range(1, m, k)
            FULL_CYCLE_CACHE[full_key] = cycle_poly
        q, r = divmod(n, m)
        ans_poly = poly_pow(cycle_poly, q, k)
        if r > 0:
            rem_vals = [(a + i * c) % m for i in range(r)]
            ans_poly = poly_mul(ans_poly, poly_from_values(rem_vals, k), k)
        return ans_poly[k]
    if b > 1 and m > 10000 and is_primitive_root(b, m):
        fixed = (c * pow(1 - b, -1, m)) % m
        if a % m != fixed:
            lam = m - 1
            full_key = (m, k)
            base_poly = FULL_CYCLE_CACHE.get(full_key)
            if base_poly is None:
                base_poly = poly_from_range(1, m, k)
                FULL_CYCLE_CACHE[full_key] = base_poly
            cycle_poly = poly_div_linear(base_poly, fixed, k)
            q, r = divmod(n, lam)
            ans_poly = poly_pow(cycle_poly, q, k)
            if r > 0:
                rem_vals = []
                x = a % m
                for _ in range(r):
                    rem_vals.append(x)
                    x = (b * x + c) % m
                ans_poly = poly_mul(ans_poly, poly_from_values(rem_vals, k), k)
            return ans_poly[k]
    seen: dict[int, int] = {}
    seq: list[int] = []
    x = a % m
    while len(seq) < n and x not in seen:
        seen[x] = len(seq)
        seq.append(x)
        x = (b * x + c) % m
    if len(seq) == n:
        return poly_from_values(seq, k)[k]
    mu = seen[x]
    lam = len(seq) - mu
    q, r = divmod(n - mu, lam)
    cycle_vals = seq[mu:]
    if lam == m:
        full_key = (m, k)
        cycle_poly = FULL_CYCLE_CACHE.get(full_key)
        if cycle_poly is None:
            cycle_poly = poly_from_range(1, m, k)
            FULL_CYCLE_CACHE[full_key] = cycle_poly
    else:
        cycle_poly = poly_from_values(cycle_vals, k)
    ans_poly = poly_pow(cycle_poly, q, k)
    if mu > 0:
        ans_poly = poly_mul(ans_poly, poly_from_values(seq[:mu], k), k)
    if r > 0:
        ans_poly = poly_mul(ans_poly, poly_from_values(cycle_vals[:r], k), k)
    return ans_poly[k]


def oracle(text: str) -> str:
    tokens = text.split()
    t = int(tokens[0])
    pos = 1
    out = []
    for _ in range(t):
        n = int(tokens[pos])
        k = int(tokens[pos + 1])
        a = int(tokens[pos + 2])
        b = int(tokens[pos + 3])
        c = int(tokens[pos + 4])
        m = int(tokens[pos + 5])
        pos += 6
        out.append(str(solve_case(n, k, a, b, c, m)))
    return "\n".join(out) + "\n"


def format_cases(cases: list[tuple[int, int, int, int, int, int]]) -> str:
    lines = [str(len(cases))]
    for row in cases:
        lines.append(" ".join(str(v) for v in row))
    return "\n".join(lines) + "\n"


def verify_oracle() -> None:
    assert brute_case(4, 3, 1, 2, 2, 191) == 1228
    assert brute_case(10, 5, 1, 113, 157, 999991) == 328836201
    assert solve_case(5, 3, 2, 1, 0, 10) == math.comb(5, 3) * (2 ** 3)
    assert solve_case(3, 5, 1, 2, 3, 100) == 0
    assert solve_case(100, 4, 0, 1, 0, 1) == 0
    assert solve_case(2500, 6, 3, 1, 7, 13) == brute_case(2500, 6, 3, 1, 7, 13)
    assert solve_case(2500, 5, 1, 2, 3, 17) == brute_case(2500, 5, 1, 2, 3, 17)


def find_large_primes(start: int, count: int) -> list[int]:
    primes = []
    cand = start
    while len(primes) < count:
        is_p = True
        d = 2
        while d * d <= cand:
            if cand % d == 0:
                is_p = False
                break
            d += 1
        if is_p:
            primes.append(cand)
        cand -= 2
    return primes


def find_primitive_root(prime: int) -> int:
    phi = prime - 1
    factors = []
    temp = phi
    d = 2
    while d * d <= temp:
        if temp % d == 0:
            factors.append(d)
            while temp % d == 0:
                temp //= d
        d += 1
    if temp > 1:
        factors.append(temp)
    g = 2
    while True:
        if all(pow(g, phi // f, prime) != 1 for f in factors):
            return g
        g += 1


def build_suite() -> Suite:
    verify_oracle()
    suite = Suite(
        "SWARM",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=1353,
        max_output_bytes=330,
    )

    suite.sample("2\n4 3 1 2 2 191\n10 5 1 113 157 999991\n")

    suite.add("02_tiny", "min_n_min_k_m1", format_cases([(3, 3, 0, 1, 1, 1)]))
    suite.add("02_tiny", "min_n_min_k_m2", format_cases([(3, 3, 1, 1, 1, 2), (3, 3, 1, 1, 0, 2)]))
    suite.add("02_tiny", "k_gt_n", format_cases([(3, 4, 1, 2, 3, 10), (3, 20, 5, 1, 1, 10), (19, 20, 3, 5, 7, 100)]))
    suite.add("02_tiny", "zeros_and_fixed", format_cases([(10, 3, 0, 1, 0, 100), (10, 3, 5, 1, 0, 100), (50, 20, 1, 1, 0, 2)]))

    suite.add("03_boundary", "all_mins", format_cases([
        (3, 3, 0, 1, 1, 1),
        (3, 3, 0, 1000000, 1, 1),
        (3, 3, 0, 1, 1000000, 1),
    ]))
    suite.add("03_boundary", "n_eq_k_20", format_cases([(20, 20, 1, 1, 1, 21), (20, 20, 1, 2, 1, 1000000)]))
    suite.add("03_boundary", "n_eq_k_minus_1", format_cases([(19, 20, 999999, 1000000, 1000000, 1000000)]))
    suite.add("03_boundary", "max_a_b_c_m", format_cases([
        (1000000000, 20, 999999, 1000000, 1000000, 1000000),
        (1000000000, 3, 999999, 999999, 999999, 1000000),
    ]))
    suite.add("03_boundary", "cycle_len_1_and_2", format_cases([
        (1000000000, 20, 1, 1, 0, 1000000),
        (1000000000, 20, 999999, 1, 0, 1000000),
        (1000000000, 20, 0, 999999, 1, 1000000),
    ]))
    suite.add("03_boundary", "exact_one_full_cycle", format_cases([
        (100000, 10, 0, 1, 1, 100000),
        (100001, 10, 0, 1, 1, 100000),
        (99999, 10, 0, 1, 1, 100000),
    ]))

    suite.add("04_structured", "constant_ones", format_cases([(1000, 5, 1, 1, 0, 2), (1000000, 15, 1, 1, 0, 10)]))
    suite.add("04_structured", "alternating_0_1", format_cases([(1000, 3, 0, 1, 1, 2), (1000000, 20, 0, 1, 1, 2)]))
    suite.add("04_structured", "arithmetic_seq", format_cases([(10000, 7, 1, 1, 1, 1000), (10000, 7, 5, 1, 3, 1000)]))
    suite.add("04_structured", "power_of_two_full", format_cases([(500000, 12, 3, 5, 7, 1024), (500000, 12, 3, 5, 7, 65536)]))
    suite.add("04_structured", "long_tail_short_cycle", format_cases([
        (5000, 6, 1, 2, 0, 65536),
        (1000000, 10, 1, 2, 0, 1 << 19),
    ]))
    suite.add("04_structured", "prime_mod_zero_hits", format_cases([
        (100000, 8, 0, 2, 1, 997),
        (100000, 8, 100, 3, 1, 1009),
    ]))

    suite.add("05_adversarial", "many_prime_cycles_b1", format_cases([
        (1000000000 - i * 17, 20, i * 13 + 1, 1, 99991 + i * 2, 999983)
        for i in range(30)
    ]))
    suite.add("05_adversarial", "exact_half_remainder", format_cases([
        (1000000000 - 500000 + i, 20, i, 1, 1, 999999 - 2 * i)
        for i in range(15)
    ]))
    suite.add("05_adversarial", "small_r_and_large_r", format_cases([
        (1000000000 - 1, 20, 0, 1, 1, 1000000),
        (1000000001 - 1000000, 20, 0, 1, 1, 1000000),
        (999999999, 20, 1, 1, 1, 999983),
    ]))
    suite.add("05_adversarial", "tail_just_before_repeat", format_cases([
        (25, 4, 1, 2, 0, 1 << 18),
        (30, 5, 3, 2, 0, 1 << 18),
    ]))

    def make_random(rng, per_seed: int) -> str:
        cases = []
        for idx in range(per_seed):
            if idx >= 30:
                _ = rng.randint(3, 1000000000)
                continue
            bucket = idx % 6
            if bucket == 0:
                m = rng.randint(1, 20)
                n = rng.randint(3, 60)
                k = rng.randint(3, 20)
            elif bucket == 1:
                m = rng.randint(2, 500)
                n = rng.randint(3, 2000)
                k = rng.randint(3, 20)
            elif bucket == 2:
                m = rng.randint(50, 5000)
                n = rng.randint(1000, 1000000000)
                k = rng.randint(3, 20)
            elif bucket == 3:
                m = rng.randint(5000, 100000)
                n = rng.randint(3, 1000000000)
                k = rng.randint(3, 20)
            elif bucket == 4:
                m = rng.randint(2, 1000000)
                n = rng.randint(3, 250)
                k = rng.randint(3, 20)
            else:
                m = rng.randint(1, 1000)
                n = rng.randint(3, 1000000000)
                k = rng.randint(3, 15)
            a = rng.randint(0, m - 1)
            b = rng.randint(1, 1000000)
            c = rng.randint(1, 1000000)
            cases.append((n, k, a, b, c, m))
        return format_cases(cases)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    for m_val in (1, 2, 3):
        rows = []
        for a_val in range(m_val):
            for b_val in (1, 2):
                for c_val in (1, 2):
                    rows.append((4, 3, a_val, b_val, c_val, m_val))
                    rows.append((5, 3, a_val, b_val, c_val, m_val))
        suite.add("07_exhaustive", f"m{m_val}_part1", format_cases(rows[:20]))
        if len(rows) > 20:
            suite.add("07_exhaustive", f"m{m_val}_part2", format_cases(rows[20:]))
    extra_rows = []
    for n_val in (3, 4, 5, 6):
        for k_val in (3, 4, 5):
            extra_rows.append((n_val, k_val, 1, 2, 1, 4))
    suite.add("07_exhaustive", "nk_grid_m4", format_cases(extra_rows))
    suite.add("07_exhaustive", "m3_k4_n6", format_cases([
        (6, 4, a_val, b_val, c_val, 3)
        for a_val in range(3)
        for b_val in (1, 2, 3)
        for c_val in (1, 2, 3)
    ][:27]))

    suite.add("08_max_input", "max_bytes_30_cases", format_cases([
        (1000000000, 20, 999999 - i, 999999 - (i % 5) * 4, 999997 - i * 2, 1000000)
        if i % 3 != 0
        else (1000000000, 20, 999999 - i, 1000000, 1000000, 1000000)
        for i in range(30)
    ]))

    max_out_cases = []
    for i in range(30):
        n = 1000000000 - i * 31
        k = 19 if i % 2 == 0 else 20
        a = 100000 + i * 777
        b = 1
        c = 99991 + i * 10
        m = 999983
        while solve_case(n, k, a, b, c, m) < 100000000:
            n -= 1
        max_out_cases.append((n, k, a, b, c, m))
    suite.add("09_max_output", "max_digits_30_cases", format_cases(max_out_cases))

    suite.add(
        "10_format",
        "blank_lines",
        "\n2\n\n4 3 1 2 2 191\n\n10 5 1 113 157 999991\n\n",
        raw=True,
        expected="1228\n328836201\n",
    )
    suite.add(
        "10_format",
        "extra_spaces",
        "  2   \n   4   3   1   2   2   191   \n   10   5   1   113   157   999991  \n",
        raw=True,
        expected="1228\n328836201\n",
    )
    suite.add(
        "10_format",
        "crlf_sample",
        "2\r\n4 3 1 2 2 191\r\n10 5 1 113 157 999991\r\n",
        raw=True,
        expected="1228\n328836201\n",
    )

    suite.add("11_state", "repeated_identical_30", format_cases([(4, 3, 1, 2, 2, 191)] * 30))
    suite.add("11_state", "zero_between_large", format_cases([
        (1000000000, 20, 1, 1, 1, 1000000),
        (3, 20, 0, 1, 1, 1),
        (1000000000, 20, 1, 1, 1, 1000000),
        (10, 5, 1, 113, 157, 999991),
        (5, 3, 0, 1, 0, 100),
        (4, 3, 1, 2, 2, 191),
    ]))
    suite.add("11_state", "increasing_then_decreasing_m", format_cases([
        (100000, 10, 1, 1, 1, 50),
        (100000, 15, 2, 1, 3, 500),
        (100000, 20, 3, 1, 7, 50000),
        (100000, 5, 4, 1, 11, 500),
        (100000, 3, 5, 1, 13, 50),
    ]))

    suite.add("12_numeric", "max_product_bx_plus_c", format_cases([
        (1000000000, 20, 999998, 999999, 999999, 999999),
        (1000000000, 20, 999999, 1000000, 999999, 1000000),
        (1000000000, 20, 999982, 999983, 1000000, 999983),
    ]))
    suite.add("12_numeric", "high_constant_power_mod", format_cases([
        (1000000000, 20, 999999, 1, 0, 1000000),
        (999999999, 19, 999998, 1, 0, 1000000),
        (1000000000, 20, 500000, 1, 0, 1000000),
    ]))
    suite.add("12_numeric", "mod_prime_boundaries", format_cases([
        (1000000000, 20, 1, 1, 1, 999983),
        (1000000000, 20, 1, 1, 1, 1000000),
        (1000000000, 20, 1, 1, 1, 999979),
    ]))
    suite.add("12_numeric", "huge_q_small_lam", format_cases([
        (1000000000, 20, 1, 1, 1, 2),
        (1000000000, 20, 1, 1, 1, 3),
        (1000000000, 20, 2, 1, 0, 1000000),
    ]))

    long_run_primes = find_large_primes(999983, 15)
    long_run_cases = []
    for idx, prime in enumerate(long_run_primes):
        prim = find_primitive_root(prime)
        c_val = 100003 + idx * 773
        a_val = 1234 + idx * 99
        fixed = (c_val * pow(1 - prim, -1, prime)) % prime
        if a_val == fixed:
            a_val = (a_val + 1) % prime
        n_val = 1000000000 - (prime // 2) - idx * 17
        long_run_cases.append((n_val, 20, a_val, prim, c_val, prime))
    for idx, prime in enumerate(long_run_primes):
        c_val = 500009 + idx * 997
        a_val = 4321 + idx * 131
        n_val = 1000000000 - (prime // 2) - idx * 29
        long_run_cases.append((n_val, 20, a_val, 1, c_val, prime))
    suite.add("13_long_run", "thirty_full_cycles_max_k", format_cases(long_run_cases))

    suite.add("14_extreme", "all_max_combined", format_cases([
        (1000000000 - i * 10007, 20, 999999 - i * 13, 1, 999997 - i * 2, 1000000)
        for i in range(30)
    ]))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n4 3 1 2 2 191\n10 5 1 113 157 999991",
        raw=True,
        expected="1228\n328836201\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "002\n0004 03 001 002 002 000191\n0000010 005 0001 00113 00157 0999991\n",
        raw=True,
        expected="1228\n328836201\n",
    )
    suite.add(
        "15_envelope",
        "tabs_and_trailing_spaces",
        "2\t \n4\t3\t1\t2\t2\t191  \t\n10\t5\t1\t113\t157\t999991\t",
        raw=True,
        expected="1228\n328836201\n",
    )
    suite.add(
        "15_envelope",
        "crlf_blank_only_sep",
        "2\r\n   \t  \r\n4 3 1 2 2 191\r\n\t\r\n10 5 1 113 157 999991   \r\n   ",
        raw=True,
        expected="1228\n328836201\n",
    )

    suite.skip(
        "16_recursion",
        "The input specifies six integers per test case for a regular n-gon LCG with no tree, graph, or recursive structure.",
    )

    suite.add("17_memory", "max_table_30_mod_1e6", format_cases([
        (999999999 - i * 33333, 20, i * 31337 % 1000000, 1, 100003 + i * 2, 1000000)
        for i in range(30)
    ]))

    suite.skip(
        "18_precision",
        "All inputs, intermediate LCG values, and polygon counts modulo 1000000007 are exact integers with no floating-point arithmetic.",
    )

    suite.add("19_collision", "same_bucket_masks_and_states", format_cases([
        (1000000000 - (i % 2) * 500000, 20, 7, 1, 1, 1000000)
        for i in range(30)
    ]))

    suite.add("20_heuristic_trap", "cycle_zero_and_nk_traps", format_cases([
        (1000000000, 20, 0, 2, 1, 1000000),
        (1000000000, 20, 1, 2, 1, 1000000),
        (1000000000, 20, 1, 3, 1, 999983),
        (10, 11, 5, 1, 1, 100),
        (10, 10, 0, 1, 1, 10),
        (100000, 5, 1, 2, 0, 1 << 16),
    ]))

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    print(
        f"SWARM generated {report['case_count']} cases "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
