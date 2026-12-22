#!/usr/bin/env python3
from functools import lru_cache
from pathlib import Path
import random
import sys

MOD = 100000007
MAX_N = 1000000
MAX_T = 100

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_dfs(target):
    @lru_cache(None)
    def ways(position, last_diff):
        if position == target:
            return 1
        total = 0
        for diff in range(last_diff + 1, position + 1):
            if position % diff == 0:
                nxt = position + diff
                while nxt <= target:
                    total = (total + ways(nxt, diff)) % MOD
                    nxt += diff
        return total

    answer = 0
    for nxt in range(2, target + 1):
        answer = (answer + ways(nxt, 1)) % MOD
    return answer


def build_table_by_divisors(limit):
    spf = list(range(limit + 1))
    factor = 2
    while factor * factor <= limit:
        if spf[factor] == factor:
            for multiple in range(factor * factor, limit + 1, factor):
                if spf[multiple] == multiple:
                    spf[multiple] = factor
        factor += 1
    running = [0] * (limit + 1)
    running[1] = 1
    answers = [0] * (limit + 1)
    half = limit // 2
    for value in range(2, limit + 1):
        divisors = [1]
        rem = value
        while rem > 1:
            prime = spf[rem]
            power = 1
            snapshot = list(divisors)
            while rem % prime == 0:
                rem //= prime
                power *= prime
                divisors.extend(base * power for base in snapshot)
        divisors.sort()
        prefix = 0
        for div in divisors:
            current = running[div]
            if div <= half:
                nxt_val = current + prefix
                if nxt_val >= MOD:
                    nxt_val -= MOD
                running[div] = nxt_val
            prefix += current
            if prefix >= MOD:
                prefix -= MOD
        answers[value] = prefix
    return answers


