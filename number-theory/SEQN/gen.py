#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def factor_mod(modulus):
    factors = []
    divisor = 2
    rem = modulus
    while divisor * divisor <= rem:
        if rem % divisor == 0:
            exponent = 0
            while rem % divisor == 0:
                rem //= divisor
                exponent += 1
            factors.append((divisor, exponent))
        divisor += 1
    if rem > 1:
        factors.append((rem, 1))
    return factors


def factorial_mod_pe(value, prime, exponent, prefix, full_block):
    pe = prime ** exponent
    if value == 0:
        return 1, 0
    sub_val, sub_cnt = factorial_mod_pe(value // prime, prime, exponent, prefix, full_block)
    blocks, rem = divmod(value, pe)
    block_val = pow(full_block, blocks, pe)
    combined = (block_val * prefix[rem]) % pe
    return (combined * sub_val) % pe, sub_cnt + (value // prime)


def count_p(val, prime):
    total = 0
    while val >= prime:
        val //= prime
        total += val
    return total


def comb_mod_pe(n, k, prime, exponent):
    if k == 0 or k == n:
        return 1
    if count_p(n, prime) - count_p(k, prime) - count_p(n - k, prime) >= exponent:
        return 0
    pe = prime ** exponent
    prefix = [1] * pe
    for i in range(1, pe):
        prefix[i] = (prefix[i - 1] * (i if i % prime != 0 else 1)) % pe
    full_block = prefix[pe - 1]
    fn, cn = factorial_mod_pe(n, prime, exponent, prefix, full_block)
    fk, ck = factorial_mod_pe(k, prime, exponent, prefix, full_block)
    fr, cr = factorial_mod_pe(n - k, prime, exponent, prefix, full_block)
    exp_diff = cn - ck - cr
    if exp_diff >= exponent:
        return 0
    denom = (fk * fr) % pe
    val = (fn * pow(denom, -1, pe)) % pe
    return (val * pow(prime, exp_diff, pe)) % pe


def derangement_mod(r, modulus):
    if modulus == 1:
        return 0
    cycles, tail = divmod(r, modulus)
    if tail == 0:
        ans = 1
    elif tail == 1:
        ans = 0
    else:
        prev2 = 1
        prev1 = 0
        for i in range(2, tail + 1):
            prev2, prev1 = prev1, ((i - 1) * (prev2 + prev1)) % modulus
        ans = prev1
    if (cycles * modulus) & 1:
        ans = (-ans) % modulus
    return ans


_DERANGE_CACHE = {}


def derangement_mod_cached(r, modulus):
    if modulus == 1:
        return 0
    cycles, tail = divmod(r, modulus)
    arr = _DERANGE_CACHE.get(modulus)
    if arr is None:
        if len(_DERANGE_CACHE) >= 8:
            _DERANGE_CACHE.clear()
        arr = [0] * modulus
        arr[0] = 1
        if modulus > 1:
            arr[1] = 0
        for i in range(2, modulus):
            arr[i] = ((i - 1) * (arr[i - 1] + arr[i - 2])) % modulus
        _DERANGE_CACHE[modulus] = arr
    ans = arr[tail]
    if (cycles * modulus) & 1:
        ans = (-ans) % modulus
    return ans


def solve_case(n, k, m):
    if m == 1:
        return 0
    if k == n:
        return 1
    if n - k == 1:
        return 0
    acc = 0
    cur_mod = 1
    for prime, exponent in factor_mod(m):
        pe = prime ** exponent
        c_val = comb_mod_pe(n, k, prime, exponent)
        if c_val == 0:
            residue = 0
        else:
            residue = (c_val * derangement_mod_cached(n - k, pe)) % pe
        diff = (residue - acc) % pe
        inv = pow(cur_mod % pe, -1, pe)
        acc = acc + cur_mod * ((diff * inv) % pe)
        cur_mod *= pe
    return acc % m


def oracle(text):
    tokens = text.split()
    total = int(tokens[0])
    out_lines = []
    idx = 1
    for case_no in range(1, total + 1):
        n = int(tokens[idx])
        k = int(tokens[idx + 1])
        m = int(tokens[idx + 2])
        idx += 3
        out_lines.append(f"Case {case_no}: {solve_case(n, k, m)}")
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def brute_rencontres(n, k, m):
    count = 0
    for perm in itertools.permutations(range(n)):
        fixed = sum(1 for i, val in enumerate(perm) if i == val)
        if fixed == k:
            count += 1
    return count % m


def self_check():
    for n in range(1, 8):
        for k in range(0, n + 1):
            for m in (1, 2, 3, 4, 6, 8, 9, 12, 37):
                assert solve_case(n, k, m) == brute_rencontres(n, k, m), (n, k, m)
    exact_d = [1, 0]
    for i in range(2, 120):
        exact_d.append((i - 1) * (exact_d[i - 1] + exact_d[i - 2]))
    for m in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 25, 32):
        for r in range(0, 120):
            assert derangement_mod(r, m) == exact_d[r] % m, (r, m)
    assert solve_case(331105236, 82934100, 3711) == 2622
    assert solve_case(1000000000, 1000000000, 1) == 0


def format_cases(rows):
    return f"{len(rows)}\n" + "\n".join(f"{n} {k} {m}" for n, k, m in rows)


def top_primes(count, upper=100000):
    sieve = [True] * (upper + 1)
    sieve[0] = False
    sieve[1] = False
    p = 2
    while p * p <= upper:
        if sieve[p]:
            for mult in range(p * p, upper + 1, p):
                sieve[mult] = False
        p += 1
    primes = [i for i in range(upper, 1, -1) if sieve[i]]
    return primes[:count]


def build_suite():
    self_check()
    suite = Suite(
        "SEQN",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=14504,
        max_output_bytes=7892,
    )
    suite.skip("17_memory", "Uses constant-size arrays independent of n <= 10^9 and m <= 10^5, so no memory-scaling limit exists.")
    suite.skip("19_collision", "No hash table or string keying is used; all lookups operate on direct integer remainders.")
    suite.skip("20_heuristic_trap", "Exact algebraic modular counting problem with no greedy choice or optimization objective.")

    suite.sample("3\n3 0 7\n3 3 3\n331105236 82934100 3711\n")

    suite.add("02_tiny", "n1_k0_m1", format_cases([(1, 0, 1)]))
    suite.add("02_tiny", "n1_k0_m2", format_cases([(1, 0, 2)]))
    suite.add("02_tiny", "n1_k1_m2", format_cases([(1, 1, 2)]))
    suite.add("02_tiny", "n2_all", format_cases([(2, 0, 5), (2, 1, 5), (2, 2, 5), (2, 0, 1), (2, 2, 1)]))
    suite.add("02_tiny", "n3_small_mods", format_cases([(3, k, m) for k in range(4) for m in (1, 2, 3, 4, 6)]))
    suite.add("02_tiny", "m_equals_1_sweep", format_cases([(1, 0, 1), (2, 1, 1), (10, 5, 1), (1000000000, 0, 1), (1000000000, 999999999, 1)]))
    suite.add("02_tiny", "k_equals_n_minus_1", format_cases([(n, n - 1, m) for n in (1, 2, 3, 10, 1000000000) for m in (1, 2, 7, 99991)]))

    suite.add("03_boundary", "extremes", format_cases([
        (1000000000, 0, 100000),
        (1000000000, 1000000000, 100000),
        (1000000000, 999999999, 100000),
        (1000000000, 999999998, 100000),
        (1000000000, 1, 99991),
        (1000000000, 0, 99991),
        (1000000000, 999999998, 99991),
        (999999999, 0, 1),
        (99999, 0, 99991),
        (99991, 0, 99991),
        (99992, 0, 99991),
        (99991, 1, 99991),
        (199982, 99991, 99991),
        (65536, 0, 65536),
        (65535, 32768, 65536),
        (97969, 48984, 97969),
    ]))
    suite.add("03_boundary", "prime_powers", format_cases([
        (1000000000, 333333333, 2),
        (1000000000, 333333333, 4),
        (1000000000, 333333333, 8),
        (1000000000, 333333333, 16),
        (1000000000, 333333333, 32),
        (1000000000, 333333333, 65536),
        (1000000000, 123456789, 59049),
        (1000000000, 123456789, 78125),
        (1000000000, 123456789, 97969),
        (1000000000, 123456789, 9604),
        (1000000000, 123456789, 60000),
        (1000000000, 123456789, 99999),
        (1000000000, 123456789, 100000),
    ]))
    suite.add("03_boundary", "derange_period_even_odd", format_cases([
        (m * t + s, 0, m)
        for m in (2, 4, 8, 3, 9, 6, 12)
        for t in (0, 1, 2, 3)
        for s in (0, 1, 2)
    ]))
    suite.add("03_boundary", "prime_half_wilson", format_cases([
        (p, p // 2, p) for p in (2, 3, 5, 7, 11, 13, 97, 997, 9973, 99991)
    ] + [
        (p - 1, (p - 1) // 2, p) for p in (3, 5, 7, 11, 97, 997, 9973, 99991)
    ]))
    suite.add("03_boundary", "prime_power_zero_and_unit", format_cases([
        (p ** e, p ** (e - 1), p ** e)
        for p, e in ((2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (5, 2), (5, 3), (7, 2), (313, 2))
    ] + [
        (p ** e - 1, p ** e - 2, p ** e)
        for p, e in ((2, 3), (2, 4), (3, 3), (5, 3), (7, 2))
    ]))

    suite.add("04_structured", "fixed_m_sweep", format_cases([
        (100000 + i * 17, i * 13, 30030) for i in range(60)
    ]))
    suite.add("04_structured", "k_zero_and_n", format_cases([
        (1000000000 - i, 0 if i % 2 == 0 else 1000000000 - i, 99991 - i * 2) for i in range(40)
    ]))
    suite.add("04_structured", "lucas_borrows_zero", format_cases([
        (1000000000, 999999990 - i, 99991) for i in range(25)
    ]))

    worst_primes = top_primes(500)
    adv_rows = []
    for p in worst_primes:
        n_val = (1000000000 // p) * p - 1
        k_val = 0
        adv_rows.append((n_val, k_val, p))
    suite.add("05_adversarial", "500_distinct_primes_k0", format_cases(adv_rows))

    adv_mid_rows = []
    for idx, p in enumerate(worst_primes):
        top = 1000000000 // p
        n_val = top * p + (p - 1)
        if n_val > 1000000000:
            n_val -= p
        k_val = (idx % max(1, top)) * p + (idx % 7)
        if k_val > n_val:
            k_val = 0
        adv_mid_rows.append((n_val, k_val, p))
    suite.add("05_adversarial", "500_distinct_primes_both", format_cases(adv_mid_rows))

    def make_random_block(rng, per_seed):
        rows = []
        for _ in range(per_seed):
            n_val = rng.randint(1, 1000000000)
            mode = rng.randint(0, 4)
            if mode == 0:
                k_val = 0
            elif mode == 1:
                k_val = n_val
            elif mode == 2:
                k_val = rng.randint(0, min(n_val, 50))
            else:
                k_val = rng.randint(0, n_val)
            m_val = rng.randint(1, 100000)
            rows.append((n_val, k_val, m_val))
        return format_cases(rows)

    suite.random_cases(make_random_block, seeds=32, per_seed=25)

    exh_rows = []
    for n_val in range(1, 7):
        for k_val in range(0, n_val + 1):
            for m_val in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10):
                exh_rows.append((n_val, k_val, m_val))
    suite.add("07_exhaustive", "n1_to_6_m1_to_10", format_cases(exh_rows))
    suite.add("07_exhaustive", "n7_all_k_m12_16_25", format_cases([
        (7, k_val, m_val) for k_val in range(8) for m_val in (12, 16, 25, 27, 49)
    ]))

    max_in_rows = [
        (1000000000 - i, 500000000 + i * 17, 100000 - (i % 1000))
        for i in range(500)
    ]
    suite.add("08_max_input", "t500_max_digits", format_cases(max_in_rows))

    max_out_rows = []
    cur_p = 99991
    cand_n = 999999999
    while len(max_out_rows) < 500:
        while True:
            val = solve_case(cand_n, 0, cur_p)
            if val >= 10000:
                max_out_rows.append((cand_n, 0, cur_p))
                cand_n -= 1
                break
            cand_n -= 1
    suite.add("09_max_output", "t500_5digit_answers", format_cases(max_out_rows))

    suite.add(
        "10_format",
        "blanks_and_spaces",
        "\n  4  \n\n  3\t0   7 \n  3   3\t\t3\n   331105236    82934100   3711   \n\n 10  0   97 \n\n",
        raw=True,
    )

    state_rows = [(3, 0, 7), (100, 0, 1), (1000000000, 1000000000, 99991), (10, 2, 1000), (1, 0, 100000), (100, 50, 97)] * 20
    suite.add("11_state", "repeated_mixed", format_cases(state_rows))

    suite.add("12_numeric", "int64_boundaries", format_cases([
        (1000000000, 0, 99999),
        (1000000000, 1, 99999),
        (1000000000, 500000000, 100000),
        (1000000000, 500000000, 99991),
        (999999937, 499999968, 99991),
        (999999999, 999999999, 100000),
        (1000000000, 2, 99991),
        (999999999, 0, 99989),
        (999999999, 3, 99971),
        (1000000000, 499999999, 97969),
        (1000000000, 100000, 100000),
        (1000000000, 99999, 99991),
    ]))

    long_rows = [(1000000000 - i, 123456789 + i, worst_primes[i % 100]) for i in range(500)]
    suite.add("13_long_run", "t500_prime_mix", format_cases(long_rows))

    ext_rows = []
    for idx, p in enumerate(worst_primes):
        n_val = 1000000000 - (idx % 3)
        k_val = 400000000 + idx * 97
        ext_rows.append((n_val, k_val, p))
    suite.add("14_extreme", "t500_full_combined", format_cases(ext_rows))

    suite.add(
        "15_envelope",
        "crlf_leading_zeros_no_eof_nl",
        "003\r\n003\t000 007  \r\n  003   003\t003\r\n000331105236\t082934100 003711",
        raw=True,
    )

    suite.add("16_recursion", "deep_2adic_3adic", format_cases([
        (1000000000, 333333333, 65536),
        (1000000000, 500000000, 65536),
        (999999999, 444444444, 65536),
        (1000000000, 111111111, 59049),
        (999999999, 333333333, 59049),
        (1000000000, 200000000, 78125),
        (999999999, 250000000, 98304),
        (1000000000, 500000000, 99968),
    ]))

    suite.add("18_precision", "multi_factor_crt_chains", format_cases([
        (1000000000, 412345678, 30030),
        (1000000000, 412345678, 60060),
        (1000000000, 412345678, 90090),
        (1000000000, 412345678, 99960),
        (1000000000, 412345678, 96990),
        (987654321, 123456789, 2 * 3 * 5 * 7 * 11 * 13),
        (987654321, 123456789, 4 * 9 * 25 * 49),
        (987654321, 123456789, 8 * 27 * 5 * 7 * 11),
        (987654321, 123456789, 32 * 3125),
        (987654321, 123456789, 97969),
        (987654321, 123456789, 99999),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
