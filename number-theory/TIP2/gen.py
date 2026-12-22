#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ TIP2."""
from __future__ import annotations

import bisect
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 99
MAX_M = 999999999999
MAX_INPUT_BYTES = 1290
MAX_OUTPUT_BYTES = 1287
SMALL_SIEVE_LIMIT = 200000
ORACLE_PRIME_LIMIT = 1500000


def _build_prime_list(limit: int) -> list[int]:
    is_prime = bytearray(b"\x01") * (limit + 1)
    is_prime[0] = 0
    is_prime[1] = 0
    for factor in range(2, math.isqrt(limit) + 1):
        if is_prime[factor]:
            start = factor * factor
            step = factor
            count = (limit - start) // step + 1
            is_prime[start : limit + 1 : step] = b"\x00" * count
    return [value for value, flag in enumerate(is_prime) if flag]


def _is_permutation(first: int, second: int) -> bool:
    return sorted(str(first)) == sorted(str(second))


def _is_prime_miller(candidate: int) -> bool:
    if candidate < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for sp in small_primes:
        if candidate == sp:
            return True
        if candidate % sp == 0:
            return False
    odd_part = candidate - 1
    shift = 0
    while (odd_part & 1) == 0:
        odd_part >>= 1
        shift += 1
    for base in (2, 3, 5, 7, 11, 13, 17):
        witness = pow(base, odd_part, candidate)
        if witness == 1 or witness == candidate - 1:
            continue
        passed = False
        for _ in range(1, shift):
            witness = (witness * witness) % candidate
            if witness == candidate - 1:
                passed = True
                break
        if not passed:
            return False
    return True


def _factorize(value: int) -> dict[int, int]:
    factors: dict[int, int] = {}
    remaining = value
    for prime in PRIMES:
        if prime * prime > remaining:
            break
        if remaining % prime == 0:
            exp = 0
            while remaining % prime == 0:
                remaining //= prime
                exp += 1
            factors[prime] = exp
    if remaining > 1:
        factors[remaining] = 1
    return factors


def _exact_phi(value: int) -> int:
    result = value
    for prime in _factorize(value):
        result = result // prime * (prime - 1)
    return result


def _icbrt(value: int) -> int:
    root = int(round(value ** (1.0 / 3.0)))
    while (root + 1) ** 3 <= value:
        root += 1
    while root ** 3 > value:
        root -= 1
    return root


def _build_small_answers(limit: int) -> list[int]:
    phi = list(range(limit + 1))
    for value in range(2, limit + 1):
        if phi[value] == value:
            for multiple in range(value, limit + 1, value):
                phi[multiple] -= phi[multiple] // value
    answers = [0] * (limit + 1)
    best_n = 0
    best_p = 1
    for value in range(2, limit + 1):
        answers[value] = best_n
        cur_p = phi[value]
        if value % 9 == cur_p % 9 and _is_permutation(value, cur_p):
            if best_n == 0 or value * best_p <= best_n * cur_p:
                best_n = value
                best_p = cur_p
    return answers


PRIMES = _build_prime_list(ORACLE_PRIME_LIMIT)
SMALL_ANSWERS = _build_small_answers(SMALL_SIEVE_LIMIT)
_ORACLE_CACHE: dict[int, int] = {}


