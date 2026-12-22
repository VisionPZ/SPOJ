#!/usr/bin/env python3
from math import gcd
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 10**9
MAX_T = 10000
MAX_INPUT_BYTES = 6 + MAX_T * 22
MAX_OUTPUT_BYTES = MAX_T * 10


def sieve_primes(limit):
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0:2] = b"\x00\x00"
    bound = int(limit**0.5)
    for p in range(2, bound + 1):
        if flags[p]:
            flags[p * p : limit + 1 : p] = b"\x00" * ((limit - p * p) // p + 1)
    return [i for i, ok in enumerate(flags) if ok]


SMALL_PRIMES = sieve_primes(32000)
_FACTOR_CACHE = {}


def factor_counts(value):
    cached = _FACTOR_CACHE.get(value)
    if cached is not None:
        return cached
    rem = value
    out = {}
    for p in SMALL_PRIMES:
        if p * p > rem:
            break
        if rem % p == 0:
            exp = 0
            while rem % p == 0:
                rem //= p
                exp += 1
            out[p] = exp
    if rem > 1:
        out[rem] = out.get(rem, 0) + 1
    if len(_FACTOR_CACHE) < 120000:
        _FACTOR_CACHE[value] = out
    return out


def is_prime_int(value):
    if value < 2:
        return False
    for p in SMALL_PRIMES:
        if p * p > value:
            return True
        if value % p == 0:
            return value == p
    return True


def divisors_of(value):
    divs = [1]
    for p, exp in factor_counts(value).items():
        cur = []
        pe = 1
        for _ in range(exp + 1):
            for d in divs:
                cur.append(d * pe)
            pe *= p
        divs = cur
    divs.sort()
    return divs


def simulate_order(n, k):
    assert 2 <= k <= n and n % k == 0
    m = n // k
    deck = list(range(n))
    target = list(range(n))
    steps = 0
    while True:
        piles = [deck[(k - 1 - q) * m : (k - q) * m] for q in range(k)]
        nxt = []
        for r in range(m):
            for q in range(k):
                nxt.append(piles[q][r])
        deck = nxt
        steps += 1
        if deck == target:
            return steps
        assert steps <= n + 2


def solve_pair(n, k):
    if not (2 <= k <= n <= MAX_N and n % k == 0):
        raise ValueError(f"invalid pair ({n}, {k})")
    mod = n + 1
    if gcd(k, mod) != 1:
        return -1
    if k == n:
        return 2
    mod_factors = factor_counts(mod)
    totient = mod
    order_primes = set()
    for p, exp in mod_factors.items():
        totient = (totient // p) * (p - 1)
        if exp >= 2:
            order_primes.add(p)
        if p > 2:
            for q in factor_counts(p - 1):
                order_primes.add(q)
    order = totient
    for q in sorted(order_primes):
        while order % q == 0 and pow(k, order // q, mod) == 1:
            order //= q
    assert pow(k, order, mod) == 1
    for q in order_primes:
        if order % q == 0:
            assert pow(k, order // q, mod) != 1
    return order


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    t = int(tokens[0])
    assert len(tokens) == 1 + 2 * t
    lines = []
    idx = 1
    for _ in range(t):
        n = int(tokens[idx])
        k = int(tokens[idx + 1])
        idx += 2
        lines.append(str(solve_pair(n, k)))
    return "\n".join(lines) + "\n"


def format_case(pairs):
    assert 1 <= len(pairs) <= MAX_T
    lines = [str(len(pairs))]
    for n, k in pairs:
        lines.append(f"{n} {k}")
    return "\n".join(lines) + "\n"


def self_check():
    for n in range(2, 65):
        for k in divisors_of(n):
            if k < 2:
                continue
            sim = simulate_order(n, k)
            fast = solve_pair(n, k)
            assert sim == fast, f"mismatch at ({n}, {k}): sim={sim}, fast={fast}"
    assert oracle("3\n6 3\n4 2\n5 5\n") == "6\n4\n2\n"


def find_large_primes(count, start=MAX_N):
    primes = []
    cand = start if start % 2 == 1 else start - 1
    while len(primes) < count and cand > 2:
        if is_prime_int(cand):
            primes.append(cand)
        cand -= 2
    return primes


def find_max_output_pair():
    for p in find_large_primes(400, MAX_N):
        n = p - 1
        divs = [d for d in divisors_of(n) if d >= 2]
        for k in reversed(divs):
            if solve_pair(n, k) == n and len(str(n)) == 9:
                return n, k
        for k in divs:
            if solve_pair(n, k) == n and len(str(n)) == 9:
                return n, k
    raise RuntimeError("no 9-digit primitive-root pair found")


def random_pair(rng):
    mode = rng.randrange(5)
    if mode == 0:
        n = rng.randint(2, 500)
    elif mode == 1:
        n = rng.randint(501, 500000)
    elif mode == 2:
        base_n = rng.randint(10**7, MAX_N)
        n = base_n
    elif mode == 3:
        p = rng.choice([2, 3, 5, 7, 11, 13, 17, 19])
        n = p ** rng.randint(2, int(29 / (p.bit_length() * 0.6)))
        if n > MAX_N:
            n = rng.randint(2, MAX_N)
    else:
        a = rng.randint(100, 31622)
        b = rng.randint(2, MAX_N // a)
        n = a * b
    divs = [d for d in divisors_of(n) if d >= 2]
    k = rng.choice(divs)
    return n, k


def build_suite():
    self_check()
    suite = Suite(
        "CODESPTC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3\n6 3\n4 2\n5 5\n")

    suite.add("02_tiny", "min_case", format_case([(2, 2)]))
    suite.add("02_tiny", "small_primes_minus1", format_case([(3, 3), (4, 2), (4, 4), (5, 5)]))
    suite.add("02_tiny", "six_and_eight", format_case([(6, 2), (6, 3), (6, 6), (8, 2), (8, 4), (8, 8)]))
    suite.add("02_tiny", "twelve_and_sixteen", format_case([(12, 2), (12, 3), (12, 4), (12, 6), (12, 12), (16, 2), (16, 4), (16, 8), (16, 16)]))

    max_divs = [d for d in divisors_of(MAX_N) if d >= 2]
    suite.add("03_boundary", "max_n_all_divisors", format_case([(MAX_N, k) for k in max_divs]))
    suite.add("03_boundary", "k_equals_n_boundaries", format_case([(2, 2), (3, 3), (97, 97), (1000000, 1000000), (999999937, 999999937), (MAX_N - 1, MAX_N - 1), (MAX_N, MAX_N)]))
    suite.add("03_boundary", "k_equals_two_large", format_case([(2 * k, 2) for k in range(MAX_N // 2 - 200, MAX_N // 2 + 1)]))
    suite.add("03_boundary", "around_10201_threshold", format_case([(10200, 2), (10200, 102), (10200, 100), (10201, 101), (10202, 2), (10608, 2), (10608, 104)]))

    mersenne_pairs = []
    for e in range(2, 30):
        n = (1 << e) - 1
        for k in divisors_of(n):
            if k >= 2:
                mersenne_pairs.append((n, k))
                if len(mersenne_pairs) >= 120:
                    break
        if len(mersenne_pairs) >= 120:
            break
    suite.add("04_structured", "mersenne_moduli", format_case(mersenne_pairs))

    prime_power_pairs = []
    for p in [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 97, 101, 103, 997, 31583, 31601, 31607]:
        val = p * p
        while val <= MAX_N + 1:
            n = val - 1
            divs = [d for d in divisors_of(n) if d >= 2]
            prime_power_pairs.append((n, divs[0]))
            prime_power_pairs.append((n, divs[len(divs) // 2]))
            prime_power_pairs.append((n, divs[-1]))
            if val > (MAX_N + 1) // p:
                break
            val *= p
    suite.add("04_structured", "prime_power_moduli", format_case(prime_power_pairs))

    primorial_moduli = [6, 30, 210, 2310, 30030, 510510, 9699690, 223092870, 446185740, 892371480]
    primorial_pairs = []
    for m in primorial_moduli:
        n = m - 1
        divs = [d for d in divisors_of(n) if d >= 2]
        for k in (divs[:4] + divs[-3:]):
            primorial_pairs.append((n, k))
    suite.add("04_structured", "primorial_moduli", format_case(primorial_pairs))

    suite.add("04_structured", "all_equal_repeated", format_case([(999999936, 2)] * 250))

    asc_pairs = [(n, k) for n in range(100, 140) for k in divisors_of(n) if k >= 2][:200]
    suite.add("04_structured", "sorted_ascending", format_case(asc_pairs))
    suite.add("04_structured", "sorted_descending", format_case(list(reversed(asc_pairs))))

    big_primes = find_large_primes(300, MAX_N)
    suite.add("05_adversarial", "large_prime_moduli", format_case([(p - 1, 2) for p in big_primes]))

    near_sqrt_primes = [p for p in SMALL_PRIMES if 31000 <= p <= 31622]
    semiprime_pairs = []
    for i in range(len(near_sqrt_primes) - 1):
        p1 = near_sqrt_primes[i]
        p2 = near_sqrt_primes[i + 1]
        m = p1 * p2
        if m <= MAX_N + 1:
            n = m - 1
            divs = [d for d in divisors_of(n) if d >= 2]
            semiprime_pairs.append((n, divs[0]))
            semiprime_pairs.append((n, divs[len(divs) // 2]))
        sq = p1 * p1
        if sq <= MAX_N + 1:
            n = sq - 1
            divs = [d for d in divisors_of(n) if d >= 2]
            semiprime_pairs.append((n, divs[0]))
    suite.add("05_adversarial", "large_semiprimes_and_squares", format_case(semiprime_pairs))

    carmichael_moduli = [
        561, 1105, 1729, 2465, 2821, 6601, 8911, 10585, 15841, 29341,
        41041, 46657, 52633, 62745, 63973, 75361, 101101, 115921, 126217,
        162401, 172081, 188461, 252601, 278545, 294409, 314821, 334153,
        340561, 399001, 410041, 449065, 488881, 512461, 530881, 552721,
        656601, 658801, 670033, 748657, 825265, 838201, 852841, 997633,
    ]
    carmichael_pairs = []
    for m in carmichael_moduli:
        n = m - 1
        divs = [d for d in divisors_of(n) if d >= 2]
        carmichael_pairs.append((n, divs[0]))
        carmichael_pairs.append((n, divs[len(divs) // 2]))
    suite.add("05_adversarial", "carmichael_moduli", format_case(carmichael_pairs))

    psp_moduli = [341, 561, 645, 1105, 1387, 1729, 1905, 2047, 2465, 2701, 2821, 3277, 1373653, 25326001, 161304001, 960946321]
    psp_pairs = []
    for m in psp_moduli:
        n = m - 1
        divs = [d for d in divisors_of(n) if d >= 2]
        psp_pairs.append((n, divs[0]))
        psp_pairs.append((n, divs[min(1, len(divs) - 1)]))
    suite.add("05_adversarial", "strong_pseudoprimes", format_case(psp_pairs))

    pollard_traps = [101 * 101, 101 * 103, 103 * 103, 103 * 107, 107 * 107, 109 * 109, 1009 * 1009, 1009 * 1013, 10007 * 10009, 10009 * 10009]
    trap_pairs = []
    for m in pollard_traps:
        n = m - 1
        divs = [d for d in divisors_of(n) if d >= 2]
        trap_pairs.append((n, divs[0]))
        trap_pairs.append((n, divs[-1]))
    suite.add("05_adversarial", "pollard_small_prime_products", format_case(trap_pairs))

    def make_random_block(rng, per_seed):
        return format_case([random_pair(rng) for _ in range(per_seed)])

    suite.random_cases(make_random_block, seeds=32, per_seed=50)

    exhaustive = []
    for n in range(2, 65):
        for k in divisors_of(n):
            if k >= 2:
                exhaustive.append((n, k))
    suite.add("07_exhaustive", "all_pairs_n_le_64", format_case(exhaustive))

    suite.add("08_max_input", "max_t_max_nk", format_case([(MAX_N, MAX_N)] * MAX_T))

    max_out_n, max_out_k = find_max_output_pair()
    suite.add("09_max_output", "max_t_9digit_order", format_case([(max_out_n, max_out_k)] * MAX_T))

    suite.add("10_format", "blank_lines_and_spaces", "\n  4  \n\n   6   3  \n  4  2\n\n  5   5  \n  12   4  \n\n")
    suite.add("10_format", "single_line_spaces", "3   6 3   4 2   5 5\n")

    suite.add(
        "11_state",
        "interleaved_extremes",
        format_case(
            [
                (2, 2),
                (max_out_n, max_out_k),
                (6, 3),
                (MAX_N, 2),
                (MAX_N, MAX_N),
                (31607 * 31607 - 1, 2),
                (5, 5),
                (max_out_n, max_out_k),
                (4, 2),
                (999999936, 2),
            ]
            * 100
        ),
    )
    suite.add("11_state", "alternating_same_n_diff_k", format_case([(MAX_N, max_divs[i % len(max_divs)]) for i in range(1000)]))

    boundary_ns = [2**29 - 1, 2**29, 2**29 + 1, 3**18 - 1, 3**18, 5**12, 7**10, MAX_N - 1, MAX_N - 2, MAX_N - 3]
    boundary_pairs = []
    for n in boundary_ns:
        divs = [d for d in divisors_of(n) if d >= 2]
        boundary_pairs.append((n, divs[0]))
        if len(divs) > 1:
            boundary_pairs.append((n, divs[-1]))
    suite.add("12_numeric", "boundary_powers", format_case(boundary_pairs))
    suite.add("12_numeric", "largest_prime_neighbors", format_case([(p - 1, 2) for p in big_primes[:20]] + [(p, 2) for p in big_primes[:20] if p % 2 == 0] + [(p + 1, 2) for p in big_primes[:20] if p + 1 <= MAX_N]))
    suite.add("12_numeric", "big_k_divisors", format_case([(MAX_N, k) for k in max_divs[-20:]] + [(999999936, k) for k in [d for d in divisors_of(999999936) if d >= 2][-20:]]))

    long_primes = find_large_primes(MAX_T, MAX_N)
    suite.add("13_long_run", "max_t_distinct_large_primes", format_case([(p - 1, 2) for p in long_primes]))

    rng_semi = random.Random(20261337)
    pool_p = [p for p in SMALL_PRIMES if 25000 <= p <= 31622]
    semi_long = []
    while len(semi_long) < MAX_T:
        p1 = rng_semi.choice(pool_p)
        p2 = rng_semi.choice(pool_p)
        m = p1 * p2
        if m <= MAX_N + 1:
            n = m - 1
            divs = [d for d in divisors_of(n) if d >= 2]
            k = rng_semi.choice(divs[: min(6, len(divs))])
            semi_long.append((n, k))
    suite.add("13_long_run", "max_t_large_semiprimes", format_case(semi_long))

    extreme_pairs = []
    for p in find_large_primes(MAX_T, MAX_N):
        n = p - 1
        k = n // 2 if n % 2 == 0 else n
        extreme_pairs.append((n, k))
    suite.add("14_extreme", "max_t_large_n_large_k", format_case(extreme_pairs))

    env_crlf = "0003\r\n  0006\t0003  \r\n\r\n00004\t0002\r\n0005 0005   \r\n"
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_crlf, expected=oracle(env_crlf), raw=True)

    env_no_eof = "3\n6 3\n4 2\n5 5"
    suite.add("15_envelope", "no_trailing_newline", env_no_eof, expected=oracle(env_no_eof), raw=True)

    suite.skip("16_recursion", "Card shuffling reduces to iterative modular arithmetic and iterative factorization with zero recursion in the statement or algorithm.")
    suite.skip("17_memory", "Each query only gives two integers N and K up to 10^9, requiring constant memory regardless of deck size N.")
    suite.skip("18_precision", "The card count N, pile count K, and shuffle order are exact integers with no floating-point values or rounding.")
    suite.skip("19_collision", "Input contains independent pairs (N, K) solved directly by factorization with no hash table or key-lookup structure.")
    suite.skip("20_heuristic_trap", "Multiplicative order is an exact number-theoretic function of (N+1, K) with no greedy or heuristic choices.")

    return suite


if __name__ == "__main__":
    suite = build_suite()
    suite.write()
    print(f"generated {len(suite.cases)} cases for CODESPTC")
