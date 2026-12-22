#!/usr/bin/env python3
import math
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

LIMIT_MAX = (1 << 62) - 1
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
ORACLE_CACHE = {}


def is_prime(num):
    if num < 2:
        return False
    for prime in SMALL_PRIMES:
        if num == prime:
            return True
        if num % prime == 0:
            return False
    odd_part = num - 1
    shift = 0
    while (odd_part & 1) == 0:
        odd_part >>= 1
        shift += 1
    for base in MR_BASES:
        if base >= num:
            continue
        cur = pow(base, odd_part, num)
        if cur == 1 or cur == num - 1:
            continue
        composite = True
        for _ in range(shift - 1):
            cur = (cur * cur) % num
            if cur == num - 1:
                composite = False
                break
        if composite:
            return False
    return True


def pollard_brent(num):
    if (num & 1) == 0:
        return 2
    for c_val in range(1, 1000):
        tortoise = 2
        hare = 2
        power = 1
        step_len = 1
        divisor = 1
        while divisor == 1:
            tortoise = hare
            for _ in range(power):
                hare = (hare * hare + c_val) % num
            acc = 1
            count = 0
            while count < power and divisor == 1:
                saved = hare
                limit = min(64, power - count)
                for _ in range(limit):
                    hare = (hare * hare + c_val) % num
                    acc = (acc * abs(tortoise - hare)) % num
                divisor = math.gcd(acc, num)
                count += limit
            power *= 2
            step_len += 1
            if divisor == num:
                hare = saved
                while True:
                    hare = (hare * hare + c_val) % num
                    divisor = math.gcd(abs(tortoise - hare), num)
                    if divisor > 1:
                        break
        if divisor < num:
            return divisor
    raise RuntimeError(f"failed to factor {num}")


