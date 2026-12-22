#!/usr/bin/env python3
import math
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ANSWER_MOD = 1000000007
MAX_INPUT_BYTES = 130006
MAX_OUTPUT_BYTES = 100000
MAX_N = 10**12
MAX_T = 10000

FACTOR_CACHE = {}


def build_spf(limit):
    spf = list(range(limit + 1))
    top = math.isqrt(limit)
    for num in range(2, top + 1):
        if spf[num] == num:
            step = num
            for mult in range(num * num, limit + 1, step):
                if spf[mult] == mult:
                    spf[mult] = num
    return spf


SPF_LIMIT = 1000000
SPF = build_spf(SPF_LIMIT)
SMALL_PRIMES = [num for num in range(2, 1000) if SPF[num] == num]


def is_prime_oracle(value):
    if value <= SPF_LIMIT:
        return value >= 2 and SPF[value] == value
    for prime in SMALL_PRIMES:
        if value % prime == 0:
            return False
    odd = value - 1
    shifts = 0
    while odd % 2 == 0:
        odd //= 2
        shifts += 1
    for base in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if base >= value:
            continue
        cur = pow(base, odd, value)
        if cur == 1 or cur == value - 1:
            continue
        for _ in range(shifts - 1):
            cur = (cur * cur) % value
            if cur == value - 1:
                break
        else:
            return False
    return True


def rho_split_oracle(value):
    if value % 2 == 0:
        return 2
    root = math.isqrt(value)
    if root * root == value:
        return root
    offset = 1
    while True:
        slow = 2
        fast = 2
        divisor = 1
        while divisor == 1:
            slow = (slow * slow + offset) % value
            fast = (fast * fast + offset) % value
            fast = (fast * fast + offset) % value
            divisor = math.gcd(abs(slow - fast), value)
        if divisor < value:
            return divisor
        offset += 1


