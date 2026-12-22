#!/usr/bin/env python3
import math
import random
import re
import sys
from pathlib import Path

CODE = "ICC"
ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 1_000_000_007
MAX_N = 1000
MAX_T = 1_000_000
MAX_INPUT_TARGET = 10_000_008
MAX_OUTPUT_TARGET = 10_000_000
TOKEN_RE = re.compile(r"\d+")

SAMPLE = "1\n5 2\n"

EXACT_CACHE = {}


def brute_dyck_peaks(step_count):
    counts = [0] * (step_count + 1)
    total_steps = step_count * 2

    def walk(pos, height, prev_up, peaks):
        if pos == total_steps:
            counts[peaks] += 1
            return
        remaining = total_steps - pos
        if height + 1 <= remaining - 1:
            walk(pos + 1, height + 1, True, peaks)
        if height > 0:
            walk(pos + 1, height - 1, False, peaks + (1 if prev_up else 0))

    walk(0, 0, False, 0)
    return counts


def dp_dyck_peaks(step_count):
    up = [[0] * (step_count + 1) for _ in range(step_count + 1)]
    down = [[0] * (step_count + 1) for _ in range(step_count + 1)]
    up[1][0] = 1
    for pos in range(1, step_count * 2):
        next_up = [[0] * (step_count + 1) for _ in range(step_count + 1)]
        next_down = [[0] * (step_count + 1) for _ in range(step_count + 1)]
        for height in range(step_count + 1):
            for peaks in range(step_count + 1):
                ways_up = up[height][peaks]
                if ways_up:
                    if height + 1 <= step_count:
                        next_up[height + 1][peaks] = (next_up[height + 1][peaks] + ways_up) % MOD
                    if height > 0 and peaks + 1 <= step_count:
                        next_down[height - 1][peaks + 1] = (next_down[height - 1][peaks + 1] + ways_up) % MOD
                ways_down = down[height][peaks]
                if ways_down:
                    if height + 1 <= step_count:
                        next_up[height + 1][peaks] = (next_up[height + 1][peaks] + ways_down) % MOD
                    if height > 0:
                        next_down[height - 1][peaks] = (next_down[height - 1][peaks] + ways_down) % MOD
        up = next_up
        down = next_down
    return down[0]


