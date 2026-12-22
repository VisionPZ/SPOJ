#!/usr/bin/env python3
"""Generate level-2 hard-case test suite for SPOJ STC09 (Aesthetic Text)."""
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 10 ** 15
MAX_M = 1_000_000
MAX_N = 2000


def fmt_case(m, words):
    return f"{m} {len(words)}\n" + " ".join(str(w) for w in words) + "\n"


def parse_input(text):
    toks = text.split()
    m = int(toks[0])
    n = int(toks[1])
    words = [int(t) for t in toks[2 : 2 + n]]
    assert len(words) == n
    for w in words:
        assert 1 <= w <= m
    return m, n, words


def solve_bruteforce(m, words):
    n = len(words)
    best = INF
    for mask in range(1 << (n - 1)):
        lines = []
        cur = words[0]
        ok = cur <= m
        for i in range(1, n):
            if (mask >> (i - 1)) & 1:
                lines.append(cur)
                cur = words[i]
                if cur > m:
                    ok = False
                    break
            else:
                cur += 1 + words[i]
                if cur > m:
                    ok = False
                    break
        if not ok:
            continue
        lines.append(cur)
        cost = 0
        for i in range(len(lines) - 1):
            cost += abs(lines[i] - lines[i + 1])
        if cost < best:
            best = cost
    return best


def solve_naive_dp(m, words):
    n = len(words)
    pref = [0] * (n + 1)
    for i, w in enumerate(words, 1):
        pref[i] = pref[i - 1] + w + 1
    if pref[n] - 1 <= m:
        return 0
    dp = [[INF] * (n + 1) for _ in range(n + 1)]
    for j in range(1, n + 1):
        if pref[j] - 1 <= m:
            dp[j][1] = 0
        else:
            break
    for i in range(2, n + 1):
        prev_base = pref[i - 1]
        valid_prev = []
        for k in range(1, i):
            plen = prev_base - pref[k - 1] - 1
            if plen <= m and dp[i - 1][k] < INF:
                valid_prev.append((plen, dp[i - 1][k]))
        for j in range(i, n + 1):
            clen = pref[j] - prev_base - 1
            if clen > m:
                break
            best = INF
            for plen, val in valid_prev:
                cand = val + abs(plen - clen)
                if cand < best:
                    best = cand
            dp[j][i] = best
    ans = INF
    for k in range(1, n + 1):
        if pref[n] - pref[k - 1] - 1 <= m and dp[n][k] < ans:
            ans = dp[n][k]
    return ans


def solve_fast_dp(m, words):
    n = len(words)
    pref = [0] * (n + 1)
    for i, w in enumerate(words, 1):
        pref[i] = pref[i - 1] + w + 1
    if pref[n] - 1 <= m:
        return 0
    dp = [[INF] * (n + 1) for _ in range(n + 1)]
    for j in range(1, n + 1):
        if pref[j] - 1 <= m:
            dp[j][1] = 0
        else:
            break
    k_min = 1
    for i in range(2, n + 1):
        prev_base = pref[i - 1]
        while k_min < i and prev_base - pref[k_min - 1] - 1 > m:
            k_min += 1
        prev_lens = [0] * i
        pref_big = [INF] * i
        best_big = INF
        prev_row = dp[i - 1]
        for k in range(k_min, i):
            plen = prev_base - pref[k - 1] - 1
            prev_lens[k] = plen
            val = prev_row[k]
            if val < INF:
                big = val + plen
                if big < best_big:
                    best_big = big
            pref_big[k] = best_big
        p = i - 1
        best_small = INF
        for j in range(i, n + 1):
            clen = pref[j] - prev_base - 1
            if clen > m:
                break
            while p >= k_min and prev_lens[p] <= clen:
                val = prev_row[p]
                if val < INF:
                    small = val - prev_lens[p]
                    if small < best_small:
                        best_small = small
                p -= 1
            best = INF
            if best_small < INF:
                cand = best_small + clen
                if cand < best:
                    best = cand
            if p >= k_min:
                big = pref_big[p]
                if big < INF:
                    cand = big - clen
                    if cand < best:
                        best = cand
            dp[j][i] = best
    ans = INF
    total_base = pref[n]
    last_row = dp[n]
    for k in range(1, n + 1):
        if total_base - pref[k - 1] - 1 <= m and last_row[k] < ans:
            ans = last_row[k]
    return ans


def oracle(text):
    m, n, words = parse_input(text)
    ans = solve_fast_dp(m, words)
    if n <= 12:
        bf = solve_bruteforce(m, words)
        assert ans == bf, f"brute mismatch for m={m}, words={words}: {ans} != {bf}"
    elif n <= 60:
        nd = solve_naive_dp(m, words)
        assert ans == nd, f"naive dp mismatch for m={m}, n={n}: {ans} != {nd}"
    assert ans < INF
    return f"{ans}\n"


