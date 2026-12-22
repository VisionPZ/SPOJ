#!/usr/bin/env python3
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1_000_000_007
MAX_N = 100_000
MAX_T = 99_999


def brute_pure_count(n):
    total = 0
    full_range = range(2, n + 1)
    for mask in range(1 << (n - 1)):
        if not (mask & (1 << (n - 2))):
            continue
        subset = [val for idx, val in enumerate(full_range) if mask & (1 << idx)]
        ranks = {val: idx + 1 for idx, val in enumerate(subset)}
        cur = n
        while cur != 1 and cur in ranks:
            cur = ranks[cur]
        if cur == 1:
            total += 1
    return total


def classic_dp_table(limit):
    dp = [[0] * (limit + 1) for _ in range(limit + 1)]
    comb = [[0] * (limit + 1) for _ in range(limit + 1)]
    for row in range(limit + 1):
        comb[row][0] = 1
        for col in range(1, row + 1):
            comb[row][col] = (comb[row - 1][col - 1] + comb[row - 1][col]) % MOD
    answers = [0] * (limit + 1)
    for size in range(2, limit + 1):
        dp[size][1] = 1
        for rank in range(2, size):
            gap = size - rank - 1
            start_prev = max(1, rank - 1 - gap)
            acc = 0
            for prev_rank in range(start_prev, rank):
                acc = (acc + dp[rank][prev_rank] * comb[gap][rank - prev_rank - 1]) % MOD
            dp[size][rank] = acc
        answers[size] = sum(dp[size]) % MOD
    return answers


