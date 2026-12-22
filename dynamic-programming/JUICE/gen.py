#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_VALUE = 1000000000
MAX_T = 200
MAX_N = 1000
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * (len(f"{MAX_N}\n") + MAX_N * len(f"{MAX_VALUE} {MAX_VALUE}\n"))
MAX_OUTPUT_BYTES = sum(len(f"Case #{case_idx}: {MAX_N}\n") for case_idx in range(1, MAX_T + 1))

SAMPLE_INPUT = """1
10
1 10
2 11
3 12
4 13
13 14
14 15
13 19
20 22
21 23
22 24
"""


def brute_subset_score(intervals):
    times = sorted({point for left, right in intervals for point in (left, right)})
    time_count = len(times)
    best = 0
    for mask in range(1, 1 << time_count):
        chosen = [times[idx] for idx in range(time_count) if (mask >> idx) & 1]
        counts = [0] * len(chosen)
        for left, right in intervals:
            for pos, cut_time in enumerate(chosen):
                if left <= cut_time <= right:
                    counts[pos] += 1
                    break
        total = sum(cnt for cnt in counts if cnt >= 3)
        if total > best:
            best = total
    return best


def oracle_case(intervals):
    fruit_count = len(intervals)
    if fruit_count < 3:
        return 0
    unique_starts = sorted({left for left, _ in intervals})
    start_count = len(unique_starts)
    start_index = {value: idx for idx, value in enumerate(unique_starts)}
    by_start = [[] for _ in range(start_count)]
    by_end = []
    for left, right in intervals:
        s_idx = start_index[left]
        by_start[s_idx].append(right)
        by_end.append((right, s_idx))
    by_end.sort()
    active_at_start = [0] * start_count
    dp = [0] * (start_count + 1)
    end_ptr = 0
    total_active = 0
    for j in range(start_count):
        cur_time = unique_starts[j]
        while end_ptr < fruit_count and by_end[end_ptr][0] < cur_time:
            active_at_start[by_end[end_ptr][1]] -= 1
            total_active -= 1
            end_ptr += 1
        added = len(by_start[j])
        active_at_start[j] += added
        total_active += added
        best = dp[j]
        if total_active >= 3:
            running = total_active
            for i in range(j + 1):
                if running < 3:
                    break
                candidate = dp[i] + running
                if candidate > best:
                    best = candidate
                running -= active_at_start[i]
        dp[j + 1] = best
    return dp[start_count]


def parse_tokens(text):
    return [int(tok) for tok in text.split()]


def oracle(text):
    tokens = parse_tokens(text)
    if not tokens:
        return ""
    case_count = tokens[0]
    pos = 1
    lines = []
    for case_idx in range(1, case_count + 1):
        fruit_count = tokens[pos]
        pos += 1
        intervals = []
        for _ in range(fruit_count):
            left = tokens[pos]
            right = tokens[pos + 1]
            pos += 2
            intervals.append((left, right))
        lines.append(f"Case #{case_idx}: {oracle_case(intervals)}")
    return "\n".join(lines) + ("\n" if lines else "")


def format_cases(case_list):
    out = [str(len(case_list))]
    for intervals in case_list:
        out.append(str(len(intervals)))
        for left, right in intervals:
            out.append(f"{left} {right}")
    return "\n".join(out) + "\n"


def self_check():
    sample_intervals = [
        (1, 10), (2, 11), (3, 12), (4, 13),
        (13, 14), (14, 15), (13, 19),
        (20, 22), (21, 23), (22, 24),
    ]
    assert oracle_case(sample_intervals) == 10
    trap_max_overlap = [(1, 5), (2, 5), (3, 5), (4, 10), (5, 10), (6, 10)]
    assert oracle_case(trap_max_overlap) == 6
    assert brute_subset_score(trap_max_overlap) == 6
    trap_earliest_three = [(1, 10), (2, 10), (3, 10), (4, 10)]
    assert oracle_case(trap_earliest_three) == 4
    assert brute_subset_score(trap_earliest_three) == 4
    trap_earliest_end = [(1, 3), (2, 10), (3, 10), (4, 10), (5, 10)]
    assert oracle_case(trap_earliest_end) == 4
    assert brute_subset_score(trap_earliest_end) == 4