def _solve_semiprime_exact(limit_val: int, use_seed: bool = True) -> tuple[int, int]:
    """Independent Python arbitrary-precision semiprime optimizer."""
    max_cand = limit_val - 1
    best_n = 0
    best_p = 1
    if use_seed and limit_val > SMALL_SIEVE_LIMIT:
        best_n = SMALL_ANSWERS[SMALL_SIEVE_LIMIT]
        best_p = _exact_phi(best_n)
        cand_p = _exact_phi(SMALL_SIEVE_LIMIT)
        if SMALL_SIEVE_LIMIT % 9 == cand_p % 9 and _is_permutation(SMALL_SIEVE_LIMIT, cand_p):
            if SMALL_SIEVE_LIMIT * best_p <= best_n * cand_p:
                best_n, best_p = SMALL_SIEVE_LIMIT, cand_p

    root = math.isqrt(max_cand)
    start_idx = bisect.bisect_right(PRIMES, root) - 1
    for idx in range(start_idx, -1, -1):
        p = PRIMES[idx]
        if p < 3:
            break
        if best_n > 0:
            num = best_n * (p - 1)
            den = best_p * p
            if num <= den:
                break
            gap = num - den
            if max_cand * gap < p * num:
                break
            q_min = max(p + 1, (num - 1) // gap + 1)
        else:
            q_min = p + 1
        q_max = max_cand // p
        if q_min > q_max:
            continue
        target_mod9 = (10 - (p % 9)) % 9
        hit = False
        if q_max > ORACLE_PRIME_LIMIT:
            q = q_max
            while q >= max(q_min, ORACLE_PRIME_LIMIT + 1) and (q % 2 == 0 or q % 9 != target_mod9):
                q -= 1
            while q >= max(q_min, ORACLE_PRIME_LIMIT + 1):
                if _is_prime_miller(q):
                    cand_n = p * q
                    cand_p = (p - 1) * (q - 1)
                    if _is_permutation(cand_n, cand_p):
                        if best_n == 0 or cand_n * best_p < best_n * cand_p or (
                            cand_n * best_p == best_n * cand_p and cand_n > best_n
                        ):
                            best_n, best_p = cand_n, cand_p
                        hit = True
                        break
                q -= 18
        if not hit and q_min <= ORACLE_PRIME_LIMIT:
            high_idx = bisect.bisect_right(PRIMES, min(q_max, ORACLE_PRIME_LIMIT)) - 1
            for j in range(high_idx, idx, -1):
                q = PRIMES[j]
                if q < q_min:
                    break
                if q % 9 != target_mod9:
                    continue
                cand_n = p * q
                cand_p = (p - 1) * (q - 1)
                if _is_permutation(cand_n, cand_p):
                    if best_n == 0 or cand_n * best_p < best_n * cand_p or (
                        cand_n * best_p == best_n * cand_p and cand_n > best_n
                    ):
                        best_n, best_p = cand_n, cand_p
                    break

    cube_root = _icbrt(max_cand)
    assert best_n > 0 and cube_root * (best_n - best_p) <= best_n, (
        f"semiprime bound not provably sufficient for M={limit_val}: best={best_n}"
    )
    return best_n, best_p


def solve_one(limit_val: int) -> int:
    if limit_val in _ORACLE_CACHE:
        return _ORACLE_CACHE[limit_val]
    if limit_val <= 21:
        ans = 0
    elif limit_val <= SMALL_SIEVE_LIMIT:
        ans = SMALL_ANSWERS[limit_val]
    else:
        ans, _ = _solve_semiprime_exact(limit_val)
    _ORACLE_CACHE[limit_val] = ans
    return ans


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    queries = [int(tok) for tok in tokens[1 : 1 + count]]
    assert len(queries) == count, f"expected {count} queries, got {len(queries)}"
    out_lines = []
    for m_val in queries:
        ans = solve_one(m_val)
        if ans == 0:
            out_lines.append("No solution.")
        else:
            out_lines.append(str(ans))
    return "\n".join(out_lines) + "\n"


def format_case(queries: list[int]) -> str:
    assert 1 <= len(queries) <= MAX_T, f"invalid T={len(queries)}"
    lines = [str(len(queries))] + [str(q) for q in queries]
    return "\n".join(lines) + "\n"


def verify_oracle_constants() -> None:
    assert solve_one(2) == 0
    assert solve_one(21) == 0
    assert solve_one(22) == 21
    assert solve_one(63) == 21
    assert solve_one(64) == 63
    assert solve_one(222) == 63
    assert solve_one(2222) == 291
    assert solve_one(2817) == 291
    assert solve_one(2818) == 2817
    assert solve_one(2991) == 2817
    assert solve_one(2992) == 2991
    assert solve_one(4435) == 2991
    assert solve_one(4436) == 4435
    assert solve_one(20617) == 4435
    assert solve_one(20618) == 20617
    assert solve_one(100000) == 75841
    assert solve_one(1000000) == 783169
    assert solve_one(10000000) == 8319823
    # Cross-check independent semiprime solver vs full totient sieve on [20618, 200000].
    test_points = [20618, 25000, 25001, 45421, 45422, 69271, 69272, 75841, 75842, 162619, 162620, 176569, 176570, 200000]
    rng = random.Random(999111)
    test_points.extend(rng.randint(20618, 200000) for _ in range(30))
    orig_small = SMALL_ANSWERS[SMALL_SIEVE_LIMIT]
    for point in test_points:
        expected = SMALL_ANSWERS[point]
        # Independently verify by checking semiprime formula against full sieve.
        check_phi = _exact_phi(expected)
        assert 1 < expected < point
        assert _is_permutation(expected, check_phi)
        semi_n, _ = _solve_semiprime_exact(point, use_seed=False)
        assert semi_n == expected, f"mismatch at M={point}: semi={semi_n} sieve={expected}"
        cube_root = _icbrt(point - 1)
        assert cube_root * (expected - check_phi) <= expected
    assert orig_small == 176569


def build_hard_long_run() -> list[int]:
    """Choose 99 spread-out queries across [10^10, 10^12 - 1] defeating descending cache."""
    queries: list[int] = []
    cur = MAX_M
    while len(queries) < MAX_T and cur > 10**9:
        ans = solve_one(cur)
        queries.append(cur)
        # Drop just past the answer so the next query cannot reuse lastBest.
        cur = ans - (len(queries) * 137 + 1)
        if cur <= 10**9:
            break
    # Shuffle so input order is unsorted while sorted order still misses cache every time.
    rng = random.Random(777333)
    rng.shuffle(queries)
    return queries


def main() -> None:
    verify_oracle_constants()
    suite = Suite(
        "TIP2",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    # 01_sample: verbatim statement sample.
    suite.sample("3\n22\n222\n2222\n")

    # 02_tiny: smallest valid M and T values.
    suite.add("02_tiny", "min_t_no_sol", format_case([2, 3]))
    suite.add("02_tiny", "around_first", format_case([20, 21, 22, 23]))
    suite.add("02_tiny", "single_query", format_case([22]))
    suite.add("02_tiny", "all_no_sol", format_case(list(range(2, 22))))

    # 03_boundary: record transitions, sieve limit boundary, and 10^12 edges.
    records = [21, 63, 291, 2817, 2991, 4435, 20617, 45421, 69271, 75841, 162619, 176569, 284029, 400399, 474883, 732031, 778669, 783169, 8319823]
    bnd = []
    for rec in records:
        bnd.extend([rec - 1, rec, rec + 1])
    bnd.extend([24999, 25000, 25001, 25002, 10**6 - 1, 10**6, 10**7, 10**8, 10**9, 10**10, 10**11, MAX_M - 1, MAX_M])
    suite.add("03_boundary", "record_edges", format_case(bnd))
    rec_12 = solve_one(MAX_M)
    suite.add("03_boundary", "top_record_edge", format_case([rec_12 - 1, rec_12, rec_12 + 1, MAX_M - 2, MAX_M - 1, MAX_M]))

    # 04_structured: sorted, reverse, equal, alternating, powers of ten.
    asc_vals = [10**k for k in range(1, 12)] + [MAX_M]
    suite.add("04_structured", "ascending_powers", format_case(asc_vals))
    suite.add("04_structured", "descending_powers", format_case(list(reversed(asc_vals))))
    suite.add("04_structured", "all_equal_max", format_case([MAX_M] * 50))
    suite.add("04_structured", "all_equal_tiny", format_case([21] * 50))
    alt = []
    for idx in range(49):
        alt.append(2 + idx if idx % 2 == 0 else MAX_M - idx * 1000003)
    suite.add("04_structured", "alternating", format_case(alt))

    # 05_adversarial: wide-gap queries near 10^12..10^8 and SmallLimit seam.
    adv = [
        679737770645,
        679453041913,
        679453041912,
        999969830467,
        999969830466,
        999773091169,
        999773091168,
        99960936307,
        99960936306,
        9996217801,
        9996217800,
        990326167,
        990326166,
        99836521,
        99836520,
        24999,
        25000,
        25001,
        200000,
        200001,
        199999,
    ]
    # Add values right below consecutive record-like drops around 10^12.
    cur_m = MAX_M
    for _ in range(12):
        hit = solve_one(cur_m)
        adv.append(hit)
        cur_m = hit - 1
    suite.add("05_adversarial", "wide_gaps_and_drops", format_case(adv))
    adv2 = [10**12 - 1 - k * 1000000007 for k in range(30)]
    suite.add("05_adversarial", "spaced_high_12d", format_case(adv2))

    # 06_random: 32 independent seeds, up to 99 queries per seed across all decades.
    def make_random(rng: random.Random, per_seed: int) -> str:
        count = min(per_seed, MAX_T)
        queries = []
        for idx in range(count):
            bucket = idx % 11
            if bucket == 0:
                queries.append(rng.randint(2, 200))
            elif bucket == 1:
                queries.append(rng.randint(201, 25000))
            elif bucket == 2:
                queries.append(rng.randint(25001, 200000))
            else:
                lo = 10 ** (bucket + 1)
                hi = min(MAX_M, 10 ** (bucket + 2) - 1)
                queries.append(rng.randint(lo, hi))
        return format_case(queries)

    suite.random_cases(make_random, seeds=32, per_seed=MAX_T)

    # 07_exhaustive: every integer M from 2 to 298 across three T=99 cases.
    def make_exhaustive() -> list[tuple[str, str]]:
        return [
            ("range_2_100", format_case(list(range(2, 101)))),
            ("range_101_199", format_case(list(range(101, 200)))),
            ("range_200_298", format_case(list(range(200, 299)))),
        ]

    suite.exhaustive_cases(make_exhaustive)

    # 08_max_input: T=99 with 99 twelve-digit values (exact 1290 bytes).
    max_in_queries = [MAX_M - idx for idx in range(MAX_T)]
    suite.add("08_max_input", "t99_12digits", format_case(max_in_queries))

    # 09_max_output: T=99 producing 99 twelve-digit outputs (exact 1287 bytes).
    max_out_queries = [MAX_M - idx * 1000000000 for idx in range(MAX_T)]
    suite.add("09_max_output", "t99_12d_answers", format_case(max_out_queries))

    # 10_format: blank lines, tabs, leading/trailing spaces, CRLF.
    fmt_text = "  5  \r\n\r\n\t22\t\r\n  222  \r\n\r\n2222\r\n  63\r\n  64  \r\n"
    suite.add("10_format", "crlf_spaces_blanks", fmt_text, expected=oracle("5\n22\n222\n2222\n63\n64\n"), raw=True)
    suite.add("10_format", "single_line_spaces", "4 21 22 63 64\n")

    # 11_state: repeated identical queries and mixed small/large transitions.
    mixed = [MAX_M, 21, MAX_M, 22, 64, 63, 2818, 2817, 10**9, 25001, 25000, MAX_M - 5, 2] * 7
    suite.add("11_state", "mixed_repeats", format_case(mixed[:MAX_T]))
    suite.add("11_state", "reverse_then_same", format_case([10**11, 10**10, 10**9, 10**9, 10**10, 10**11, 22, 22, 21, 21]))

    # 12_numeric: overflow traps where N * bestPhi > 2^64 (up to ~10^24) and exact powers.
    num_vals = [
        2**10, 2**16, 2**20, 2**24, 2**28, 2**30, 2**31 - 1, 2**31, 2**32 - 1, 2**32,
        2**35, 2**38, 2**39, 999999999999, 999999999998, 999999999989,
        10**12 - 10**6, 10**12 - 10**5, 10**12 - 10**4, 10**12 - 1,
        2**39 + 1, 2**39 - 1,
    ]
    suite.add("12_numeric", "u64_overflow_and_pow2", format_case(num_vals))

    # 13_long_run: 99 cache-defeating queries across [10^10, 10^12 - 1].
    long_run = build_hard_long_run()
    suite.add("13_long_run", "cache_defeat_99", format_case(long_run))
    long_run_2 = [10**12 - 1 - idx * 3141592653 for idx in range(MAX_T)]
    suite.add("13_long_run", "spread_decades_99", format_case(long_run_2))

    # 14_extreme: T=99 max-magnitude distinct 12-digit queries with max-length outputs.
    extreme_vals = [MAX_M - idx * 987654321 for idx in range(MAX_T)]
    suite.add("14_extreme", "max_t_max_m_distinct", format_case(extreme_vals))

    # 15_envelope: leading zeros, tabs, CRLF, blank lines, no trailing newline.
    env_text = "0005\r\n\t000021  \r\n\r\n0000000022\t\r\n0063\r\n000064\r\n000999999999999"
    suite.add("15_envelope", "leading_zeros_no_eof_nl", env_text, expected=oracle("5\n21\n22\n63\n64\n999999999999\n"), raw=True)

    # 16_recursion, 17_memory, 19_collision: inapplicable with statement-specific reasons.
    suite.skip(
        "16_recursion",
        "TIP2 queries independent integers M < 10^12 with no tree, graph, or recursive structure; the solver is iterative.",
    )
    suite.skip(
        "17_memory",
        "TIP2 bounds T < 100 and M < 10^12; input and output are at most 1290 bytes and the solver uses fixed-size tables.",
    )
    suite.skip(
        "19_collision",
        "TIP2 uses no hash table, dictionary, or dynamic key container; the solver indexes dense prime and totient arrays.",
    )

    # 18_precision: close 12-digit ratios separated by less than 1e-10 (exact integer comparison needed).
    prec_vals = [
        999969830468, 999969830467, 999773091170, 999773091169,
        999000000000, 998500000000, 998000000000, 997500000000,
        990000000000, 950000000000, 900000000000, 850000000000,
        800000000000, 750000000000, 700000000000, 600000000000,
        500000000000, 400000000000, 300000000000, 200000000000,
    ]
    suite.add("18_precision", "close_12d_ratios", format_case(prec_vals))

    # 20_heuristic_trap: non-squarefree winners (63, 2817), tie-break (63 vs 21), and non-greedy semiprimes.
    trap_vals = [
        21, 22, 63, 64, 291, 292, 2817, 2818, 2991, 2992, 4435, 4436,
        20617, 20618, 10**7, 10**8, 10**9, 10**10, 10**11, MAX_M,
    ]
    suite.add("20_heuristic_trap", "nonsquarefree_and_ties", format_case(trap_vals))

    report = suite.write()
    print(
        f"TIP2 generated: level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} max_in={report['max_input_bytes']}B "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
