#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 1_000_000_007
MAX_N = 1_000_000
MAX_INPUT_BYTES = 110_006
MAX_OUTPUT_BYTES = 100_000


def build_mobius(limit):
    mobius = [0] * (limit + 1)
    is_composite = bytearray(limit + 1)
    primes = []
    mobius[1] = 1
    for num in range(2, limit + 1):
        if not is_composite[num]:
            primes.append(num)
            mobius[num] = -1
        for prime in primes:
            prod = num * prime
            if prod > limit:
                break
            is_composite[prod] = 1
            if num % prime == 0:
                mobius[prod] = 0
                break
            mobius[prod] = -mobius[num]
    return mobius


MOBIUS = build_mobius(MAX_N)
CACHE = {}


def divisors_of(num):
    low = []
    high = []
    root = math.isqrt(num)
    for div in range(1, root + 1):
        if num % div == 0:
            low.append(div)
            other = num // div
            if other != div:
                high.append(other)
    high.reverse()
    return low + high


DIV_CACHE = {}


def solve_pair(alpha, length):
    key = (alpha, length)
    cached = CACHE.get(key)
    if cached is not None:
        return cached
    if length == 1:
        CACHE[key] = alpha % MOD
        return CACHE[key]
    if alpha == 1:
        CACHE[key] = 0
        return 0
    divs = DIV_CACHE.get(length)
    if divs is None:
        divs = [d for d in divisors_of(length) if MOBIUS[d] != 0]
        DIV_CACHE[length] = divs
    total = 0
    for divisor in divs:
        term = pow(alpha, length // divisor, MOD)
        if MOBIUS[divisor] == 1:
            total += term
        else:
            total -= term
    ans = total % MOD
    CACHE[key] = ans
    return ans


def brute_prime_strings(alpha, length):
    divs = [d for d in range(1, length) if length % d == 0]
    count = 0
    total_strings = alpha ** length
    for code in range(total_strings):
        chars = []
        temp = code
        for _ in range(length):
            chars.append(temp % alpha)
            temp //= alpha
        is_prime = True
        for period in divs:
            if chars == chars[:period] * (length // period):
                is_prime = False
                break
        if is_prime:
            count += 1
    return count


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        if pos + 1 >= len(tokens):
            break
        alpha = int(tokens[pos])
        length = int(tokens[pos + 1])
        pos += 2
        out.append(str(solve_pair(alpha, length)))
    return "\n".join(out) + ("\n" if out else "")


def format_cases(pairs):
    return f"{len(pairs)}\n" + "\n".join(f"{alpha} {length}" for alpha, length in pairs) + "\n"


def distinct_prime_count_list(target_count, min_primes):
    primes_small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
    found = []
    stack = [(1, 0, 0)]
    while stack:
        val, idx, cnt = stack.pop()
        if cnt >= min_primes:
            found.append(val)
        for next_idx in range(idx, len(primes_small)):
            nxt = val * primes_small[next_idx]
            if nxt <= MAX_N:
                stack.append((nxt, next_idx + 1, cnt + 1))
    found = sorted(set(found))
    out = []
    idx = 0
    while len(out) < target_count:
        out.append(found[idx % len(found)])
        idx += 1
    return out


def verify_oracle():
    for alpha, length in [(1, 1), (1, 2), (2, 1), (2, 2), (2, 3), (2, 4), (2, 6), (3, 4), (3, 6)]:
        assert solve_pair(alpha, length) == brute_prime_strings(alpha, length)
    for alpha, length in [(2, 12), (5, 30), (26, 510510)]:
        total = sum(solve_pair(alpha, d) for d in divisors_of(length)) % MOD
        assert total == pow(alpha, length, MOD)
    assert solve_pair(26, 1_000_000) >= 100_000_000 or solve_pair(25, 1_000_000) >= 100_000_000


def build_suite():
    verify_oracle()
    suite = Suite(
        "PSTR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n2 3\n")

    suite.add("02_tiny", "min_pair", format_cases([(1, 1)]))
    suite.add("02_tiny", "k1_n2", format_cases([(1, 2)]))
    suite.add("02_tiny", "k2_n1", format_cases([(2, 1)]))
    suite.add("02_tiny", "k2_n2", format_cases([(2, 2)]))
    suite.add("02_tiny", "k26_n1", format_cases([(26, 1)]))

    suite.add("03_boundary", "all_k_n1", format_cases([(k, 1) for k in range(1, 27)]))
    suite.add("03_boundary", "all_k_n2", format_cases([(k, 2) for k in range(1, 27)]))
    suite.add(
        "03_boundary",
        "n_near_max",
        format_cases([(k, n) for k in (1, 2, 25, 26) for n in (999997, 999998, 999999, 1_000_000)]),
    )
    suite.add(
        "03_boundary",
        "k1_boundaries",
        format_cases([(1, n) for n in (1, 2, 3, 4, 6, 100, 1023, 1024, 1025, 510510, 999983, 1_000_000)]),
    )
    suite.add(
        "03_boundary",
        "block_edges",
        format_cases([
            (k, n)
            for k in (2, 13, 26)
            for n in (1023, 1024, 1025, 2047, 2048, 2049, 32767, 32768, 32769)
        ]),
    )

    prime_lengths = [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
        101, 257, 997, 1009, 10007, 65537, 99991, 524287, 999959, 999961, 999979, 999983,
    ]
    suite.add("04_structured", "prime_lengths", format_cases([(26, n) for n in prime_lengths]))
    suite.add(
        "04_structured",
        "powers_of_two",
        format_cases([(k, 1 << e) for k in (2, 10, 26) for e in range(20)]),
    )
    suite.add(
        "04_structured",
        "square_free",
        format_cases([(26, n) for n in (2, 6, 30, 210, 2310, 30030, 510510, 570570, 690690, 746130, 870870, 930930, 969969)]),
    )
    prime_powers = []
    for base_prime in (2, 3, 5, 7, 11):
        val = base_prime
        while val <= MAX_N:
            prime_powers.append((17, val))
            val *= base_prime
    suite.add("04_structured", "prime_powers", format_cases(prime_powers))

    seven_prime_ns = distinct_prime_count_list(10000, 7)
    suite.add(
        "05_adversarial",
        "seven_primes_10k",
        format_cases([((idx % 25) + 2, n) for idx, n in enumerate(seven_prime_ns)]),
    )
    suite.add("05_adversarial", "all_510510_k26", format_cases([(26, 510510)] * 10000))
    highly_comp = [720720, 831600, 997920, 982800, 942480, 907200, 882000, 861840, 665280, 554400]
    suite.add(
        "05_adversarial",
        "highly_composite_10k",
        format_cases([((idx % 25) + 2, highly_comp[idx % len(highly_comp)]) for idx in range(10000)]),
    )

    def make_random(rng, per_seed):
        pairs = []
        for idx in range(per_seed):
            alpha = rng.randint(1, 26)
            if idx % 4 == 0:
                length = rng.randint(1, 500)
            elif idx % 4 == 1:
                length = rng.randint(501, 50_000)
            else:
                length = rng.randint(50_001, MAX_N)
            pairs.append((alpha, length))
        return format_cases(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=80)

    suite.add(
        "07_exhaustive",
        "small_grid",
        format_cases([(k, n) for k in range(1, 7) for n in range(1, 21)]),
    )
    suite.add(
        "07_exhaustive",
        "k2_n1_to_60",
        format_cases([(2, n) for n in range(1, 61)]),
    )

    suite.add("08_max_input", "ten_k_max_lines", format_cases([(26, MAX_N)] * 10000))

    max_out_pair = None
    for candidate_k in range(26, 1, -1):
        for candidate_n in (999_999, 999_998, 999_983, 510_510, 1_000_000):
            if (candidate_k, candidate_n) == (26, MAX_N):
                continue
            if solve_pair(candidate_k, candidate_n) >= 100_000_000:
                max_out_pair = (candidate_k, candidate_n)
                break
        if max_out_pair is not None:
            break
    suite.add("09_max_output", "ten_k_nine_digits", format_cases([max_out_pair] * 10000))

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "  6  \n\n  2   3 \n   26\t510510  \n\n1   1\n\n  1   1000000\n   17   720720   \n\n26   1000000\n\n",
    )

    rep_block = [(1, 1), (1, 1_000_000), (26, 510_510), (2, 1024), (26, 1), (17, 999_983)]
    suite.add("11_state", "repeated_alternating", format_cases(rep_block * 100))

    wrap_pairs = []
    for k in range(2, 27):
        for n in (30, 31, 60, 210, 510_510, 999_983, 1_000_000):
            if len(wrap_pairs) < 120:
                wrap_pairs.append((k, n))
    suite.add("12_numeric", "mod_wrap_boundaries", format_cases(wrap_pairs))
    neg_pairs = []
    for k in range(2, 27):
        for n in (2, 6, 30, 210, 2310, 30030, 510_510, 720_720, 999_999, 1_000_000):
            if solve_pair(k, n) > pow(k, n, MOD):
                neg_pairs.append((k, n))
    if not neg_pairs:
        neg_pairs = [(26, 10), (26, 100), (26, 1000)]
    suite.add("12_numeric", "neg_diff_wrap", format_cases(neg_pairs))

    suite.add(
        "13_long_run",
        "ten_k_distinct_large",
        format_cases([((idx % 26) + 1, MAX_N - idx) for idx in range(10000)]),
    )

    extreme_ns = [510_510, 570_570, 690_690, 720_720, 746_130, 831_600, 870_870, 930_930, 999_983, 999_999, 1_000_000]
    suite.add(
        "14_extreme",
        "ten_k_extreme_mix",
        format_cases([(26, extreme_ns[idx % len(extreme_ns)]) for idx in range(10000)]),
    )

    env_text = (
        "0005\r\n"
        "02\t000003   \r\n"
        "0026   0001024\r\n"
        "\r\n"
        "01\t000001\r\n"
        "01   1000000   \r\n"
        "0017\t510510"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_text, expected=oracle(env_text), raw=True)

    suite.skip(
        "16_recursion",
        "Prime string counting uses iterative Mobius inversion and a linear sieve with no recursive traversal over input data.",
    )

    suite.add(
        "17_memory",
        "full_sieve_all_k",
        format_cases([((idx % 26) + 1, MAX_N if idx == 0 else (idx % 1000) + 500_000) for idx in range(10000)]),
    )

    chain_pairs = [((idx % 26) + 1, 510_510 if idx % 3 == 0 else (999_983 if idx % 3 == 1 else 1_000_000)) for idx in range(500)]
    suite.add("18_precision", "mod_arithmetic_chain", format_cases(chain_pairs))

    suite.skip(
        "19_collision",
        "The problem indexes integers directly by value from 1 to 1000000 and uses no hash table or unordered key lookup.",
    )

    trap_ns = [12, 18, 24, 36, 48, 60, 72, 120, 180, 210, 360, 720, 510_510, 720_720, 1_000_000]
    suite.add(
        "20_heuristic_trap",
        "non_coprime_divisors",
        format_cases([(k, n) for k in (2, 3, 26) for n in trap_ns]),
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