def build_table_by_sieve(limit):
    pref = [1] * (limit + 1)
    pref[0] = 0
    pref[1] = 0
    for diff in range(2, limit // 2 + 1):
        running = pref[diff]
        for multiple in range(diff + diff, limit + 1, diff):
            combined = pref[multiple] + running
            if combined >= MOD:
                combined -= MOD
            pref[multiple] = combined
            running = combined
    return pref


ANSWERS = build_table_by_divisors(MAX_N)
assert ANSWERS[5] == 1 and ANSWERS[10] == 6
for check_n in range(2, 31):
    assert ANSWERS[check_n] == brute_dfs(check_n)
SIEVE_CHECK = build_table_by_sieve(5000)
for check_n in range(2, 5001):
    assert ANSWERS[check_n] == SIEVE_CHECK[check_n]
for prime_candidate in (2, 3, 5, 7, 11, 13, 17, 19, 97, 997, 999983):
    assert ANSWERS[prime_candidate] == 1


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    values = [int(tok) for tok in tokens[1 : 1 + count]]
    assert len(values) == count
    for val in values:
        assert 2 <= val <= MAX_N
    return "".join(f"{ANSWERS[val]}\n" for val in values)


def fmt(values):
    return f"{len(values)}\n" + "\n".join(str(v) for v in values) + "\n"


def make_random_block(rng, per_seed):
    values = []
    for idx in range(per_seed):
        bucket = idx % 5
        if bucket == 0:
            values.append(rng.randint(2, 200))
        elif bucket == 1:
            values.append(rng.randint(201, 20000))
        elif bucket == 2:
            values.append(rng.randint(20001, 300000))
        elif bucket == 3:
            values.append(rng.randint(300001, MAX_N))
        else:
            values.append(rng.randint(2, MAX_N // 12) * 12)
    rng.shuffle(values)
    return fmt(values)


def main():
    best_output_n = max(range(2, MAX_N + 1), key=lambda n: ANSWERS[n])
    max_output_bytes = MAX_T * (len(str(ANSWERS[best_output_n])) + 1)
    max_input_bytes = len(fmt([MAX_N] * MAX_T).encode("utf-8"))

    suite = Suite(
        "PROGPROG",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("2\n5\n10\n")

    suite.add("02_tiny", "n2", fmt([2]))
    suite.add("02_tiny", "n3", fmt([3]))
    suite.add("02_tiny", "n4", fmt([4]))
    suite.add("02_tiny", "small_all", fmt(list(range(2, 12))))

    suite.add("03_boundary", "min_max", fmt([2, MAX_N]))
    suite.add("03_boundary", "near_max", fmt(list(range(MAX_N - 5, MAX_N + 1))))
    suite.add(
        "03_boundary",
        "loop_splits",
        fmt([333332, 333333, 333334, 499999, 500000, 500001, 666666, 666667]),
    )
    suite.add("03_boundary", "first_mod", fmt([263, 264, 265, 266]))

    primes = [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
        97, 997, 9973, 100003, 499979, 500009, 999959, 999961, 999979, 999983,
    ]
    suite.add("04_structured", "primes", fmt(primes))
    suite.add("04_structured", "powers_of_two", fmt([1 << k for k in range(1, 20)]))
    highly_composite = [
        6, 12, 24, 36, 48, 60, 120, 180, 240, 360,
        720, 840, 1260, 1680, 2520, 5040, 7560, 10080, 15120, 20160,
        25200, 27720, 45360, 55440, 83160, 110880, 166320, 221760, 277200, 332640,
        498960, 554400, 665280, 720720,
    ]
    suite.add("04_structured", "highly_composite", fmt(highly_composite))
    suite.add("04_structured", "sorted_asc", fmt([10000 * i for i in range(1, 51)]))
    suite.add("04_structured", "sorted_desc", fmt([10000 * i for i in range(50, 0, -1)]))
    suite.add("04_structured", "all_equal_720720", fmt([720720] * MAX_T))
    suite.add("04_structured", "alternating", fmt([2 if i % 2 == 0 else 999999 for i in range(MAX_T)]))

    top_multiples = [999960 - 2520 * i for i in range(50)]
    suite.add("05_adversarial", "divisor_rich_top", fmt(top_multiples))
    suite.add("05_adversarial", "single_max", fmt([MAX_N]))
    suite.add("05_adversarial", "single_large_prime", fmt([999983]))
    suite.add(
        "05_adversarial",
        "squares_semiprimes",
        fmt([4, 9, 25, 49, 121, 169, 998001, 994009, 990025, 999991]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_T)

    suite.exhaustive_cases(
        lambda: [
            ("r_2_101", fmt(list(range(2, 102)))),
            ("r_102_201", fmt(list(range(102, 202)))),
            ("r_202_301", fmt(list(range(202, 302)))),
        ]
    )

    suite.add("08_max_input", "all_million", fmt([MAX_N] * MAX_T))
    suite.add("08_max_input", "top_hundred", fmt([MAX_N - i for i in range(MAX_T)]))

    top_out_values = sorted(range(2, MAX_N + 1), key=lambda n: ANSWERS[n], reverse=True)
    suite.add("09_max_output", "max_digit_repeat", fmt([best_output_n] * MAX_T))
    suite.add("09_max_output", "top_outputs", fmt(top_out_values[:MAX_T]))

    suite.add("10_format", "blank_lines", "4\n\n5\n\n\n10\n\n12\n\n1000\n")
    suite.add("10_format", "spare_spaces", "  5  \n   2   4   6   \n  10   100  \n")
    suite.add("10_format", "single_line", "8 2 3 4 5 6 10 12 100\n")

    suite.add(
        "11_state",
        "max_then_tiny",
        fmt([MAX_N, 2, MAX_N, 3, 5, 10, 720720, 2, 999983, 12]),
    )
    suite.add(
        "11_state",
        "repeated_pairs",
        fmt([5 if i % 2 == 0 else 10 for i in range(MAX_T)]),
    )

    low_out_values = sorted(range(2, MAX_N + 1), key=lambda n: ANSWERS[n])
    zero_candidates = [n for n in low_out_values if ANSWERS[n] == 0]
    suite.add("12_numeric", "mod_threshold", fmt([262, 263, 264, 265, 266, 267, 268, 269, 270, 500, 1000]))
    numeric_extremes = top_out_values[:10] + low_out_values[:5] + ([zero_candidates[0]] if zero_candidates else [])
    suite.add("12_numeric", "extreme_residues", fmt(numeric_extremes))
    suite.add("12_numeric", "large_powers_and_max", fmt([65536, 131072, 262144, 524288, 999999, MAX_N]))

    suite.add("13_long_run", "hundred_997920", fmt([997920] * MAX_T))
    pattern_high = [MAX_N, 999999, 999983, 720720, 999960]
    suite.add("13_long_run", "hundred_mixed_high", fmt([pattern_high[i % len(pattern_high)] for i in range(MAX_T)]))

    extreme_mix = [2, MAX_N, 999983, 720720, best_output_n, 264, 333333, 500000, 999960, 12]
    suite.add(
        "14_extreme",
        "combined",
        fmt([extreme_mix[i % len(extreme_mix)] for i in range(MAX_T)]),
    )

    suite.add("15_envelope", "leading_zeros", "003\n0000005\n0000010\n01000000\n")
    raw_crlf = "4\r\n\t5 \t\r\n10\t\r\n  12  \r\n1000000"
    suite.add("15_envelope", "crlf_tabs_no_eof_nl", raw_crlf, expected=oracle(raw_crlf), raw=True)
    raw_ws = "3\n  2   \n\t720720\t\n   " + str(best_output_n) + "  "
    suite.add("15_envelope", "trailing_ws_no_nl", raw_ws, expected=oracle(raw_ws), raw=True)

    suite.skip(
        "16_recursion",
        "Iterative divisor prefix DP uses no recursion or graph chain; input contains only T <= 100 integers N <= 1000000.",
    )
    suite.add("17_memory", "max_allocation_pair", fmt([999998, MAX_N]))
    suite.skip(
        "18_precision",
        "All outputs are exact counts of integer arithmetic progressions modulo 100000007 without floating point rounding.",
    )
    suite.skip(
        "19_collision",
        "Solution indexes a dense array prefixWays[0..maxN] directly by integer divisor without any hash table or key hashing.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Exact counting DP modulo 100000007 over all valid divisor progressions has no greedy or heuristic decision to trap.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}, "
        f"best_out_n={best_output_n} ({ANSWERS[best_output_n]}), "
        f"zeros={len(zero_candidates)}"
    )


if __name__ == "__main__":
    main()