def make_random_block(rng, per_seed):
    cases = []
    remaining = max(per_seed, 200)
    idx = 0
    while remaining > 0:
        if idx % 3 == 0:
            n = min(remaining, rng.randint(8, 25))
            upper = rng.randint(5, 20)
        elif idx % 3 == 1:
            n = min(remaining, rng.randint(15, 40))
            upper = rng.randint(10, 200)
        else:
            n = min(remaining, rng.randint(10, 35))
            upper = MAX_VALUE
        intervals = []
        for _ in range(n):
            a = rng.randint(0, upper)
            b = rng.randint(a, upper)
            if idx % 3 == 2 and rng.random() < 0.7:
                span = rng.randint(0, max(1, upper // 1000))
                b = min(upper, a + span)
            intervals.append((a, b))
        cases.append(intervals)
        remaining -= n
        idx += 1
    return format_cases(cases)


def build_exhaustive():
    pool = []
    for left in range(3):
        for right in range(left, 3):
            pool.append((left, right))
    singles = [[item] for item in pool]
    pairs = []
    for i in range(len(pool)):
        for j in range(i, len(pool)):
            pairs.append([pool[i], pool[j]])
    triples = []
    for i in range(len(pool)):
        for j in range(i, len(pool)):
            for k in range(j, len(pool)):
                triples.append([pool[i], pool[j], pool[k]])
    for case in triples:
        assert oracle_case(case) == brute_subset_score(case)
    return [
        ("single_and_pairs", format_cases(singles + pairs)),
        ("all_triples_0_2", format_cases(triples)),
    ]


def build_max_input():
    cases = []
    base = 100000000
    for c_idx in range(MAX_T):
        shift = c_idx * 500000
        if c_idx % 2 == 0:
            intervals = [(base + shift + i, base + shift + 2000 + i) for i in range(MAX_N)]
        else:
            intervals = [(base + shift + (i % 50) * 10, base + shift + 5000 + (i % 100) * 10) for i in range(MAX_N)]
        cases.append(intervals)
    return format_cases(cases)


def build_max_output():
    cases = [[(MAX_VALUE - 10, MAX_VALUE) for _ in range(MAX_N)] for _ in range(MAX_T)]
    return format_cases(cases)


def build_long_run():
    cases = []
    for c_idx in range(MAX_T):
        intervals = []
        offset = c_idx * 5000
        for i in range(MAX_N):
            span = (i * 37 + c_idx * 13) % 400 + 1
            intervals.append((offset + i * 2, offset + i * 2 + span))
        cases.append(intervals)
    return format_cases(cases)


def build_extreme():
    cases = []
    for c_idx in range(MAX_T):
        base = MAX_VALUE - 500000 - c_idx * 2000
        intervals = [(base + i, MAX_VALUE) for i in range(MAX_N)]
        cases.append(intervals)
    return format_cases(cases)


def main():
    self_check()
    suite = Suite(
        "JUICE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_zero", format_cases([[(0, 0)]]))
    suite.add("02_tiny", "single_range", format_cases([[(5, 10)]]))
    suite.add("02_tiny", "pair_overlap", format_cases([[(1, 5), (2, 6)]]))
    suite.add("02_tiny", "pair_disjoint", format_cases([[(1, 2), (3, 4)]]))
    suite.add("02_tiny", "triple_overlap", format_cases([[(1, 5), (2, 4), (3, 6)]]))
    suite.add("02_tiny", "triple_split", format_cases([[(1, 2), (2, 3), (4, 5)]]))

    suite.add("03_boundary", "zero_and_max", format_cases([
        [(0, 0), (0, 0), (0, 0)],
        [(MAX_VALUE, MAX_VALUE), (MAX_VALUE, MAX_VALUE), (MAX_VALUE, MAX_VALUE)],
        [(0, MAX_VALUE), (0, MAX_VALUE), (0, MAX_VALUE)],
        [(0, MAX_VALUE - 1), (1, MAX_VALUE), (MAX_VALUE - 1, MAX_VALUE - 1)],
    ]))
    suite.add("03_boundary", "touching_edges", format_cases([
        [(1, 3), (2, 3), (3, 5), (4, 5), (5, 7), (6, 7)],
        [(1, 3), (2, 3), (4, 6), (5, 6), (6, 6)],
        [(0, 1), (0, 1), (1, 1), (1, 2), (2, 2), (2, 2)],
    ]))
    suite.add("03_boundary", "max_n_single_point", format_cases([
        [(MAX_VALUE, MAX_VALUE) for _ in range(MAX_N)],
    ]))

    suite.add("04_structured", "sorted_and_reverse", format_cases([
        [(i, i + 4) for i in range(100)],
        [(100 - i, 104 - i) for i in range(100)],
    ]))
    suite.add("04_structured", "nested_concentric", format_cases([
        [(i, 2000 - i) for i in range(200)],
        [(i, 400 - i) for i in range(150)],
    ]))
    suite.add("04_structured", "disjoint_clusters", format_cases([
        [(g * 10, g * 10 + 5) for g in range(50) for _ in range((g % 5) + 1)],
    ]))
    suite.add("04_structured", "alternating_bridges", format_cases([
        [(0, 1000) if i % 4 == 0 else (i * 2, i * 2 + 5) for i in range(200)],
    ]))

    suite.add("05_adversarial", "threshold_toggle", format_cases([
        [(i, i + 2) for i in range(300)] + [(i, i + 10) for i in range(0, 300, 3)],
    ]))
    suite.add("05_adversarial", "staggered_expiry", format_cases([
        [(i, i + (299 - i) // 2 + 1) for i in range(300)],
    ]))
    suite.add("05_adversarial", "bridge_and_pairs", format_cases([
        [(0, 500)] + [(g * 10 + k, g * 10 + 4) for g in range(40) for k in range(2)],
        [(0, 500), (0, 500)] + [(g * 10 + k, g * 10 + 4) for g in range(40) for k in range(2)],
    ]))

    suite.random_cases(make_random_block, seeds=36, per_seed=200)

    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "max_bytes", build_max_input())
    suite.add("09_max_output", "all_thousand", build_max_output())

    suite.add("10_format", "blank_and_spaces",
              "\n  2  \n\n  4\n   1   10  \n  2  11\n3   12\n4   13\n\n\n  3\n  5   5  \n  5   5\n  5   5\n\n",
              raw=True)
    suite.add("11_state", "mixed_reset", format_cases([
        [(0, 0) for _ in range(1000)],
        [(5, 5)],
        [(10, 20), (15, 25)],
        [(1, 10), (2, 11), (3, 12), (4, 13), (13, 14), (14, 15), (13, 19), (20, 22), (21, 23), (22, 24)],
        [(0, 0) for _ in range(500)],
        [(1, 1), (2, 2), (3, 3)],
        [(1, 10), (2, 11), (3, 12), (4, 13), (13, 14), (14, 15), (13, 19), (20, 22), (21, 23), (22, 24)],
    ]))

    suite.add("12_numeric", "int32_edges", format_cases([
        [(0, MAX_VALUE), (MAX_VALUE - 1, MAX_VALUE), (MAX_VALUE, MAX_VALUE)],
        [(536870911, 536870912), (536870912, 536870912), (536870912, 536870913)],
        [(999999997, 999999999), (999999998, 999999999), (999999999, 1000000000), (1000000000, 1000000000)],
    ]))

    suite.add("13_long_run", "distinct_starts_200x1000", build_long_run())
    suite.add("14_extreme", "all_maxima_combined", build_extreme())

    envelope_text = "02\r\n\r\n003\r\n\t0000\t00010\r\n0005  00015 \r\n0008\t00020\r\n\r\n04\r\n0001 0005\r\n0002 0005\r\n0003 0005\r\n0004 0005"
    suite.add("15_envelope", "no_eof_crlf_zeros", envelope_text,
              expected="Case #1: 3\nCase #2: 4\n", raw=True)

    suite.skip(
        "16_recursion",
        "Problem statement bounds N <= 1000 with flat interval pairs and no tree, graph, or recursive depth requirement; segment tree recursion depth is at most 10.",
    )
    suite.add("17_memory", "max_unique_endpoints", format_cases([
        [(i * 1000, i * 1000 + 50000) for i in range(MAX_N)] for _ in range(20)
    ]))
    suite.skip(
        "18_precision",
        "Statement specifies exact non-negative integers T, N, Xi, Yi in [0, 1000000000] and exact integer bonus count output with no floating-point values or rounding.",
    )
    suite.add("19_collision", "clustered_and_equal_keys", format_cases([
        [(1024, 1024 + i) for i in range(MAX_N)],
        [((i % 4) * 100000007, (i % 4) * 100000007 + 50) for i in range(MAX_N)],
    ]))
    suite.add("20_heuristic_trap", "greedy_traps", format_cases([
        [(1, 5), (2, 5), (3, 5), (4, 10), (5, 10), (6, 10)],
        [(1, 10), (2, 10), (3, 10), (4, 10)],
        [(1, 3), (2, 10), (3, 10), (4, 10), (5, 10)],
        [(1, 6), (2, 6), (3, 6), (4, 6), (5, 12), (6, 12), (7, 12), (8, 12)],
        [(1, 4), (2, 5), (3, 6), (4, 7), (5, 8), (6, 9), (7, 10), (8, 11)],
    ]))

    suite.write()


if __name__ == "__main__":
    main()
