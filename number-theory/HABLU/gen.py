#!/usr/bin/env python3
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

MAX_H = 10**12
MAX_T = 1500
MAX_K = 500
SIEVE_LIMIT = 10**6
MAX_HCN = 963761198400
MAX_PRIME_12 = 999999999989
MAX_INPUT_TARGET = 5 + MAX_T * (18 + MAX_K * 13)
MAX_OUTPUT_TARGET = MAX_T * 5


def build_primes(limit):
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0] = 0
    flags[1] = 0
    root = math.isqrt(limit)
    for num in range(2, root + 1):
        if flags[num]:
            start = num * num
            flags[start : limit + 1 : num] = bytearray((limit - start) // num + 1)
    return [i for i in range(2, limit + 1) if flags[i]]


PRIMES = build_primes(SIEVE_LIMIT)
PRIME_SET_SMALL = [p for p in PRIMES if p <= 200]
MID_PRIMES = [p for p in PRIMES if 1009 <= p <= 10000]
TOP_SQRT_PRIMES = [p for p in PRIMES if 999000 <= p <= 999999]
DIV_CACHE = {}
IS_PRIME_CACHE = {}


def is_prime_trial(num):
    if num in IS_PRIME_CACHE:
        return IS_PRIME_CACHE[num]
    if num < 2:
        IS_PRIME_CACHE[num] = False
        return False
    if num <= SIEVE_LIMIT:
        res = True
        root = math.isqrt(num)
        for p in PRIMES:
            if p > root:
                break
            if num % p == 0:
                res = False
                break
        IS_PRIME_CACHE[num] = res
        return res
    root = math.isqrt(num)
    for p in PRIMES:
        if p > root:
            break
        if num % p == 0:
            IS_PRIME_CACHE[num] = False
            return False
    IS_PRIME_CACHE[num] = True
    return True


def top_primes_below(limit, count):
    found = []
    candidate = limit if limit % 2 == 1 else limit - 1
    while len(found) < count and candidate >= 2:
        if is_prime_trial(candidate):
            found.append(candidate)
        candidate -= 2
    return found


LARGE_PRIMES = top_primes_below(MAX_H, 520)
LARGE_PRIME_500 = LARGE_PRIMES[:500]
LARGE_PRIME_500_LINE = " ".join(str(x) for x in LARGE_PRIME_500)
LARGE_PRIME_500_REV = " ".join(str(x) for x in reversed(LARGE_PRIME_500))


def divisor_count(num):
    if num in DIV_CACHE:
        return DIV_CACHE[num]
    remaining = num
    total = 1
    for p in PRIMES:
        if p * p > remaining:
            break
        if remaining % p == 0:
            exp = 0
            while remaining % p == 0:
                remaining //= p
                exp += 1
            total *= exp + 1
    if remaining > 1:
        total *= 2
    DIV_CACHE[num] = total
    return total


def brute_case(hablu, members):
    if hablu <= 1:
        return 0
    if 1 in members:
        return 0
    blocked = [m for m in set(members) if m > 1]
    count = 0
    for d in range(1, hablu):
        if hablu % d == 0:
            ok = True
            for m in blocked:
                if d % m == 0:
                    ok = False
                    break
            if ok:
                count += 1
    return count


def solve_case(hablu, members):
    if hablu <= 1:
        return 0
    reduced = hablu
    for m in members:
        if m == 1:
            return 0
        if m > 1 and reduced >= m:
            while reduced % m == 0:
                reduced //= m
    total = divisor_count(reduced)
    if reduced == hablu:
        return total - 1
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t = int(tokens[pos])
    pos += 1
    out = []
    for _ in range(t):
        hablu = int(tokens[pos])
        k = int(tokens[pos + 1])
        pos += 2
        members = [int(x) for x in tokens[pos : pos + k]]
        pos += k
        ans = solve_case(hablu, members)
        if hablu <= 600 and k <= 20:
            assert ans == brute_case(hablu, members)
        out.append(str(ans))
    assert pos == len(tokens)
    return "\n".join(out) + ("\n" if out else "")


def fmt_cases(cases):
    lines = [str(len(cases))]
    for hablu, members in cases:
        lines.append(f"{hablu} {len(members)}")
        if members:
            lines.append(" ".join(str(x) for x in members))
    return "\n".join(lines) + "\n"


def trace_sample():
    hablu = 58
    members = [2, 3]
    divs = [d for d in range(1, hablu + 1) if hablu % d == 0]
    proper = [d for d in divs if d < hablu]
    kept = [d for d in proper if all(d % m != 0 for m in members)]
    reduced = hablu
    for m in members:
        while reduced % m == 0:
            reduced //= m
    print(f"H={hablu}, S={members}")
    print(f"all_divisors={divs}")
    print(f"proper_divisors={proper}")
    print(f"kept={kept}")
    print(f"reduced={reduced}, d(reduced)={divisor_count(reduced)}, answer={solve_case(hablu, members)}")


def make_random_block(rng, count):
    cases = []
    for _ in range(count):
        mode = rng.randrange(6)
        if mode == 0:
            hablu = rng.randint(1, 200)
            k = rng.randint(0, 12)
            pool = [1] + PRIME_SET_SMALL[:20]
            members = [rng.choice(pool) for _ in range(k)]
        elif mode == 1:
            hablu = rng.randint(1, 10**6)
            k = rng.randint(0, 40)
            members = []
            for _ in range(k):
                if rng.randrange(15) == 0:
                    members.append(1)
                elif rng.randrange(4) == 0:
                    members.append(rng.choice(PRIMES[:30]))
                else:
                    members.append(rng.choice(PRIMES[:500]))
        elif mode == 2:
            p1 = rng.choice(TOP_SQRT_PRIMES)
            p2 = rng.choice(TOP_SQRT_PRIMES)
            hablu = p1 * p2
            k = rng.randint(0, 30)
            members = [rng.choice([p1, p2, rng.choice(PRIMES[:50]), rng.choice(LARGE_PRIMES)]) for _ in range(k)]
            if rng.randrange(10) == 0:
                members.append(1)
        elif mode == 3:
            p = rng.choice(MID_PRIMES[:120])
            hablu = p * p * p
            if hablu > MAX_H:
                hablu = p * p
            k = rng.randint(0, 20)
            members = [rng.choice([p, 2, 3, 5, rng.choice(LARGE_PRIMES[:30])]) for _ in range(k)]
        elif mode == 4:
            hablu = rng.choice([MAX_H, MAX_HCN, MAX_PRIME_12, 735134400, 1000000007 * 999])
            k = rng.randint(0, 50)
            members = [rng.choice(PRIMES[:25] + LARGE_PRIMES[:25]) for _ in range(k)]
            if rng.randrange(8) == 0:
                members.append(1)
        else:
            hablu = rng.choice(LARGE_PRIMES[:80])
            k = rng.randint(0, 25)
            members = [rng.choice(LARGE_PRIMES[:80] + [2, 3, 5]) for _ in range(k)]
        cases.append((hablu, members))
    return fmt_cases(cases)


def make_exhaustive():
    yield (
        "small_h_all_subsets",
        fmt_cases(
            [
                (h, [p for i, p in enumerate((1, 2, 3, 5, 7)) if (mask >> i) & 1])
                for h in range(1, 13)
                for mask in range(1 << 5)
            ]
        ),
    )


def build_suite():
    assert divisor_count(MAX_HCN) == 6720
    assert oracle("1\n58 2\n2 3\n") == "2\n"
    suite = Suite(
        "HABLU",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample("1\n58 2\n2 3\n")

    suite.add("02_tiny", "h_one", fmt_cases([(1, []), (1, [1]), (1, [2])]))
    suite.add("02_tiny", "h_two_three", fmt_cases([(2, []), (2, [1]), (2, [2]), (2, [3]), (3, []), (3, [2]), (3, [3])]))
    suite.add("02_tiny", "h_four_six", fmt_cases([(4, []), (4, [2]), (4, [3]), (6, [2, 3]), (6, [5]), (6, [1, 2, 3])]))

    suite.add(
        "03_boundary",
        "max_h",
        fmt_cases(
            [
                (MAX_H, []),
                (MAX_H, [2, 5]),
                (MAX_H, [2]),
                (MAX_H, [5]),
                (MAX_H, [1]),
                (MAX_H, LARGE_PRIME_500[:-1] + [1]),
                (MAX_H, [1] + LARGE_PRIME_500[:-1]),
                (MAX_H, LARGE_PRIME_500),
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "max_prime_and_semiprime",
        fmt_cases(
            [
                (MAX_PRIME_12, []),
                (MAX_PRIME_12, [MAX_PRIME_12]),
                (MAX_PRIME_12, [2, 3, 5, 7]),
                (MAX_PRIME_12, [1]),
                (999983 * 999983, []),
                (999983 * 999983, [999983]),
                (999983 * 999983, [2]),
                (999983 * 999979, []),
                (999983 * 999979, [999983]),
                (999983 * 999979, [999979]),
                (999983 * 999979, [999983, 999979]),
                (MAX_HCN, []),
                (MAX_HCN, [2, 3, 5, 7, 11, 13, 17, 19, 23]),
                (MAX_HCN, [23]),
            ]
        ),
    )

    suite.add(
        "04_structured",
        "sorted_and_rev",
        fmt_cases(
            [
                (MAX_HCN, PRIMES[:500]),
                (MAX_HCN, list(reversed(PRIMES[:500]))),
                (MAX_H, LARGE_PRIME_500),
                (MAX_H, list(reversed(LARGE_PRIME_500))),
            ]
        ),
    )
    suite.add(
        "04_structured",
        "duplicates_and_alt",
        fmt_cases(
            [
                (1024, [2] * 500),
                (MAX_PRIME_12, [MAX_PRIME_12] * 500),
                (MAX_PRIME_12, [1] * 500),
                (2**20 * 3**10, [2 if i % 2 == 0 else 3 for i in range(500)]),
                (MAX_HCN, [2, 5, 11, 17, 23]),
                (MAX_HCN, [3, 7, 13, 19]),
            ]
        ),
    )

    p_top = TOP_SQRT_PRIMES[-25:]
    adv_cases = [
        (3215031751, []),
        (3215031751, [5]),
        (3215031751, [151]),
        (118670087467, []),
        (118670087467, [5]),
        (118670087467, [172243]),
        (561, []),
        (1105, [2]),
        (1729, [5]),
        (2465, [3]),
        (2821, [2]),
        (6601, [2]),
        (9973**3, []),
        (9973**3, [9973]),
        (9967**3, [2]),
        (9949**3, [3]),
        (1009 * 1013 * 1019, []),
        (1009 * 1013 * 1019, [1013]),
        (9973 * 9967 * 1009, []),
        (9973 * 9967 * 1009, [9967]),
        (2**39, []),
        (2**39, [2]),
        (3**25, []),
        (5**17, []),
    ]
    for i in range(len(p_top) - 1):
        adv_cases.append((p_top[i] * p_top[i + 1], LARGE_PRIMES[:20]))
        adv_cases.append((p_top[i] * p_top[i], [2, 3, 5]))
    for prime_val in LARGE_PRIMES[:20]:
        adv_cases.append((prime_val, LARGE_PRIMES[20:520]))
    suite.add("05_adversarial", "pseudoprimes", fmt_cases(adv_cases[:24]))
    suite.add("05_adversarial", "large_semiprimes", fmt_cases(adv_cases[24:]))

    suite.random_cases(make_random_block, seeds=36, per_seed=20)

    suite.exhaustive_cases(make_exhaustive)

    max_in_lines = [str(MAX_T)]
    for i in range(MAX_T):
        max_in_lines.append(f"{MAX_H} {MAX_K}")
        max_in_lines.append(LARGE_PRIME_500_LINE)
    max_in_text = "\n".join(max_in_lines) + "\n"
    max_in_expected = (str(divisor_count(MAX_H) - 1) + "\n") * MAX_T
    suite.add("08_max_input", "full_bounds", max_in_text, expected=max_in_expected)

    max_out_text = fmt_cases([(MAX_HCN, []) for _ in range(MAX_T)])
    max_out_expected = (str(divisor_count(MAX_HCN) - 1) + "\n") * MAX_T
    suite.add("09_max_output", "all_hcn", max_out_text, expected=max_out_expected)

    format_text = (
        "\n  4\n\n"
        "58   2\n\n"
        "  2\t3  \n"
        "12   0\n\n"
        "100 3 2 5 7\n"
        "1 1 1"
    )
    suite.add("10_format", "whitespace_and_eof", format_text, raw=True)

    state_cases = []
    cycle = [
        (MAX_HCN, [1]),
        (MAX_HCN, []),
        (1, []),
        (MAX_PRIME_12, [MAX_PRIME_12]),
        (MAX_PRIME_12, []),
        (999983 * 999979, [2]),
        (2**39, [2]),
        (58, [2, 3]),
        (58, [5, 7]),
        (MAX_H, [2, 5]),
    ]
    for _ in range(150):
        state_cases.extend(cycle)
    suite.add("11_state", "repeated_toggle", fmt_cases(state_cases))

    suite.add(
        "12_numeric",
        "powers_and_primes",
        fmt_cases(
            [
                (10**12, []),
                (10**12 - 1, []),
                (10**12 - 11, []),
                (2**39, []),
                (2**39 - 1, []),
                (999983**2, []),
                (9973**3, []),
                (1009**3, []),
                (1009**2, []),
            ]
        ),
    )
    suite.add(
        "12_numeric",
        "fermat_and_hcn",
        fmt_cases(
            [
                (1000000007, []),
                (999999937, []),
                (963761198400, []),
                (735134400, []),
                (2147483647, []),
                (4294967296, []),
                (4294967297, []),
                (4294967297, [641]),
                (999999937 * 997, []),
                (999999937 * 997, [997]),
            ]
        ),
    )

    hard_pool = []
    for i in range(40):
        hard_pool.append(TOP_SQRT_PRIMES[-1 - i] * TOP_SQRT_PRIMES[-2 - i])
    for i in range(20):
        hard_pool.append(TOP_SQRT_PRIMES[-1 - i] ** 2)
    for i in range(20):
        hard_pool.append(LARGE_PRIMES[i])
    for i in range(10):
        hard_pool.append(MID_PRIMES[-1 - i] ** 3)
    long_run_lines = [str(MAX_T)]
    long_run_out = []
    for i in range(MAX_T):
        h_val = hard_pool[i % len(hard_pool)]
        long_run_lines.append(f"{h_val} {MAX_K}")
        long_run_lines.append(LARGE_PRIME_500_LINE)
        if h_val in LARGE_PRIMES[:20]:
            long_run_out.append("1")
        else:
            long_run_out.append(str(divisor_count(h_val) - 1))
    suite.add(
        "13_long_run",
        "sustained_factoring",
        "\n".join(long_run_lines) + "\n",
        expected="\n".join(long_run_out) + "\n",
    )

    extreme_pool = [
        (MAX_PRIME_12, 1),
        (999983 * 999979, 3),
        (999983 * 999983, 2),
        (MAX_HCN, 6719),
        (MAX_H, 168),
    ]
    extreme_lines = [str(MAX_T)]
    extreme_out = []
    for i in range(MAX_T):
        h_val, ans = extreme_pool[i % len(extreme_pool)]
        extreme_lines.append(f"{h_val} {MAX_K}")
        extreme_lines.append(LARGE_PRIME_500_REV)
        extreme_out.append(str(ans))
    suite.add(
        "14_extreme",
        "combined_maxima",
        "\n".join(extreme_lines) + "\n",
        expected="\n".join(extreme_out) + "\n",
    )

    envelope_text = (
        "0003\r\n"
        "\r\n"
        "  000000000058\t002  \r\n"
        "002\t003 \r\n"
        "000000000001\t000\r\n"
        "001000000000000\t002\r\n"
        "00002   00005"
    )
    suite.add("15_envelope", "crlf_tabs_zeros", envelope_text, raw=True)

    suite.skip(
        "16_recursion",
        "The statement bounds H to 10^12 with at most 39 prime factors and has no recursive tree or graph input.",
    )

    mem_lines = [str(MAX_T)]
    mem_line = " ".join(str(x) for x in LARGE_PRIMES[:MAX_K])
    for _ in range(MAX_T):
        mem_lines.append(f"{MAX_HCN} {MAX_K}")
        mem_lines.append(mem_line)
    suite.add(
        "17_memory",
        "max_buffer",
        "\n".join(mem_lines) + "\n",
        expected=(str(divisor_count(MAX_HCN) - 1) + "\n") * MAX_T,
    )

    prec_cases = [
        (MAX_PRIME_12, LARGE_PRIMES[1:30]),
        (999999999961, [999999999989, 999999999959, 999999999961]),
        (999983 * 999979, [999999999989]),
        (999983 * 999961, [999999999989]),
        (999983 * 999959, [999999999989]),
        (999979 * 999961, [999999999989]),
        (999983 * 999983, [999999999989]),
        (999999937 * 997, [999999937]),
        (999999937 * 997, [999999999989]),
        (118670087467, [172243]),
        (118670087467, [688969]),
        (118670087467, [999999999989]),
    ]
    suite.add("18_precision", "mulmod_boundaries", fmt_cases(prec_cases))

    suite.skip(
        "19_collision",
        "The statement gives prime lists S up to 500 items that divide H directly without hash tables or keyed lookups.",
    )

    suite.add(
        "20_heuristic_trap",
        "proper_and_dups",
        fmt_cases(
            [
                (58, [2, 3]),
                (29, [2]),
                (29, [29]),
                (1024, [2, 2, 2]),
                (2**5 * 3**4, [1, 2]),
                (MAX_H, [1000000007]),
            ]
        ),
    )
    suite.add(
        "20_heuristic_trap",
        "factor_and_psp",
        fmt_cases(
            [
                (999983 * 999979, [3, 5, 7]),
                (999983 * 999983, [3]),
                (1009**3, [2]),
                (3215031751, [5]),
                (118670087467, [5]),
            ]
        ),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B, out={report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        trace_sample()
    else:
        build_suite()
