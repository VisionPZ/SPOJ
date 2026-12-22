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

MOD = 1000000007
MAX_B = 1000000
MAX_T = 100000

SPF = list(range(MAX_B + 1))
i = 2
while i * i <= MAX_B:
    if SPF[i] == i:
        step = i
        j = i * i
        while j <= MAX_B:
            if SPF[j] == j:
                SPF[j] = i
            j += step
    i += 1

DIV_CACHE = {}
TOT_CACHE = {}


def get_terms(b):
    terms = DIV_CACHE.get(b)
    if terms is not None:
        return terms, TOT_CACHE[b]
    x = b
    divs = [(1, 1)]
    while x > 1:
        p = SPF[x]
        ex = 0
        while x % p == 0:
            x //= p
            ex += 1
        base = divs
        nxt = list(base)
        factor = 1 - p
        pk = p
        for _ in range(ex):
            for g, w in base:
                nxt.append((g * pk, w * factor))
            pk *= p
        divs = nxt
    total = 0
    for g, w in divs:
        q = b // g
        total += w * (q * (q + 1) // 2)
    DIV_CACHE[b] = divs
    TOT_CACHE[b] = total
    return divs, total


def prefix_sum(n, b):
    if n <= 0:
        return 0
    divs, _ = get_terms(b)
    s = 0
    for g, w in divs:
        if g <= n:
            q = n // g
            s += w * (q * (q + 1) // 2)
    return s


def solve_pair(a, b):
    if a == b:
        return b % MOD
    if b <= 60:
        s = 0
        for k in range(a, b + 1):
            s += (k // math.gcd(k, b)) * b
        return s % MOD
    _, total = get_terms(b)
    if a == 1:
        return (total % MOD) * b % MOD
    return ((total - prefix_sum(a - 1, b)) % MOD) * b % MOD


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    t = int(tokens[0])
    out = []
    idx = 1
    pair_cache = {}
    for _ in range(t):
        a = int(tokens[idx])
        b = int(tokens[idx + 1])
        idx += 2
        key = (a, b)
        val = pair_cache.get(key)
        if val is None:
            val = solve_pair(a, b)
            pair_cache[key] = val
        out.append(str(val))
    return "\n".join(out) + "\n"


def format_case(pairs):
    return f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


def self_check():
    for b in range(1, 51):
        divs, total = get_terms(b)
        brute = 0
        for k in range(1, b + 1):
            brute += k // math.gcd(k, b)
            assert total - (total - prefix_sum(k, b)) == brute
            assert prefix_sum(k, b) == brute
        assert total == brute
        assert len(divs) > 0


def find_zero_mod():
    for b in range(50000, 100000):
        divs, total = get_terms(b)
        if (total * b) % MOD == 0:
            return (1, b)
    for b in range(200000, 210000):
        cur = 0
        for k in range(b, max(0, b - 200), -1):
            cur = (cur + (k // math.gcd(k, b)) * b) % MOD
            if cur == 0:
                return (k, b)
    return (1, 1)


def find_high_output_pairs(count):
    pairs = []
    b = 1000000
    a = 300001
    while len(pairs) < count:
        if a < 1:
            b -= 1
            a = b - 1
        val = solve_pair(a, b)
        if val >= 100000000:
            pairs.append((a, b))
        a -= 7
    return pairs


def print_trace():
    for a, b in [(1, 6), (10, 15), (41, 90)]:
        divs, total = get_terms(b)
        divs_sorted = sorted(divs)
        n = a - 1
        print(f"pair a={a} b={b} n={n}")
        sub = 0
        for g, w in divs_sorted:
            if g <= b:
                qb = b // g
                qn = n // g if n > 0 else 0
                tb = qb * (qb + 1) // 2
                tn = qn * (qn + 1) // 2
                sub += w * tn
                if a == 10 and b == 15:
                    print(f"  g={g:2d} f={w:3d} q_b={qb:2d} T_b={tb:3d} q_n={qn:2d} T_n={tn:2d} diff={tb-tn:3d} term={w*(tb-tn):4d}")
        ans = ((total - sub) % MOD) * b % MOD
        print(f"  G(b,b)={total} G(a-1,b)={sub} ans={ans}")


def main():
    if "--trace" in sys.argv:
        print_trace()
        return

    self_check()
    suite = Suite(
        "ADDLCMS",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=1600007,
        max_output_bytes=1100000,
    )

    suite.sample("3\n1 6\n10 15\n41 90\n")

    suite.add("02_tiny", "one_one", "1\n1 1\n")
    suite.add("02_tiny", "small_all", format_case([(a, b) for b in range(1, 7) for a in range(1, b + 1)]))

    suite.add("03_boundary", "extremes", format_case([
        (1, 1),
        (1, 2),
        (2, 2),
        (1, MAX_B),
        (2, MAX_B),
        (MAX_B - 1, MAX_B),
        (MAX_B, MAX_B),
        (MAX_B // 2, MAX_B),
        (MAX_B // 2 + 1, MAX_B),
        (MAX_B // 2 - 1, MAX_B - 1),
        (1, MAX_B - 1),
        (MAX_B - 1, MAX_B - 1),
        (1, 999983),
        (499991, 999983),
        (499992, 999983),
        (999982, 999983),
        (999983, 999983),
    ]))
    suite.add("03_boundary", "mid_split", format_case([
        (b // 2 + d, b)
        for b in [6, 12, 60, 720, 720720, 831600, 960960, 997920, 999999, 1000000]
        for d in [-2, -1, 0, 1, 2]
        if 1 <= b // 2 + d <= b
    ]))

    suite.add("04_structured", "equal_pairs", format_case([(b, b) for b in range(1, 200)] + [(b, b) for b in range(999800, 1000001)]))
    suite.add("04_structured", "full_prefix", format_case([(1, b) for b in range(1, 200)] + [(1, b) for b in range(999800, 1000001)]))
    suite.add("04_structured", "reverse_sorted", format_case([(b - (b // 3), b) for b in range(1000, 0, -5)]))
    suite.add("04_structured", "prime_powers", format_case([
        (a, b)
        for b in [2**19, 3**12, 5**8, 7**7, 11**5, 13**5, 17**4, 19**4, 2**10 * 3**6]
        for a in [1, 2, b // 3, b // 2, b // 2 + 1, b - 1, b]
    ]))

    hcn = [720720, 831600, 960960, 997920, 982800, 990000, 924000, 942480]
    seven_primes = [510510, 570570, 690690, 750750, 870870, 930930, 990990]
    suite.add("05_adversarial", "hcn_mix", format_case([
        (max(1, b // 2 + d), b)
        for b in hcn
        for d in range(-25, 26)
    ]))
    suite.add("05_adversarial", "seven_distinct_primes", format_case([
        (max(1, b // 2 + d), b)
        for b in seven_primes
        for d in range(-15, 16)
    ]))
    suite.add("05_adversarial", "odd_composite", format_case([
        (max(1, b // 2 + d), b)
        for b in [255255, 765765, 945945, 975975, 99225, 999999]
        for d in [-10, -1, 0, 1, 10]
    ]))

    def make_random(rng, count):
        pairs = []
        for idx in range(count):
            kind = idx % 5
            if kind == 0:
                b = rng.randint(1, 200)
            elif kind == 1:
                b = rng.randint(1, 10000)
            elif kind == 2:
                b = rng.choice(hcn + seven_primes)
            else:
                b = rng.randint(1, MAX_B)
            a = rng.randint(1, b)
            pairs.append((a, b))
        return format_case(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=50)

    suite.add("07_exhaustive", "b_1_to_25", format_case([(a, b) for b in range(1, 26) for a in range(1, b + 1)]))
    suite.add("07_exhaustive", "b_26_to_45", format_case([(a, b) for b in range(26, 46) for a in range(1, b + 1)]))

    suite.add("08_max_input", "all_million", format_case([(MAX_B, MAX_B)] * MAX_T))

    high_out = find_high_output_pairs(MAX_T)
    suite.add("09_max_output", "ten_byte_answers", format_case(high_out))

    suite.add("10_format", "blank_and_spaces", "\n  3\n\n  1    6  \n\n10   15\n   41 90\n\n")
    suite.add("10_format", "wide_spacing", "4\n   1\t\t6\n10\t15\n   41\t\t90\n1   1000000\n")

    suite.add("11_state", "branch_alternation", format_case([
        (1, 1),
        (1, 1000000),
        (1000000, 1000000),
        (999999, 1000000),
        (2, 1000000),
        (360360, 720720),
        (360361, 720720),
        (499992, 999983),
        (499991, 999983),
        (255255, 510510),
        (255256, 510510),
        (1, 765765),
        (765764, 765765),
    ] * 20))

    zero_pair = find_zero_mod()
    numeric_pairs = [
        (1, 999983),
        (2, 999983),
        (999982, 999983),
        (1, 1000000),
        (2, 1000000),
        (500000, 1000000),
        (500001, 1000000),
        (1, 999999),
        (2, 999999),
        (1, 998001),
        (1, 994009),
        (1, 970299),
        (360360, 720720),
        (360361, 720720),
        (1, 720720),
        (1, 997920),
        (498960, 997920),
        (498961, 997920),
    ]
    if zero_pair != (1, 1):
        numeric_pairs.append(zero_pair)
    suite.add("12_numeric", "overflow_and_mod", format_case(numeric_pairs))

    suite.add("13_long_run", "hcn_100k_low", format_case([
        (hcn[idx & 7] // 2 - (idx % 50000), hcn[idx & 7])
        for idx in range(MAX_T)
    ]))
    suite.add("13_long_run", "hcn_100k_high", format_case([
        (hcn[idx & 7] // 2 + 1 + (idx % 50000), hcn[idx & 7])
        for idx in range(MAX_T)
    ]))
    suite.add("13_long_run", "distinct_high_b_100k", format_case([
        (b // 2 + (idx % 3), b)
        for idx, b in enumerate(range(MAX_B - MAX_T + 1, MAX_B + 1))
    ]))

    suite.add("14_extreme", "combined_max", format_case([
        (
            [1, b // 2, b // 2 + 1, b - 1, b][idx % 5],
            b,
        )
        for idx, b in enumerate(
            [(hcn + seven_primes + [1000000, 999999, 999983, 765765, 524288, 531441])[k % 21] for k in range(MAX_T)]
        )
    ]))

    env_in = "\r\n\t000004\r\n0000001\t0000006   \r\n  000010 000015\t\r\n00041   00090 \r\n000001 001000000"
    env_expected = oracle(env_in)
    suite.add("15_envelope", "crlf_zeros_tabs_eof", env_in, expected=env_expected, raw=True)
    suite.add("15_envelope", "leading_zeros_max", "000002\r\n001000000 001000000\r\n0000001 001000000\r\n", raw=True)

    suite.add("16_recursion", "deepest_omega_and_exp", format_case([
        (max(1, b // 2 + d), b)
        for b in [510510, 570570, 690690, 750750, 870870, 930930, 990990, 720720, 831600, 960960, 997920, 2**19, 3**12]
        for d in [-5, -1, 0, 1, 5]
    ]))

    suite.add("17_memory", "full_spf_and_buffers", format_case([
        (max(1, b // 2), b)
        for b in range(MAX_B - MAX_T + 1, MAX_B + 1)
    ]))

    prec_pairs = [
        (2, 1000000),
        (2, 999999),
        (2, 999983),
        (499999, 1000000),
        (500001, 1000000),
        (360360, 720720),
        (360361, 720720),
        (1, 999991),
        (2, 999991),
        (499995, 999991),
        (499996, 999991),
    ]
    if zero_pair != (1, 1):
        prec_pairs.append(zero_pair)
    suite.add("18_precision", "large_exact_halving", format_case(prec_pairs))

    suite.skip(
        "19_collision",
        "ADDLCMS indexes only by bounded integers 1..1000000 in a flat smallest-prime-factor array and uses no hash table.",
    )
    suite.skip(
        "20_heuristic_trap",
        "ADDLCMS asks for a single exact modular LCM sum per pair (a, b) with no greedy choice or heuristic step.",
    )

    extra_pairs = [
        (1, 10),
        (5, 10),
        (1, 100),
        (50, 100),
        (51, 100),
        (1, 1000),
        (500, 1000),
        (501, 1000),
        (1, 10000),
        (5000, 10000),
        (5001, 10000),
        (1, 100000),
        (50000, 100000),
        (50001, 100000),
    ]
    for idx, (a, b) in enumerate(extra_pairs):
        suite.add("04_structured", f"pow10_{idx:02d}", format_case([(a, b)]))

    suite.write()


if __name__ == "__main__":
    main()
