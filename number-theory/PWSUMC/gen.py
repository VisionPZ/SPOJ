#!/usr/bin/env python3
"""Independent oracle and level-2 hard-case generator for SPOJ PWSUMC."""
from __future__ import annotations

import itertools
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_LINES = 100_000
MAX_INPUT_BYTES = 2_100_000
MAX_OUTPUT_BYTES = 1_000_000
MAX_VAL = 1_000_000_000
BIG_PRIMES = (
    999999937, 999999929, 999999893, 999999883, 999999797,
    999999761, 999999757, 999999751, 999999739, 999999733,
)
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while (d & 1) == 0:
        d >>= 1
        s += 1
    for a in (2, 3, 5, 7, 11):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def sample_log_uniform_prime(rng: random.Random, lo: int = 2, hi: int = MAX_VAL) -> int:
    lo_l = math.log(lo)
    hi_l = math.log(hi)
    while True:
        x = int(math.exp(rng.uniform(lo_l, hi_l)))
        if x <= 2:
            return 2
        if x > hi:
            x = hi
        if (x & 1) == 0:
            x += 1
        while x <= hi and not is_prime(x):
            x += 2
        if x <= hi:
            return x


def power_sum_mod(n: int, k: int, p: int) -> int:
    if p == 2:
        return ((n + 1) >> 1) & 1
    e = k % (p - 1)
    if e == 0:
        return (n - n // p) % p
    q = n % p
    if q == 0 or q == p - 1:
        return 0
    alt = p - 1 - q
    if alt < q:
        r = alt
        negate = (e & 1) == 0
    else:
        r = q
        negate = False
    if r == 0:
        return 0
    if (e & 1) == 0 and r == ((p - 1) >> 1):
        return 0
    if r == 1:
        ans = 1
    elif r == 2:
        ans = (1 + pow(2, e, p)) % p
    elif r <= e + 2 or e + 1 >= p:
        total = 0
        for i in range(1, r + 1):
            total += pow(i, e, p)
        ans = total % p
    else:
        deg = e + 1
        y = [0] * (deg + 1)
        run = 0
        for i in range(1, deg + 1):
            run = (run + pow(i, e, p)) % p
            y[i] = run
        fact = [1] * (deg + 1)
        for i in range(1, deg + 1):
            fact[i] = fact[i - 1] * i % p
        inv_fact = [1] * (deg + 1)
        inv_fact[deg] = pow(fact[deg], p - 2, p)
        for i in range(deg, 0, -1):
            inv_fact[i - 1] = inv_fact[i] * i % p
        pref = [1] * (deg + 2)
        for i in range(deg + 1):
            pref[i + 1] = pref[i] * (r - i) % p
        suff = [1] * (deg + 2)
        for i in range(deg, -1, -1):
            suff[i] = suff[i + 1] * (r - i) % p
        acc = 0
        for i in range(deg + 1):
            term = y[i] * pref[i] % p * suff[i + 1] % p
            term = term * inv_fact[i] % p * inv_fact[deg - i] % p
            if ((deg - i) & 1) == 1:
                acc = (acc - term) % p
            else:
                acc = (acc + term) % p
        ans = acc
    if negate and ans != 0:
        ans = p - ans
    return ans


def oracle(text: str) -> str:
    tokens = text.split()
    out_lines = []
    k = 0
    for idx in range(0, len(tokens) - 1, 2):
        k += 1
        n = int(tokens[idx])
        p = int(tokens[idx + 1])
        out_lines.append(str(power_sum_mod(n, k, p)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def fmt(pairs) -> str:
    return "\n".join(f"{n} {p}" for n, p in pairs) + "\n"


def make_random_block(rng: random.Random, count: int) -> str:
    pairs = []
    for _ in range(count):
        if rng.random() < 0.25:
            p = rng.choice(SMALL_PRIMES)
            n = rng.randint(1, MAX_VAL)
        elif rng.random() < 0.5:
            p = sample_log_uniform_prime(rng, 2, 1000)
            n = rng.randint(1, MAX_VAL)
        else:
            p = sample_log_uniform_prime(rng, 2, MAX_VAL)
            if rng.random() < 0.5:
                r = rng.randint(0, 6)
                n = p - r if rng.random() < 0.5 else p + r
                if n <= 0:
                    n = 1
                if n > MAX_VAL:
                    n = MAX_VAL - r
            else:
                n = rng.randint(1, MAX_VAL)
        pairs.append((n, p))
    return fmt(pairs)


def make_max_lines(offset_fn) -> str:
    lines = []
    for k in range(1, MAX_LINES + 1):
        p = BIG_PRIMES[(k - 1) % len(BIG_PRIMES)]
        n = offset_fn(k, p)
        lines.append(f"{n} {p}")
    return "\n".join(lines) + "\n"


def build_suite() -> Suite:
    suite = Suite(
        "PWSUMC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2 5\n3 7\n2 13")

    suite.add("02_tiny", "single_p2_n1", "1 2")
    suite.add("02_tiny", "single_p2_n2", "2 2")
    suite.add("02_tiny", "single_p3_n1", "1 3")
    suite.add("02_tiny", "single_p3_n2", "2 3")
    suite.add("02_tiny", "single_p5_n1", "1 5")
    suite.add("02_tiny", "single_p_big_n1", f"1 {BIG_PRIMES[0]}")

    suite.add("03_boundary", "n_one_and_max", fmt([
        (1, 2), (MAX_VAL, 2), (1, 3), (MAX_VAL, 3),
        (1, 5), (MAX_VAL, 5), (1, 7), (MAX_VAL, 7),
        (1, BIG_PRIMES[0]), (MAX_VAL, BIG_PRIMES[0]),
        (BIG_PRIMES[0], BIG_PRIMES[0]), (BIG_PRIMES[0] - 1, BIG_PRIMES[0]),
        (BIG_PRIMES[0] + 1, BIG_PRIMES[0]), (BIG_PRIMES[0] - 2, BIG_PRIMES[0]),
    ]))
    suite.add("03_boundary", "power_1_to_10", fmt([
        (123456789, 1000000007 if p == 0 else p)
        for p in (999999937, 999999929, 999999893, 999999883, 999999797,
                  999999761, 999999757, 999999751, 999999739, 999999733)
    ]))
    suite.add("03_boundary", "half_p_even_odd", fmt([
        ((p - 1) // 2, p) for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 999999937, 999999929)
    ]))

    suite.add("04_structured", "all_p2", fmt([(i * 137 + 1, 2) for i in range(1, 41)]))
    suite.add("04_structured", "all_p3", fmt([(i * 199 + 2, 3) for i in range(1, 41)]))
    suite.add("04_structured", "all_p5", fmt([(i * 251 + 3, 5) for i in range(1, 41)]))
    suite.add("04_structured", "all_equal_max_prime", fmt([(100000, BIG_PRIMES[0]) for _ in range(80)]))
    suite.add("04_structured", "ascending_primes", fmt([(10**9 - idx, p) for idx, p in enumerate(SMALL_PRIMES)]))
    suite.add("04_structured", "descending_primes", fmt([(idx + 1, p) for idx, p in enumerate(reversed(SMALL_PRIMES))]))

    suite.add("05_adversarial", "lagrange_fast_160", fmt([(500000, BIG_PRIMES[0]) for _ in range(160)]))
    suite.add("05_adversarial", "lagrange_odd_even_mix", fmt([
        (BIG_PRIMES[0] - 500000 - i, BIG_PRIMES[i % 5]) for i in range(180)
    ]))
    suite.add("05_adversarial", "direct_sum_crossover", fmt([
        (3 * ((i + 1) // 2) + (i % 5), BIG_PRIMES[0]) for i in range(1, 180)
    ]))
    suite.add("05_adversarial", "harmonic_p_minus_2", fmt(
        [(1, 3)] * 50 + [(26, 53)] + [(1, 3)] * 47 + [(49, 101)] + [(1, 3)] * 97 + [(98, 199)]
    ))
    rng_adv = random.Random(20269991)
    suite.add("05_adversarial", "challenge_mix_250", fmt([
        (rng_adv.randint(1, MAX_VAL), sample_log_uniform_prime(rng_adv, 2, MAX_VAL))
        for _ in range(250)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=45)

    for idx, (n, p) in enumerate(itertools.product((3, 4, 5, 6), (2, 3, 5))):
        suite.add("07_exhaustive", f"pair_{idx:02d}_n{n}_p{p}", f"{n} {p}")

    max_in_text = make_max_lines(lambda k, p: p - 2 if (k & 1) == 0 else p - 3)
    suite.add("08_max_input", "lines_100k_big_primes", max_in_text)

    max_out_text = make_max_lines(lambda k, p: p - 2 if (k & 1) == 0 else p + 2)
    suite.add("09_max_output", "lines_100k_near_p", max_out_text)

    suite.add("10_format", "spare_spaces_and_blanks", "\n  2   5  \n\n\t3\t7\n   2    13\n\n")
    suite.add("10_format", "multiple_pairs_per_line", "2 5 3 7 2 13 10 17 20 19\n")

    suite.add("11_state", "repeated_k_reset_check", fmt(
        [(BIG_PRIMES[0] - 1, BIG_PRIMES[0]), (BIG_PRIMES[0] - 2, BIG_PRIMES[0]),
         (BIG_PRIMES[0] - 3, BIG_PRIMES[0]), (1, 2)] * 50
    ))

    suite.add("12_numeric", "uint32_overflow_boundary", fmt([
        (MAX_VAL, 2), (MAX_VAL, 3), (MAX_VAL, 5), (MAX_VAL, 7),
        (MAX_VAL, 999999937), (MAX_VAL - 1, 999999929),
        (999999936, 999999937), (999999935, 999999937),
        (999999938, 999999937), (999999939, 999999937),
        (500000000, 999999937), (499999968, 999999937),
    ]))

    suite.add("13_long_run", "lines_100k_p2_p3_mix", "\n".join(
        f"{p - 1 - (k % 4) if (k & 1) else p + 1 + (k % 3)} {p}"
        for k in range(1, MAX_LINES + 1)
        for p in (BIG_PRIMES[(k * 3) % len(BIG_PRIMES)],)
    ) + "\n")

    suite.add("14_extreme", "lines_100k_max_n_max_p", "\n".join(
        f"{p + (1 if (k & 1) else -2)} {p}"
        for k in range(1, MAX_LINES + 1)
        for p in (BIG_PRIMES[(k * 7) % len(BIG_PRIMES)],)
    ) + "\n")

    suite.add("15_envelope", "crlf_leading_zeros_tabs", "0002\t0005  \r\n\r\n  00003   00007\t\r\n0000002 0000013   \r\n", raw=True)
    suite.add("15_envelope", "no_trailing_newline", "2 5\n3 7\n2 13", expected="3\n0\n9\n", raw=True)

    suite.skip("16_recursion", "iterative modular arithmetic only; no recursive graph or tree structure in statement")

    suite.add("17_memory", "lines_100k_flush_blocks", "\n".join(
        f"{p - 3} {p}" if k % 3 == 0 else f"{p + 1} {p}"
        for k in range(1, MAX_LINES + 1)
        for p in (BIG_PRIMES[(k + 2) % len(BIG_PRIMES)],)
    ) + "\n")

    suite.add("18_precision", "lagrange_m_64_to_70_edges", fmt([
        (200000 + i, BIG_PRIMES[0]) for i in range(145)
    ]))
    suite.add("18_precision", "mont_reduce_wide_max_p", fmt([
        (100000 + i * 7, BIG_PRIMES[i % len(BIG_PRIMES)]) for i in range(140)
    ]))

    suite.skip("19_collision", "no hashing, map, or key-collision structure in this numeric power-sum problem")

    suite.add("20_heuristic_trap", "fermat_exponent_and_sign", fmt([
        (4, 3), (4, 3), (5, 3), (5, 3),
        (5, 7), (5, 7), (6, 7), (6, 7),
        (10, 11), (10, 11), (9, 11), (9, 11),
        (999999935, 999999937), (999999935, 999999937),
        (999999934, 999999937), (999999934, 999999937),
    ]))

    return suite


def main() -> None:
    suite = build_suite()
    suite.write()


if __name__ == "__main__":
    main()