def factorize(num):
    counts = Counter()
    stack = [num]
    while stack:
        cur = stack.pop()
        if cur <= 1:
            continue
        for prime in SMALL_PRIMES:
            while cur % prime == 0:
                counts[prime] += 1
                cur //= prime
        if cur == 1:
            continue
        if is_prime(cur):
            counts[cur] += 1
            continue
        split = pollard_brent(cur)
        stack.append(split)
        stack.append(cur // split)
    return sorted(counts.items())


def factor_pairs_oracle(target):
    if target in ORACLE_CACHE:
        return ORACLE_CACHE[target]
    if target < 9:
        ORACLE_CACHE[target] = []
        return []
    factors = factorize(target)
    sqrt_target = math.isqrt(target)
    pairs = []

    def walk(idx, cur_div):
        if idx == len(factors):
            if cur_div >= 3:
                left_val = cur_div + 1
                left_root = math.isqrt(left_val)
                if left_root * left_root == left_val:
                    right_val = target // cur_div + 1
                    right_root = math.isqrt(right_val)
                    if right_root * right_root == right_val and left_root <= right_root:
                        pairs.append((left_root, right_root))
            return
        prime, exp = factors[idx]
        val = cur_div
        for _ in range(exp + 1):
            if val > sqrt_target:
                break
            walk(idx + 1, val)
            val *= prime

    walk(0, 1)
    pairs.sort()
    ORACLE_CACHE[target] = pairs
    return pairs


def format_case(case_idx, target):
    pairs = factor_pairs_oracle(target)
    if not pairs:
        return f"Case #{case_idx}:\nFor n={target} there is no almost square factorisation."
    expr = "=".join(f"({first}^2-1)*({second}^2-1)" for first, second in pairs)
    return f"Case #{case_idx}:\n{target}={expr}"


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    lines = []
    for case_idx in range(1, case_count + 1):
        target = int(tokens[case_idx])
        lines.append(format_case(case_idx, target))
    return "\n".join(lines) + "\n"


def pack_cases(values):
    for val in values:
        assert 0 < val <= LIMIT_MAX, f"out of range: {val}"
    return f"{len(values)}\n" + "\n".join(str(val) for val in values)


def make_pair_value(first, second):
    return (first * first - 1) * (second * second - 1)


def make_random_block(rng, per_seed):
    values = []
    for idx in range(per_seed):
        mode = idx % 5
        if mode == 0:
            first = rng.randint(2, 46340)
            max_second = math.isqrt(LIMIT_MAX // (first * first - 1) + 1)
            second = rng.randint(first, min(max_second, max(first, 100000)))
            values.append(make_pair_value(first, second))
        elif mode == 1:
            first = rng.randrange(2, 46340, 2)
            max_second = math.isqrt(LIMIT_MAX // (first * first - 1) + 1)
            second = rng.randrange(first, min(max_second, max(first + 2, 100000)) | 1, 2)
            if second < first:
                second = first
            val = make_pair_value(first, second)
            if val <= LIMIT_MAX:
                values.append(val)
            else:
                values.append(make_pair_value(2, rng.randint(2, 1000)))
        elif mode == 2:
            values.append(rng.randint(1, 10**6))
        elif mode == 3:
            values.append(rng.randint(1, 10**12))
        else:
            values.append(rng.randint(10**12, LIMIT_MAX))
    return pack_cases(values)


def main():
    assert factor_pairs_oracle(9) == [(2, 2)]
    assert factor_pairs_oracle(100) == []
    assert factor_pairs_oracle(546939993600) == [
        (31, 23869),
        (34, 21761),
        (271, 2729),
        (351, 2107),
        (701, 1055),
    ]
    assert factor_pairs_oracle(3467754019458593280) == [(20513, 90781)]

    suite = Suite(
        "HS10SQFT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=20005,
        max_output_bytes=128893,
    )

    suite.sample(
        "4\n"
        "546939993600\n"
        "100\n"
        "172569415200\n"
        "3467754019458593280\n"
    )

    suite.add("02_tiny", "single_one", pack_cases([1]))
    suite.add("02_tiny", "single_nine", pack_cases([9]))
    suite.add("02_tiny", "single_miss_8", pack_cases([8]))
    suite.add("02_tiny", "tiny_mix", pack_cases([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 24, 25, 63, 64, 65, 72, 100]))

    max_even_sq = make_pair_value(46340, 46340)
    max_odd_sq = make_pair_value(46339, 46339)
    max_b_for_2 = math.isqrt(LIMIT_MAX // 3 + 1)
    max_b_for_3 = math.isqrt(LIMIT_MAX // 8 + 1)
    max_b_for_4 = math.isqrt(LIMIT_MAX // 15 + 1)
    max_b_for_5 = math.isqrt(LIMIT_MAX // 24 + 1)
    suite.add("03_boundary", "extremes", pack_cases([
        1, 8, 9, 10, 63, 64, 65,
        max_even_sq,
        max_odd_sq,
        make_pair_value(46339, 46340),
        make_pair_value(46340, 46341),
        make_pair_value(2, max_b_for_2),
        make_pair_value(3, max_b_for_3),
        make_pair_value(4, max_b_for_4),
        make_pair_value(5, max_b_for_5),
        LIMIT_MAX - 1,
        LIMIT_MAX,
    ]))

    suite.add("04_structured", "equal_roots_squares", pack_cases([make_pair_value(val, val) for val in range(2, 120)]))
    suite.add("04_structured", "ascending_even_pairs", pack_cases([make_pair_value(val, val + 2) for val in range(2, 120, 2)]))
    suite.add("04_structured", "descending_mixed", pack_cases([make_pair_value(val, val + 1) for val in range(120, 1, -1)]))
    suite.add("04_structured", "repeated_rich", pack_cases([546939993600, 588107520] * 25))
    suite.add("04_structured", "alternating_hit_miss", pack_cases([val for pair in [(9, 10), (24, 25), (64, 65), (546939993600, 100)] for val in pair] * 10))
    suite.add("04_structured", "all_mod8_1_or_5", pack_cases([make_pair_value(first, second) for first in range(2, 30, 2) for second in range(first, first + 10, 2)]))
    suite.add("04_structured", "all_coprime_to_3", pack_cases([make_pair_value(first, second) for first in range(3, 45, 3) for second in range(first, first + 9, 3)]))

    top_mult_24 = (LIMIT_MAX // 24) * 24
    top_mult_720720 = (LIMIT_MAX // 720720) * 720720
    near_squares = []
    for base_root in (1000, 10000, 32768, 46340, 100000, 1000000, 1000000000):
        prod_base = make_pair_value(2, base_root)
        for delta in (-2, -1, 0, 1, 2):
            cand = prod_base + delta * 3
            if 0 < cand <= LIMIT_MAX:
                near_squares.append(cand)
    suite.add("05_adversarial", "near_squares_and_large_mults", pack_cases(
        near_squares + [top_mult_24 - i * 24 for i in range(40)] + [top_mult_720720 - i * 720720 for i in range(40)]
    ))
    odd_mod3_nonzero = [val for i in range(100) if ((val := (LIMIT_MAX - i * 24) | 1) % 3) == 1]
    suite.add("05_adversarial", "odd_coprime_3_branch", pack_cases(odd_mod3_nonzero + [make_pair_value(6, 12), make_pair_value(6, 18), make_pair_value(12, 18)]))
    suite.add("05_adversarial", "max_root_hits", pack_cases([
        make_pair_value(46338, 46340),
        make_pair_value(46339, 46340),
        make_pair_value(46336, 46342),
        make_pair_value(46332, 46348),
        make_pair_value(46326, 46354),
        make_pair_value(32767, 32769),
        make_pair_value(32768, 32768),
        make_pair_value(32768, 32769),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=30)

    suite.add("07_exhaustive", "range_1_to_500", pack_cases(list(range(1, 501))))
    suite.add("07_exhaustive", "range_501_to_1000", pack_cases(list(range(501, 1001))))

    suite.add("08_max_input", "thousand_19digit_mult24", pack_cases([top_mult_24 - i * 24 for i in range(1000)]))

    suite.add("09_max_output", "thousand_rich_546939993600", pack_cases([546939993600] * 1000))

    suite.add("10_format", "spaces_and_blanks", "  5  \n\n   546939993600   \n\n  100\n   \n  9   \n\n  64  \n  3467754019458593280  \n")

    suite.add("11_state", "rich_miss_rich", pack_cases([
        546939993600, 1, 588107520, 2, 241920, 100, 1048320, 4611686018427387903,
        9, 8, 64, 65, 172569415200, 7, 3467754019458593280, 3,
    ] * 10))

    suite.add("12_numeric", "bit_boundaries", pack_cases([
        1, 2, 3, 7, 8, 9, 24, 64,
        (1 << 32) - 1, 1 << 32, (1 << 32) + 1,
        (1 << 53) - 1, 1 << 53, (1 << 53) + 1,
        (1 << 60) - 1, (1 << 61) - 1,
        LIMIT_MAX - 25, LIMIT_MAX - 16, LIMIT_MAX - 8, LIMIT_MAX - 1, LIMIT_MAX,
        make_pair_value(2, max_b_for_2),
        make_pair_value(3, max_b_for_3),
        make_pair_value(46340, 46340),
        make_pair_value(46339, 46339),
        make_pair_value(46340, 46341),
    ]))

    suite.add("13_long_run", "thousand_mult720720", pack_cases([top_mult_720720 - i * 720720 for i in range(1000)]))

    extreme_list = [
        max_even_sq, max_odd_sq, make_pair_value(46340, 46341),
        make_pair_value(2, max_b_for_2), make_pair_value(3, max_b_for_3),
        546939993600, 588107520, (1 << 53) + 1, LIMIT_MAX,
    ]
    while len(extreme_list) < 1000:
        extreme_list.append(top_mult_24 - (len(extreme_list) * 24))
    suite.add("14_extreme", "combined_maxima", pack_cases(extreme_list))

    envelope_raw = (
        "  0005  \t \r\n"
        "00000546939993600\t\r\n"
        "\r\n"
        "  0100   \r\n"
        "00172569415200 \r\n"
        "  3467754019458593280\t\r\n"
        "00009"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", envelope_raw, expected=oracle(envelope_raw), raw=True)

    suite.skip("16_recursion", "Independent queries of single 62-bit integers define no graph, tree, or recursive input chain.")
    suite.skip("17_memory", "Statement limits T <= 1000 and n < 2^62, so total input fits under 21 KB with no large allocation axis.")

    precision_values = []
    for base_b in (67108864, 94906265, 134217728, 500000000, max_b_for_2 - 2, max_b_for_2 - 1, max_b_for_2):
        precision_values.append(make_pair_value(2, base_b))
    for base_b in (40000000, 94906265, max_b_for_3 - 2, max_b_for_3 - 1, max_b_for_3):
        precision_values.append(make_pair_value(3, base_b))
    for base_b in (1 << 26, (1 << 26) + 1, (1 << 27) - 1, 1 << 27):
        precision_values.append(make_pair_value(4, base_b))
    for offset in range(-5, 6):
        precision_values.append((1 << 53) + offset)
    precision_values = sorted({val for val in precision_values if 0 < val <= LIMIT_MAX})
    suite.add("18_precision", "float64_square_boundaries", pack_cases(precision_values))

    suite.skip("19_collision", "Output lists factorisations for each independent integer n with no user-supplied keys or hashable domain.")

    suite.add("20_heuristic_trap", "parity_mod3_order_traps", pack_cases([
        make_pair_value(2, 3),
        make_pair_value(4, 5),
        make_pair_value(6, 7),
        make_pair_value(2, 6),
        make_pair_value(4, 8),
        make_pair_value(6, 12),
        make_pair_value(3, 3),
        make_pair_value(10, 10),
        make_pair_value(32, 32),
        241920,
        1048320,
        588107520,
        546939993600,
        172569415200,
    ]))

    suite.write()


if __name__ == "__main__":
    main()