def greedy_score(m, words):
    lines = []
    cur = words[0]
    for w in words[1:]:
        if cur + 1 + w <= m:
            cur += 1 + w
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return sum(abs(lines[i] - lines[i + 1]) for i in range(len(lines) - 1))


def make_random_case(rng, seed):
    mode = seed % 8
    if mode == 0:
        n = rng.randint(5, 12)
        m = rng.randint(4, 15)
        words = [rng.randint(1, min(m, 6)) for _ in range(n)]
    elif mode == 1:
        n = rng.randint(15, 50)
        m = rng.randint(10, 60)
        words = [rng.randint(1, min(m, 20)) for _ in range(n)]
    elif mode == 2:
        n = rng.randint(60, 180)
        m = rng.randint(20, 200)
        words = [rng.randint(1, min(m, 50)) for _ in range(n)]
    elif mode == 3:
        n = rng.randint(180, 450)
        m = rng.randint(100, 1200)
        words = [rng.randint(1, min(m, 300)) for _ in range(n)]
    elif mode == 4:
        n = rng.randint(300, 600)
        m = rng.randint(500, MAX_M)
        cap = min(m, n)
        words = [rng.randint(1, cap) for _ in range(n)]
    elif mode == 5:
        n = rng.randint(80, 250)
        m = rng.randint(1000, MAX_M)
        words = [rng.choice([1, 2, 3, rng.randint(m // 4, m)]) for _ in range(n)]
    elif mode == 6:
        n = rng.randint(200, 500)
        m = rng.randint(20, 400)
        words = [rng.randint(1, min(m, m // 2 + 1)) for _ in range(n)]
    else:
        n = rng.randint(50, 200)
        m = rng.randint(50, 1000)
        lo = max(1, m // 5)
        hi = max(lo, m // 2)
        words = [rng.randint(lo, hi) for _ in range(n)]
    return fmt_case(m, words)


def main():
    max_in_words = [MAX_M] * MAX_N
    max_in_text = fmt_case(MAX_M, max_in_words)
    max_in_bytes = len(max_in_text.encode("utf-8"))

    max_out_words = [1 if i % 2 == 0 else MAX_M for i in range(MAX_N)]
    max_out_ans = 1999 * (MAX_M - 1)
    max_out_bytes = len(f"{max_out_ans}\n".encode("utf-8"))

    suite = Suite(
        "STC09",
        oracle,
        HERE,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.add("01_sample", "s1", "6 4\n4 3 2 5\n")
    suite.add("01_sample", "s2", "4 2\n1 2\n")

    suite.add("02_tiny", "n1_min", fmt_case(1, [1]))
    suite.add("02_tiny", "n1_bigm", fmt_case(MAX_M, [MAX_M]))
    suite.add("02_tiny", "n2_fit", fmt_case(3, [1, 1]))
    suite.add("02_tiny", "n2_split_eq", fmt_case(2, [1, 1]))
    suite.add("02_tiny", "n2_split_diff", fmt_case(4, [1, 4]))
    suite.add("02_tiny", "n3_exact", fmt_case(4, [1, 1, 1]))

    suite.add("03_boundary", "fit_exact", fmt_case(1999 + 1999, [1] * MAX_N))
    suite.add("03_boundary", "fit_plus_one", fmt_case(1999 + 1998, [1] * MAX_N))
    suite.add("03_boundary", "all_max_w_eq_m", fmt_case(500, [500] * 100))
    suite.add("03_boundary", "m_one_all_one", fmt_case(1, [1] * 200))
    suite.add("03_boundary", "two_per_line_exact", fmt_case(11, [5] * 40))
    suite.add("03_boundary", "two_per_line_tight", fmt_case(10, [5] * 40))
    suite.add("03_boundary", "n_max_m_one", fmt_case(1, [1] * MAX_N))

    suite.add("04_structured", "equal_small", fmt_case(10, [3] * 80))
    suite.add("04_structured", "increasing", fmt_case(200, list(range(1, 101))))
    suite.add("04_structured", "decreasing", fmt_case(200, list(range(100, 0, -1))))
    suite.add("04_structured", "alternating_sm", fmt_case(50, [1 if i % 2 == 0 else 48 for i in range(60)]))
    suite.add("04_structured", "palindrome", fmt_case(100, list(range(1, 41)) + list(range(40, 0, -1))))
    suite.add("04_structured", "sawtooth", fmt_case(80, [(i % 10) * 5 + 1 for i in range(120)]))
    suite.add("04_structured", "repeated_block", fmt_case(20, [1, 4, 2, 7, 3] * 25))

    suite.add("05_adversarial", "many_small_one_huge", fmt_case(MAX_M, [1] * (MAX_N - 1) + [MAX_M - 1]))
    suite.add("05_adversarial", "dense_ones_m1000", fmt_case(1000, [1] * MAX_N))
    suite.add("05_adversarial", "dense_ones_m2000", fmt_case(2000, [1] * MAX_N))
    suite.add("05_adversarial", "tight_ties_n400", fmt_case(100, [i % 3 + 1 for i in range(400)]))
    suite.add("05_adversarial", "half_m_plus_one", fmt_case(1000, [500, 499, 1] * 100))

    for seed in range(36):
        rng = random.Random(20260000 + seed * 7919)
        suite.add("06_random", f"s{seed:02d}", make_random_case(rng, seed), seed=seed)

    ex_idx = 0
    for a in (1, 2, 3):
        for b in (1, 2, 3):
            for c in (1, 2, 3):
                suite.add("07_exhaustive", f"e{ex_idx:02d}", fmt_case(5, [a, b, c]))
                ex_idx += 1

    suite.add("08_max_input", "all_max_m", max_in_text)
    suite.add("08_max_input", "all_max_n_bound", fmt_case(MAX_M, [MAX_N] * MAX_N))
    suite.add("08_max_input", "all_max_n_split", fmt_case(MAX_N, [MAX_N] * MAX_N))

    suite.add("09_max_output", "alt_1_maxm", fmt_case(MAX_M, max_out_words))

    suite.add("10_format", "extra_spaces", "\n  6    4  \n\n  4   3   2   5   \n\n")
    suite.add("10_format", "multiline_words", "6 4\n4\n3\n2\n5\n")

    suite.add("11_state", "single_line_small", fmt_case(100, [10, 20, 30]))
    suite.add("11_state", "multi_line_diff", fmt_case(10, [2, 3, 4, 5, 6, 7]))

    suite.add("12_numeric", "all_max_m_big_sum", fmt_case(MAX_M, [MAX_M] * (MAX_N - 1)))
    suite.add("12_numeric", "near_int31_odd", fmt_case(MAX_M, [1 if i % 2 == 0 else MAX_M for i in range(MAX_N - 1)]))
    suite.add("12_numeric", "drop_once_999999", fmt_case(MAX_M, [MAX_M - 1] * (MAX_N - 1) + [1]))
    suite.add("12_numeric", "two_blocks_extreme", fmt_case(MAX_M, [1] * 1000 + [MAX_M] * 1000))
    suite.add("12_numeric", "step_up_1_to_max", fmt_case(MAX_M, [1] * 1999 + [MAX_M]))
    suite.add("12_numeric", "pair_sum_over_m", fmt_case(MAX_M, [500_000] * MAX_N))

    suite.add("13_long_run", "n2000_m3000_ones", fmt_case(3000, [1] * MAX_N))
    suite.add("13_long_run", "n2000_m2500_mix", fmt_case(2500, [(i * 37) % 10 + 1 for i in range(MAX_N)]))
    suite.add("13_long_run", "n2000_m10000_small", fmt_case(10000, [(i * 13) % 7 + 1 for i in range(MAX_N - 1)] + [10000]))

    suite.add("14_extreme", "full_dp_max_m_n", fmt_case(MAX_M, [1 + (i % 3) for i in range(MAX_N - 2)] + [MAX_M // 2, MAX_M]))
    suite.add("14_extreme", "huge_words_tight", fmt_case(MAX_M, [499_999 if i % 2 == 0 else 500_001 for i in range(MAX_N)]))

    suite.add("15_envelope", "crlf_leading_zeros", "0006\t0004   \r\n004\t003  002\t005 \r\n", raw=True, expected="3\n")
    suite.add("15_envelope", "no_trailing_nl", "4 2\n1 2", raw=True, expected="0\n")
    suite.add("15_envelope", "tabs_and_cr", "6\t4\r\n4\t3\t2\t5", raw=True, expected="3\n")

    suite.skip("16_recursion", "Purely iterative 2D DP on contiguous word segments; no tree, graph, or recursive structure exists.")
    suite.add("17_memory", "full_table_active", fmt_case(MAX_M, [2] * (MAX_N - 1) + [MAX_M]))
    suite.skip("18_precision", "All word lengths, spaces, line widths, and absolute differences are exact integers with no floating-point math.")
    suite.skip("19_collision", "Words are indexed sequentially from 1 to N without arbitrary keys, hashing, sorting, or duplicate-key lookups.")

    trap1_words = [3, 2, 1, 5]
    assert solve_fast_dp(6, trap1_words) < greedy_score(6, trap1_words)
    trap2_words = [4, 3, 2, 1, 6]
    assert solve_fast_dp(8, trap2_words) < greedy_score(8, trap2_words)
    suite.add("20_heuristic_trap", "greedy_pack_1", fmt_case(6, trap1_words))
    suite.add("20_heuristic_trap", "greedy_pack_2", fmt_case(8, trap2_words))
    trap3_words = [4, 3, 2, 1, 6] * 6
    assert solve_fast_dp(8, trap3_words) < greedy_score(8, trap3_words)
    suite.add("20_heuristic_trap", "greedy_pack_long", fmt_case(8, trap3_words))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