def factor_map(value):
    cached = FACTOR_CACHE.get(value)
    if cached is not None:
        return cached
    counts = {}
    stack = [value]
    while stack:
        cur = stack.pop()
        if cur <= 1:
            continue
        if cur <= SPF_LIMIT:
            while cur > 1:
                prime = SPF[cur]
                counts[prime] = counts.get(prime, 0) + 1
                cur //= prime
            continue
        for prime in SMALL_PRIMES:
            if prime * prime > cur:
                break
            while cur % prime == 0:
                counts[prime] = counts.get(prime, 0) + 1
                cur //= prime
        if cur <= 1:
            continue
        if cur <= SPF_LIMIT:
            while cur > 1:
                prime = SPF[cur]
                counts[prime] = counts.get(prime, 0) + 1
                cur //= prime
            continue
        if is_prime_oracle(cur):
            counts[cur] = counts.get(cur, 0) + 1
            continue
        divisor = rho_split_oracle(cur)
        stack.append(divisor)
        stack.append(cur // divisor)
    FACTOR_CACHE[value] = counts
    return counts


def solve_value(value):
    factors = factor_map(value)
    result = 1
    for prime, exp in factors.items():
        if exp <= 4 and prime <= 10**6:
            num = pow(prime, 2 * exp + 1) + 1
            den = num // (prime + 1)
            ratio = num // den
            result = (result * ratio) % ANSWER_MOD
        else:
            result = (result * (prime + 1)) % ANSWER_MOD
    return result


def literal_ratio(value):
    factors = factor_map(value)
    numerator = 1
    for prime, exp in factors.items():
        numerator *= pow(prime, 2 * exp + 1) + 1
    denominator = sum(value // math.gcd(value, idx) for idx in range(1, value + 1))
    assert numerator % denominator == 0
    return (numerator // denominator) % ANSWER_MOD


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    out_lines = []
    for idx in range(1, test_count + 1):
        out_lines.append(str(solve_value(int(tokens[idx]))))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(values):
    return f"{len(values)}\n" + "\n".join(str(val) for val in values) + "\n"


def collect_primes_down(start, count):
    found = []
    cur = start if start % 2 == 1 else start - 1
    while len(found) < count and cur >= 2:
        if is_prime_oracle(cur):
            found.append(cur)
        cur -= 2
    return found


def build_carmichaels():
    return [
        561, 1105, 1729, 2465, 2821, 6601, 8911, 10585, 15841, 29341,
        41041, 46657, 52633, 62745, 63973, 75361, 101101, 115921, 126217,
        162401, 172081, 188461, 252601, 278545, 294409, 314821, 334153,
        340561, 399001, 410041, 449065, 488881, 512461, 530881, 552721,
        656601, 658801, 670033, 748657, 825265, 838201, 852841, 997633,
        1024651, 1033669, 1050985, 1082809, 1152271, 1193221, 1461241,
        1615681, 1773289, 1857241, 1909001, 2100901, 2113921, 2433601,
        2455921, 2508013, 25326001, 3215031751,
        3 * 11 * 17, 5 * 13 * 17, 7 * 13 * 19, 19 * 37 * 73,
        37 * 73 * 109, 13 * 37 * 61, 7 * 19 * 67,
        99991 * 199981,
    ]


def build_pseudoprimes():
    candidates = [
        341, 561, 645, 1105, 1387, 1729, 1905, 2047, 2465, 2701, 2821,
        3277, 4033, 4369, 4371, 4681, 5461, 6601, 7957, 8321, 8481,
        8911, 10261, 13747, 14491, 15841, 19951, 23001, 25326001,
        1373653, 3215031751, 25326001, 1662803, 4759123141,
        1662803 * 101, 1662803 * 599999,
        31 * 73, 2 * 7 * 61, 7 * 61 * 101,
    ]
    base_p = [1009, 1013, 1019, 1031, 1061, 2003, 10007, 100003, 300007, 500009, 700001]
    for prime in base_p:
        for mult in (2, 3, 4, 6):
            cand = prime * (mult * prime - 1)
            if 2 <= cand <= MAX_N:
                candidates.append(cand)
            cand2 = prime * (mult * prime + 1)
            if 2 <= cand2 <= MAX_N:
                candidates.append(cand2)
    return [val for val in candidates if 2 <= val <= MAX_N]


def verify_self_checks():
    for num in range(2, 201):
        assert solve_value(num) == literal_ratio(num), f"mismatch at {num}"
    assert solve_value(2) == 3
    assert solve_value(4) == 3
    assert solve_value(6) == 12
    assert solve_value(12) == 12
    assert solve_value(561) == (3 + 1) * (11 + 1) * (17 + 1)
    assert solve_value(999983 * 999983) == 999984
    assert solve_value(10**12) == 18


def main():
    verify_self_checks()
    suite = Suite(
        "NUMTRY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n2\n4\n")

    suite.add("02_tiny", "min_two", format_case([2]))
    suite.add("02_tiny", "min_three", format_case([3]))
    suite.add("02_tiny", "first_twenty", format_case(list(range(2, 22))))

    primes_top = collect_primes_down(MAX_N - 1, MAX_T)
    primes_mid = collect_primes_down(999999, MAX_T)
    primes_nine = collect_primes_down(999999999, MAX_T)
    primes_4d = [num for num in range(9001, 10000, 2) if is_prime_oracle(num)]

    boundary_vals = [
        2, 3, 4, 5, 6, 7, 8, 9, 10,
        1679, 1681, 1682,
        10200, 10201, 10202,
        1373652, 1373653, 1373654,
        1662802, 1662803, 1662804,
        9080190, 9080191, 9080192,
        25326000, 25326001, 25326002,
        1000000006, 1000000007, 1000000008, 1000000009,
        3215031750, 3215031751, 3215031752,
        4759123140, 4759123141, 4759123142,
        primes_mid[0] * primes_mid[0],
        primes_mid[0] * primes_mid[1],
        primes_top[0],
        MAX_N - 2,
        MAX_N - 1,
        MAX_N,
    ]
    suite.add("03_boundary", "limits_and_thresholds", format_case(boundary_vals))
    suite.add("03_boundary", "max_n_only", format_case([MAX_N]))
    suite.add("03_boundary", "largest_prime", format_case([primes_top[0]]))

    powers_two = [1 << shift for shift in range(1, 40) if (1 << shift) <= MAX_N]
    powers_three = []
    cur = 3
    while cur <= MAX_N:
        powers_three.append(cur)
        cur *= 3
    primorials = []
    prod = 1
    for prime in SMALL_PRIMES:
        if prod * prime > MAX_N:
            break
        prod *= prime
        primorials.append(prod)
    suite.add("04_structured", "powers_of_two", format_case(powers_two))
    suite.add("04_structured", "powers_of_three", format_case(powers_three))
    suite.add("04_structured", "primorials", format_case(primorials))
    suite.add("04_structured", "consecutive_top", format_case(list(range(MAX_N - 99, MAX_N + 1))))
    suite.add("04_structured", "all_equal_prime_sq", format_case([primes_mid[0] * primes_mid[0]] * 200))
    suite.add("04_structured", "sorted_and_reverse", format_case(list(range(2, 102)) + list(range(101, 1, -1))))

    carmichaels = [val for val in build_carmichaels() if 2 <= val <= MAX_N]
    pseudoprimes = build_pseudoprimes()
    large_squares = [prime * prime for prime in primes_mid[:300]]
    big_carmichael = []
    for k in range(1, 500):
        p1 = 6 * k + 1
        p2 = 12 * k + 1
        p3 = 18 * k + 1
        val = p1 * p2 * p3
        if val <= MAX_N and is_prime_oracle(p1) and is_prime_oracle(p2) and is_prime_oracle(p3):
            big_carmichael.append(val)
    suite.add("05_adversarial", "carmichael_and_sps", format_case(carmichaels + pseudoprimes + big_carmichael))
    suite.add("05_adversarial", "large_prime_squares", format_case(large_squares))
    adv_mix = []
    for idx in range(250):
        adv_mix.append(primes_mid[idx] * primes_mid[idx + 5])
        adv_mix.append(primes_top[idx])
        adv_mix.append(primes_4d[idx % len(primes_4d)] * primes_4d[(idx * 7 + 3) % len(primes_4d)] * primes_4d[(idx * 13 + 5) % len(primes_4d)])
    suite.add("05_adversarial", "mixed_traps", format_case(adv_mix))

    def make_random_block(rng, count):
        values = []
        for idx in range(count):
            kind = idx % 8
            if kind == 0:
                values.append(rng.randint(2, 1000))
            elif kind == 1:
                values.append(rng.randint(1001, 10**6))
            elif kind == 2:
                values.append(rng.randint(10**6 + 1, MAX_N))
            elif kind == 3:
                values.append(primes_top[rng.randrange(len(primes_top))])
            elif kind == 4:
                prime = primes_mid[rng.randrange(len(primes_mid))]
                values.append(prime * prime)
            elif kind == 5:
                first = primes_mid[rng.randrange(500)]
                second = primes_mid[rng.randrange(500, 3000)]
                while first * second > MAX_N:
                    second = primes_mid[rng.randrange(500, 3000)]
                values.append(first * second)
            elif kind == 6:
                a = primes_4d[rng.randrange(len(primes_4d))]
                b = primes_4d[rng.randrange(len(primes_4d))]
                c = primes_4d[rng.randrange(len(primes_4d))]
                values.append(a * b * c)
            else:
                values.append(rng.randint(2, 10**9))
        return format_case(values)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("range_2_to_250", format_case(list(range(2, 251)))),
        ("prime_powers_1000", format_case(sorted({
            pow(prime, exp)
            for prime in SMALL_PRIMES
            if prime <= 1000
            for exp in range(1, 12)
            if pow(prime, exp) <= 1000
        }))),
    ])

    max_input_vals = [MAX_N - idx for idx in range(MAX_T)]
    suite.add("08_max_input", "ten_thousand_twelve_digits", format_case(max_input_vals))

    suite.add("09_max_output", "ten_thousand_nine_digit_ans", format_case(primes_nine))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "   5   \n\n  2  \n\n  4\n  561   \n\n1000000000000  \n   999999999989\n",
        raw=True,
    )

    state_block = [2, 4, 561, 1000000007, primes_mid[0] * primes_mid[0], primes_mid[0] * primes_mid[1], MAX_N, 12]
    suite.add("11_state", "repeated_mixed_blocks", format_case(state_block * 25))

    numeric_vals = [
        2, 1000000007, 1000000007 * 2, 1000000007 * 997,
        1000000009, 1000000009 * 3,
        1662803 * 1662803,
        primes_mid[0] * primes_mid[0],
        primes_mid[0] * primes_mid[1],
        primes_top[0],
        primorials[-1],
        2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23 * 29 * 31,
        2**39,
        3**25,
        5**17,
        7**14,
        11**11,
        MAX_N - 1,
        MAX_N,
    ]
    suite.add("12_numeric", "mod_and_overflow_edges", format_case(numeric_vals))

    suite.add("13_long_run", "primes_10k", format_case(primes_top))
    suite.add("13_long_run", "squares_10k", format_case([prime * prime for prime in primes_mid]))
    rng_semi = random.Random(20261313)
    primes_top_mid = [prime for prime in primes_mid if prime >= 900000]
    semi_bal = []
    for _ in range(MAX_T):
        first = primes_top_mid[rng_semi.randrange(len(primes_top_mid))]
        second = primes_top_mid[rng_semi.randrange(len(primes_top_mid))]
        while first == second or first * second > MAX_N:
            second = primes_top_mid[rng_semi.randrange(len(primes_top_mid))]
        semi_bal.append(first * second)
    suite.add("13_long_run", "semi_bal_10k", format_case(semi_bal))
    rng_tri = random.Random(20261314)
    tri_vals = []
    for _ in range(MAX_T):
        a = primes_4d[rng_tri.randrange(len(primes_4d))]
        b = primes_4d[rng_tri.randrange(len(primes_4d))]
        c = primes_4d[rng_tri.randrange(len(primes_4d))]
        tri_vals.append(a * b * c)
    suite.add("13_long_run", "tri_10k", format_case(tri_vals))
    mixed_long = []
    for idx in range(MAX_T):
        bucket = idx % 5
        if bucket == 0:
            mixed_long.append(primes_top[idx])
        elif bucket == 1:
            mixed_long.append(semi_bal[idx])
        elif bucket == 2:
            mixed_long.append(primes_mid[idx] * primes_mid[idx])
        elif bucket == 3:
            mixed_long.append(tri_vals[idx])
        else:
            mixed_long.append(carmichaels[idx % len(carmichaels)])
    suite.add("13_long_run", "mixed_10k", format_case(mixed_long))

    extreme_vals = []
    for idx in range(MAX_T // 2):
        extreme_vals.append(primes_top[idx])
        extreme_vals.append(semi_bal[idx])
    suite.add("14_extreme", "max_t_max_n_combined", format_case(extreme_vals))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n2\n4\n1000000000000",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros",
        "0004\r\n\t00002   \r\n\r\n0000004\t\r\n  00561\r\n0001000000000000",
        raw=True,
    )

    precision_vals = []
    for root in (100, 101, 1000, 10000, 31622, 100000, 500000, 999983, 999999, 1000000):
        sq = root * root
        for delta in (-1, 0, 1):
            cand = sq + delta
            if 2 <= cand <= MAX_N:
                precision_vals.append(cand)
    suite.add("18_precision", "sqrt_neighborhoods", format_case(precision_vals))

    suite.skip(
        "16_recursion",
        "factor decomposition uses a fixed 32-element iterative stack with zero recursion for n up to 10^12",
    )
    suite.skip(
        "17_memory",
        "the program stores only the input buffer and pending queries under 500 KB with no table sized by n",
    )
    suite.skip(
        "19_collision",
        "the program uses no hash table or dictionary so key collision attacks cannot alter runtime or output",
    )
    suite.skip(
        "20_heuristic_trap",
        "deterministic Miller-Rabin and exact trial plus Pollard-Rho factorization use no greedy heuristic",
    )

    suite.write()


if __name__ == "__main__":
    main()