def build_oracle_table(limit):
    fact = np.ones(limit + 5, dtype=np.int64)
    for idx in range(1, limit + 5):
        fact[idx] = fact[idx - 1] * idx % MOD
    inv_fact = np.ones(limit + 5, dtype=np.int64)
    inv_fact[-1] = pow(int(fact[-1]), MOD - 2, MOD)
    for idx in range(limit + 3, -1, -1):
        inv_fact[idx] = inv_fact[idx + 1] * (idx + 1) % MOD
    pow2 = np.ones(limit + 5, dtype=np.int64)
    for idx in range(1, limit + 5):
        pow2[idx] = pow2[idx - 1] * 2 % MOD

    split_q = 150
    ans = np.zeros(limit + 1, dtype=np.int64)

    qs = np.arange(2, min(split_q, limit) + 1, dtype=np.int64)
    if len(qs) > 0:
        width = int(qs[-1]) + 1
        ring = np.zeros((width, len(qs)), dtype=np.int64)
        q_idx = np.arange(len(qs))
        ring[0] = 1
        ans[qs] += 1
        if limit >= 3:
            ring[1] = 1
            valid = qs + 1 <= limit
            ans[qs[valid] + 1] += 1
        for step in range(2, limit - 1):
            slot = step % width
            prev_slot = (step - 1) % width
            old_slot = (step - qs) % width
            val = (2 * ring[prev_slot] - ring[old_slot, q_idx]) % MOD
            ring[slot] = val
            target = step + qs
            valid = target <= limit
            if valid.all():
                ans[target] += val
            else:
                ans[target[valid]] += val[valid]
        ans %= MOD

    base_q = split_q + 1
    if base_q <= limit:
        max_p = limit // base_q
        for p in range(1, max_p + 1):
            offset = p * base_q
            span = limit - offset
            c_arr = np.empty(span + 1, dtype=np.int64)
            c_arr[0] = 1
            if span >= 1:
                rs = np.arange(1, span + 1, dtype=np.int64)
                c_arr[1:] = (
                    fact[rs + p - 2]
                    * inv_fact[p - 1]
                    % MOD
                    * inv_fact[rs]
                    % MOD
                    * pow2[rs - 1]
                    % MOD
                    * (rs + 2 * p - 2)
                    % MOD
                )
            rem = (span + 1) % p
            if rem:
                padded = np.concatenate([c_arr, np.zeros(p - rem, dtype=np.int64)])
            else:
                padded = c_arr
            t_arr = (np.cumsum(padded.reshape(-1, p), axis=0) % MOD).ravel()[: span + 1]
            if p & 1:
                ans[offset:] = (ans[offset:] + t_arr) % MOD
            else:
                ans[offset:] = (ans[offset:] - t_arr) % MOD

    def single_binomial_check(n):
        total = 0
        for p in range(1, n // 2 + 1):
            sign = 1 if (p & 1) else -1
            inv_pm1 = int(inv_fact[p - 1])
            sub = 0
            for q in range(2, n // p + 1):
                r = n - p * q
                if r == 0:
                    sub += 1
                else:
                    sub += (
                        int(fact[r + p - 2])
                        * inv_pm1
                        % MOD
                        * int(inv_fact[r])
                        % MOD
                        * int(pow2[r - 1])
                        % MOD
                        * (r + 2 * p - 2)
                        % MOD
                    )
            total = (total + sign * (sub % MOD)) % MOD
        return total

    dp_small = classic_dp_table(60)
    for n in range(2, 11):
        assert brute_pure_count(n) == int(ans[n]) == dp_small[n], f"brute mismatch at {n}"
    for n in range(2, 61):
        assert dp_small[n] == int(ans[n]), f"dp mismatch at {n}"
    assert int(ans[5]) == 5
    assert int(ans[6]) == 8
    assert int(ans[1000]) == single_binomial_check(1000)
    assert int(ans[limit]) == single_binomial_check(limit)
    return ans.tolist()


ANS = build_oracle_table(MAX_N)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    if count <= 0:
        return ""
    vals = [int(tok) for tok in tokens[1 : 1 + count]]
    lines = [f"Case #{idx + 1}: {ANS[val]}\n" for idx, val in enumerate(vals)]
    return "".join(lines)


def fmt_case(values):
    return f"{len(values)}\n" + "\n".join(str(v) for v in values) + "\n"


def main():
    max_digits = max(len(str(ANS[n])) for n in range(2, MAX_N + 1))
    best_digit_n = max(
        n for n in range(2, MAX_N) if len(str(ANS[n])) == max_digits
    )
    min_ans_n = min(range(2, MAX_N + 1), key=lambda n: (ANS[n], n))
    max_ans_n = max(range(2, MAX_N + 1), key=lambda n: (ANS[n], n))
    max_in_bytes = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_N}\n")
    max_out_bytes = sum(len(f"Case #{i}: {ANS[best_digit_n]}\n") for i in range(1, MAX_T + 1))

    suite = Suite(
        "EGCJPURE",
        oracle,
        Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample("2\n5\n6\n")

    suite.add("02_tiny", "min_two", fmt_case([2]))
    suite.add("02_tiny", "three", fmt_case([3]))
    suite.add("02_tiny", "four", fmt_case([4]))
    suite.add("02_tiny", "dup_twos", fmt_case([2, 2, 2]))
    suite.add("02_tiny", "tiny_mix", fmt_case([2, 3, 4, 5, 6]))

    suite.add("03_boundary", "max_n", fmt_case([MAX_N]))
    suite.add("03_boundary", "max_minus_one", fmt_case([MAX_N - 1]))
    suite.add("03_boundary", "min_and_max", fmt_case([2, MAX_N]))
    suite.add("03_boundary", "around_sqrt", fmt_case([314, 315, 316, 317, 318, 319]))
    suite.add("03_boundary", "around_two_sqrt", fmt_case([630, 631, 632, 633, 634, 635]))
    suite.add("03_boundary", "half_max", fmt_case([50000, 49999, 50001]))

    suite.add("04_structured", "asc_2_200", fmt_case(list(range(2, 201))))
    suite.add("04_structured", "desc_200_2", fmt_case(list(range(200, 1, -1))))
    suite.add("04_structured", "all_500", fmt_case([500] * 100))
    suite.add("04_structured", "alt_ext", fmt_case([2 if i % 2 == 0 else MAX_N for i in range(100)]))
    suite.add("04_structured", "powers_of_2", fmt_case([1 << k for k in range(1, 17)] + [MAX_N]))
    suite.add("04_structured", "mult_316", fmt_case([k * 316 for k in range(1, 317)]))

    primes = []
    for cand in range(2, 1000):
        if all(cand % d != 0 for d in range(2, int(cand**0.5) + 1)):
            primes.append(cand)
    large_primes = [99991, 99989, 99971, 99961, 99929, 99923, 99907, 99901]
    suite.add("05_adversarial", "primes_small_large", fmt_case(primes + large_primes))
    suite.add("05_adversarial", "mult_317", fmt_case([k * 317 for k in range(1, 316)]))
    suite.add("05_adversarial", "desc_top_500", fmt_case(list(range(MAX_N, MAX_N - 500, -1))))
    squares = [k * k for k in range(2, 317)]
    suite.add("05_adversarial", "squares_and_neighbors", fmt_case(sorted({x for s in squares for x in (s - 1, s, s + 1) if 2 <= x <= MAX_N})))

    def make_random(rng, count):
        vals = []
        for idx in range(count):
            mode = idx % 4
            if mode == 0:
                vals.append(rng.randint(2, MAX_N))
            elif mode == 1:
                vals.append(rng.randint(2, 50))
            elif mode == 2:
                vals.append(rng.randint(250, 400))
            else:
                vals.append(rng.randint(MAX_N - 1000, MAX_N))
        return fmt_case(vals)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        items = [(f"n_{n:02d}", fmt_case([n])) for n in range(7, 19)]
        items.append(("range_2_30", fmt_case(list(range(2, 31)))))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_t_all_max_n", fmt_case([MAX_N] * MAX_T))

    suite.add("09_max_output", "max_t_max_digits", fmt_case([best_digit_n] * MAX_T))

    suite.add("10_format", "blank_lines", "3\n\n5\n\n6\n\n100\n\n")
    suite.add("10_format", "spaces_padded", "  3  \n   5  \n  12   \n  1000   \n")
    suite.add("10_format", "crlf_lines", "3\r\n5\r\n6\r\n100000\r\n", raw=True)
    suite.add("10_format", "single_line_tokens", "5 2 3 4 5 6\n")

    suite.add("11_state", "repeat_blocks", fmt_case([1000, 50, 2, 1000, 50, 2, 1000, 50, 2]))
    suite.add("11_state", "high_then_low", fmt_case([MAX_N, 2, MAX_N - 1, 3, 50000, 4, 316, 5]))
    suite.add("11_state", "same_ten_times", fmt_case([7777] * 10))

    suite.add("12_numeric", "min_max_mod_values", fmt_case([min_ans_n, max_ans_n, best_digit_n, MAX_N]))
    near_low = sorted(range(2, MAX_N + 1), key=lambda n: ANS[n])[:10]
    near_high = sorted(range(2, MAX_N + 1), key=lambda n: -ANS[n])[:10]
    suite.add("12_numeric", "extremes_top_bottom", fmt_case(near_low + near_high))

    sweep_vals = [MAX_N - (i % (MAX_N - 1)) for i in range(MAX_T)]
    suite.add("13_long_run", "full_sweep_99999", fmt_case(sweep_vals))

    extreme_cycle = [MAX_N, best_digit_n, MAX_N - 1, min_ans_n, max_ans_n]
    extreme_vals = [extreme_cycle[i % len(extreme_cycle)] for i in range(MAX_T)]
    suite.add("14_extreme", "combined_maxima", fmt_case(extreme_vals))

    suite.add("15_envelope", "no_trailing_nl", "2\n5\n6", raw=True)
    suite.add("15_envelope", "leading_zeros", "00003\n00005\n000006\n00100000\n", raw=True)
    suite.add("15_envelope", "tabs_and_spaces", "3\t\n  \t5 \t\n\t6  \t\n  12345  ", raw=True)
    suite.add("15_envelope", "crlf_blank_sep", "3\r\n   \r\n5\r\n\t\r\n6\r\n\r\n100000\r\n   ", raw=True)

    suite.skip(
        "16_recursion",
        "The problem takes flat single-integer queries without trees, graphs, or recursive structures; both oracle and solution are purely iterative.",
    )
    mem_vals = [MAX_N - (i % (MAX_N - 1)) for i in range(1, MAX_T + 1)]
    suite.add("17_memory", "max_queries_and_table", fmt_case(mem_vals))
    suite.skip(
        "18_precision",
        "All counts are exact integers modulo 10^9+7 with no floating-point arithmetic, division, or rounding tolerances in the statement.",
    )
    suite.skip(
        "19_collision",
        "Input values are bounded integers in [2, 100000] indexed directly in flat arrays with no string keys or hash containers.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem asks for an exact count of pure subsets modulo 10^9+7 with no optimization objective or greedy heuristic choice.",
    )

    suite.write()


if __name__ == "__main__":
    main()