def exact_narayana(step_count, peak_count):
    key = (step_count, peak_count)
    cached = EXACT_CACHE.get(key)
    if cached is not None:
        return cached
    value = (math.comb(step_count, peak_count) * math.comb(step_count, peak_count - 1) // step_count) % MOD
    EXACT_CACHE[key] = value
    return value


def verify_oracle():
    assert exact_narayana(5, 2) == 10
    assert exact_narayana(1, 1) == 1
    assert exact_narayana(1000, 1) == 1
    assert exact_narayana(1000, 1000) == 1
    assert exact_narayana(1000, 500) == 440172942
    for step_count in range(1, 8):
        brute = brute_dyck_peaks(step_count)
        for peak_count in range(1, step_count + 1):
            assert exact_narayana(step_count, peak_count) == brute[peak_count] % MOD
    for step_count in range(8, 13):
        dp = dp_dyck_peaks(step_count)
        for peak_count in range(1, step_count + 1):
            assert exact_narayana(step_count, peak_count) == dp[peak_count]
    for step_count in range(1, 21):
        row_sum = sum(
            math.comb(step_count, k) * math.comb(step_count, k - 1) // step_count
            for k in range(1, step_count + 1)
        )
        assert row_sum == math.comb(2 * step_count, step_count) // (step_count + 1)


def oracle(text):
    tokens = TOKEN_RE.findall(text)
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        step_count = int(tokens[pos])
        peak_count = int(tokens[pos + 1])
        pos += 2
        assert 1 <= peak_count <= step_count <= MAX_N, f"illegal pair ({step_count}, {peak_count})"
        out.append(str(exact_narayana(step_count, peak_count)))
    return "\n".join(out) + ("\n" if out else "")


def format_case(pairs):
    return f"{len(pairs)}\n" + "\n".join(f"{n} {k}" for n, k in pairs) + "\n"


def format_repeated(pattern, total_count):
    full_reps, rem = divmod(total_count, len(pattern))
    body = ("\n".join(f"{n} {k}" for n, k in pattern) + "\n") * full_reps
    if rem:
        body += "\n".join(f"{n} {k}" for n, k in pattern[:rem]) + "\n"
    return f"{total_count}\n" + body


def expected_repeated(pattern, total_count):
    answers = [str(exact_narayana(n, k)) for n, k in pattern]
    full_reps, rem = divmod(total_count, len(pattern))
    body = ("\n".join(answers) + "\n") * full_reps
    if rem:
        body += "\n".join(answers[:rem]) + "\n"
    return body


def make_random_block(rng, per_seed):
    pairs = []
    for index in range(per_seed):
        mode = index % 5
        if mode == 0:
            n = rng.randint(1, 20)
            k = rng.randint(1, n)
        elif mode == 1:
            n = rng.randint(1, MAX_N)
            k = rng.choice([1, min(n, 2), min(n, 3), max(1, n // 2), min(n, n // 2 + 1), max(1, n - 1), n])
        elif mode == 2:
            n = rng.randint(900, MAX_N)
            k = rng.randint(1, n)
        elif mode == 3:
            n = rng.randint(1, MAX_N)
            k = rng.randint(1, min(10, n))
        else:
            n = rng.randint(1, MAX_N)
            k = rng.randint(1, n)
        pairs.append((n, k))
    return format_case(pairs)


def make_exhaustive_cases():
    pairs_small = [(n, k) for n in range(1, 16) for k in range(1, n + 1)]
    pairs_mid = [(n, k) for n in range(16, 26) for k in range(1, n + 1)]
    return [
        ("all_n_1_to_15", format_case(pairs_small)),
        ("all_n_16_to_25", format_case(pairs_mid)),
    ]


def build_suite():
    verify_oracle()
    suite = Suite(
        CODE,
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
        max_total_bytes=128 * 1024 * 1024,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "min_1_1", format_case([(1, 1)]))
    suite.add("02_tiny", "n_2_all", format_case([(2, 1), (2, 2)]))
    suite.add("02_tiny", "n_3_all", format_case([(3, 1), (3, 2), (3, 3)]))
    suite.add("02_tiny", "n_4_all", format_case([(4, 1), (4, 2), (4, 3), (4, 4)]))
    suite.add("02_tiny", "n_5_all", format_case([(5, 1), (5, 2), (5, 3), (5, 4), (5, 5)]))
    suite.add("02_tiny", "n_6_all", format_case([(6, k) for k in range(1, 7)]))

    suite.add("03_boundary", "endpoints_all", format_case(
        [(n, 1) for n in (1, 2, 3, 10, 100, 500, 999, 1000)]
        + [(n, n) for n in (1, 2, 3, 10, 100, 500, 999, 1000)]
        + [(n, 2) for n in (2, 3, 10, 100, 500, 999, 1000)]
        + [(n, n - 1) for n in (2, 3, 10, 100, 500, 999, 1000)]
    ))
    suite.add("03_boundary", "midpoints_odd_even", format_case(
        [(n, (n + 1) // 2) for n in (1, 2, 3, 4, 5, 99, 100, 500, 501, 997, 998, 999, 1000)]
        + [(n, (n + 1) // 2 + 1) for n in (2, 4, 100, 500, 998, 1000)]
        + [(n, n // 2) for n in (2, 3, 4, 5, 99, 100, 500, 501, 997, 998, 999, 1000)]
    ))
    suite.add("03_boundary", "max_value_mod", format_case([(930, 362), (930, 569), (1000, 500), (1000, 501)]))
    suite.add("03_boundary", "primes_near_max", format_case(
        [(n, k) for n in (977, 983, 991, 997) for k in (1, 2, n // 2, (n + 1) // 2, n - 1, n)]
    ))

    suite.add("04_structured", "row_symmetry_1000", format_case(
        [(1000, k) for k in range(1, 1001)]
    ))
    suite.add("04_structured", "row_symmetry_999", format_case(
        [(999, k) for k in range(1, 1000)]
    ))
    suite.add("04_structured", "diagonal_and_antidiagonal", format_case(
        [(n, (n * 3) // 7 + 1) for n in range(1, 1001)]
        + [(n, n - (n * 3) // 7) for n in range(1, 1001)]
    ))
    suite.add("04_structured", "alternating_extremes", format_case(
        [(1000, 1) if i % 2 == 0 else (1000, 1000) for i in range(500)]
        + [(1000, 500) if i % 2 == 0 else (1000, 501) for i in range(500)]
    ))
    suite.add("04_structured", "central_pairs", format_case(
        [(2 * m, m) for m in range(1, 501)] + [(2 * m, m + 1) for m in range(1, 500)]
    ))

    adv_rng = random.Random(20260501)
    adv_pattern = []
    for _ in range(1000):
        n = adv_rng.randint(500, 1000)
        k = adv_rng.randint(1, n)
        adv_pattern.append((n, k))
    suite.add(
        "05_adversarial",
        "cache_jump_pattern_1m",
        format_repeated(adv_pattern, MAX_T),
        expected=expected_repeated(adv_pattern, MAX_T),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_pattern = [(1000, 1000)]
    suite.add(
        "08_max_input",
        "one_million_1000_1000",
        format_repeated(max_in_pattern, MAX_T),
        expected=expected_repeated(max_in_pattern, MAX_T),
    )

    nine_digit_pairs = [
        (1000, k)
        for k in range(100, 998)
        if exact_narayana(1000, k) >= 100_000_000
    ]
    assert len(nine_digit_pairs) >= 100
    suite.add(
        "09_max_output",
        "one_million_nine_digit",
        format_repeated(nine_digit_pairs, MAX_T),
        expected=expected_repeated(nine_digit_pairs, MAX_T),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n   5  \n\n  5   2  \n  1  1\n\n  1000   1000  \n  1000\t500\n  930 362  \n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_multi",
        "4\r\n5 2\r\n5 3\r\n10 5\r\n1000 500\r\n",
        raw=True,
    )

    suite.add("11_state", "repeated_and_mixed", format_case(
        [(5, 2), (5, 2), (1000, 500), (1, 1), (1000, 500), (930, 362), (930, 569), (1000, 1), (1000, 1000)] * 10
    ))
    suite.add("11_state", "decreasing_n_sweep", format_case(
        [(n, k) for n in range(1000, 0, -1) for k in (1, n)]
    ))

    numeric_pairs = [
        (930, 362),
        (930, 569),
        (1000, 500),
        (1000, 501),
        (999, 500),
        (997, 498),
        (2, 1),
        (10, 5),
        (50, 25),
        (100, 50),
        (500, 250),
    ]
    for n in (100, 250, 500, 750, 999, 1000):
        best_val = -1
        best_k = 1
        min_val = MOD
        min_k = 1
        for k in range(1, n + 1):
            v = exact_narayana(n, k)
            if v > best_val:
                best_val = v
                best_k = k
            if v < min_val:
                min_val = v
                min_k = k
        numeric_pairs.append((n, best_k))
        numeric_pairs.append((n, min_k))
    suite.add("12_numeric", "mod_edges_and_extremes", format_case(numeric_pairs))

    long_pattern = [(n, (n % 3) + 1 if n >= 3 else 1) for n in range(1, 1001)]
    suite.add(
        "13_long_run",
        "one_million_sweeps",
        format_repeated(long_pattern, MAX_T),
        expected=expected_repeated(long_pattern, MAX_T),
    )

    extreme_pattern = [(1000, k) for k in range(100, 998) if exact_narayana(1000, k) >= 100_000_000][:500]
    suite.add(
        "14_extreme",
        "max_t_n1000_nine_digit",
        format_repeated(extreme_pattern, MAX_T),
        expected=expected_repeated(extreme_pattern, MAX_T),
    )

    suite.add("15_envelope", "no_trailing_newline", "3\n5 2\n1 1\n1000 500", raw=True)
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "0004\t\r\n005\t002  \r\n0001   0001\r\n01000\t00500\r\n00930  00362",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The statement specifies independent pairs (N, K) with 1 <= K <= N <= 1000 and no tree, graph, or recursive structure; precomputation and lookup are strictly iterative.",
    )
    suite.skip(
        "17_memory",
        "The maximum domain is N <= 1000, so the symmetric Narayana table holds 250500 int32 values (about 1 MB) against a 1536 MB limit, with no variable-size dynamic allocations.",
    )
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers modulo 1000000007; no floating-point arithmetic, division rounding, or tolerance comparisons exist in the specification.",
    )
    suite.skip(
        "19_collision",
        "The solution indexes a dense array directly by (N, K) with no hash table, dictionary, or key-based container that could suffer hash collisions.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem asks for an exact combinatorial count computed deterministically via the closed-form Narayana table with no greedy choice, heuristic, or approximation.",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
