#!/usr/bin/env python3
from __future__ import annotations

import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 200_000_000
MAX_K = 2_000
MAX_M = 10_000
MAX_C = 100_000_000
MAX_W = 1_000_000
MAX_T = 10


def naive_sim(n, blocks, pours):
    caps = []
    for length, cap in blocks:
        caps.extend([cap] * length)
    levels = [0] * n
    total_added = 0
    for s, e, w in pours:
        for i in range(s - 1, e):
            levels[i] += w
        total_added += (e - s + 1) * w
    carry = 0
    filled = 0
    held = 0
    for i in range(n):
        avail = levels[i] + carry
        if avail >= caps[i]:
            filled += 1
            carry = avail - caps[i]
            held += caps[i]
        else:
            carry = 0
            held += avail
    assert carry + held == total_added
    return carry, filled


def solve_one_sweep(n, blocks, pours):
    events = {}
    for s, e, w in pours:
        if w > 0 and s <= e:
            events[s] = events.get(s, 0) + w
            events[e + 1] = events.get(e + 1, 0) - w
    ev_keys = sorted(events)
    ev_idx = 0
    ev_len = len(ev_keys)
    water = 0
    carry = 0
    filled = 0
    pos = 1
    for length, cap in blocks:
        if length <= 0:
            continue
        blk_end = pos + length
        while pos < blk_end:
            while ev_idx < ev_len and ev_keys[ev_idx] <= pos:
                water += events[ev_keys[ev_idx]]
                ev_idx += 1
            next_stop = blk_end
            if ev_idx < ev_len and ev_keys[ev_idx] < next_stop:
                next_stop = ev_keys[ev_idx]
            seg_len = next_stop - pos
            if water >= cap:
                filled += seg_len
                carry += seg_len * (water - cap)
            else:
                deficit = cap - water
                can_fill = carry // deficit
                if can_fill >= seg_len:
                    filled += seg_len
                    carry -= seg_len * deficit
                else:
                    filled += can_fill
                    carry = 0
            pos = next_stop
    return carry, filled


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    it = iter(tokens)
    t = int(next(it))
    lines = []
    for _ in range(t):
        n = int(next(it))
        k = int(next(it))
        m = int(next(it))
        blocks = [(int(next(it)), int(next(it))) for _ in range(k)]
        pours = [(int(next(it)), int(next(it)), int(next(it))) for _ in range(m)]
        overflow, filled = solve_one_sweep(n, blocks, pours)
        assert 0 <= filled <= n
        assert overflow >= 0
        if n <= 2000:
            sim_overflow, sim_filled = naive_sim(n, blocks, pours)
            assert (overflow, filled) == (sim_overflow, sim_filled)
        lines.append(f"{overflow} {filled}")
    return "\n".join(lines) + "\n"


def fmt_case(n, blocks, pours):
    out = [f"{n} {len(blocks)} {len(pours)}"]
    out.extend(f"{length} {cap}" for length, cap in blocks)
    out.extend(f"{s} {e} {w}" for s, e, w in pours)
    return "\n".join(out)


def fmt_test(cases):
    return f"{len(cases)}\n" + "\n".join(cases) + "\n"


def even_blocks(n, k, cap_fn):
    base = n // k
    rem = n % k
    blocks = []
    for i in range(k):
        length = base + (1 if i < rem else 0)
        blocks.append((length, cap_fn(i)))
    return blocks


def main():
    max_input_target = 3 + MAX_T * (
        len(f"{MAX_N} {MAX_K} {MAX_M}\n")
        + MAX_K * len("100000 100000000\n")
        + MAX_M * len("100000000 200000000 1000000\n")
    )
    max_output_target = MAX_T * len("1999999999800000000 200000000\n")
    suite = Suite(
        "GNTFNTN",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    sample = "1\n10 2 1\n5 6\n5 3\n3 9 5\n"
    assert oracle(sample) == "5 5\n"
    assert solve_one_sweep(10, [(5, 6), (5, 3)], [(3, 9, 5)]) == naive_sim(
        10, [(5, 6), (5, 3)], [(3, 9, 5)]
    )
    suite.sample(sample)

    suite.add("02_tiny", "n1_no_pour", fmt_test([fmt_case(1, [(1, 5)], [])]))
    suite.add("02_tiny", "n1_underfill", fmt_test([fmt_case(1, [(1, 5)], [(1, 1, 4)])]))
    suite.add("02_tiny", "n1_exact", fmt_test([fmt_case(1, [(1, 5)], [(1, 1, 5)])]))
    suite.add("02_tiny", "n1_overflow", fmt_test([fmt_case(1, [(1, 5)], [(1, 1, 8)])]))
    suite.add(
        "02_tiny",
        "n2_split_carry",
        fmt_test([fmt_case(2, [(1, 3), (1, 5)], [(1, 1, 8), (2, 2, 0)])]),
    )

    suite.add(
        "03_boundary",
        "zero_caps_and_zero_w",
        fmt_test(
            [
                fmt_case(10, [(4, 0), (6, 5)], [(1, 5, 0)]),
                fmt_case(10, [(4, 0), (6, 5)], [(2, 3, 7)]),
                fmt_case(5, [(5, 0)], [(1, 5, 10)]),
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "deficit_div_edges",
        fmt_test(
            [
                fmt_case(10, [(2, 1), (8, 5)], [(1, 2, 20)]),
                fmt_case(10, [(2, 1), (8, 5)], [(1, 2, 21)]),
                fmt_case(10, [(2, 1), (8, 5)], [(1, 2, 19)]),
                fmt_case(10, [(2, 1), (8, 5)], [(1, 2, 22)]),
                fmt_case(10, [(2, 1), (8, 5)], [(1, 2, 11)]),
                fmt_case(10, [(2, 1), (8, 5)], [(1, 2, 10)]),
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "single_block_max_n_endpoints",
        fmt_test(
            [
                fmt_case(MAX_N, [(MAX_N, MAX_C)], [(1, 1, MAX_W), (MAX_N, MAX_N, MAX_W)]),
                fmt_case(MAX_N, [(MAX_N, 1)], [(1, MAX_N, 1)]),
                fmt_case(MAX_N, [(MAX_N, MAX_C)], [(1, MAX_N, MAX_W)]),
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "exact_q_equals_l",
        fmt_test(
            [
                fmt_case(
                    100,
                    [(1, 0), (99, 10)],
                    [(1, 1, 990)],
                ),
                fmt_case(
                    100,
                    [(1, 0), (99, 10)],
                    [(1, 1, 989)],
                ),
                fmt_case(
                    100,
                    [(1, 0), (99, 10)],
                    [(1, 1, 991)],
                ),
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "min_positive_all_ones",
        fmt_test([fmt_case(1, [(1, 1)], [(1, 1, 1)])]),
    )

    suite.add(
        "04_structured",
        "all_equal_caps_disjoint",
        fmt_test(
            [
                fmt_case(
                    1000,
                    [(100, 50)] * 10,
                    [(i * 100 + 1, (i + 1) * 100, 40 + (i % 3) * 10) for i in range(10)],
                )
            ]
        ),
    )
    suite.add(
        "04_structured",
        "increasing_caps_nested",
        fmt_test(
            [
                fmt_case(
                    1000,
                    [(10, i * 10 + 1) for i in range(100)],
                    [(i + 1, 1000 - i, 20) for i in range(200)],
                )
            ]
        ),
    )
    suite.add(
        "04_structured",
        "decreasing_caps_duplicates",
        fmt_test(
            [
                fmt_case(
                    1000,
                    [(10, 1000 - i * 10) for i in range(100)],
                    [(100, 600, 500)] * 50 + [(200, 900, 300)] * 50,
                )
            ]
        ),
    )
    suite.add(
        "04_structured",
        "alternating_tiny_huge",
        fmt_test(
            [
                fmt_case(
                    2000,
                    [(1, 1 if i % 2 == 0 else 1000) for i in range(2000)],
                    [(i * 2 + 1, min(2000, i * 2 + 5), 500) for i in range(500)],
                )
            ]
        ),
    )
    suite.add(
        "04_structured",
        "staircase_single_points",
        fmt_test(
            [
                fmt_case(
                    500,
                    [(5, 100)] * 100,
                    [(i, i, i * 2) for i in range(1, 501)],
                )
            ]
        ),
    )

    adv_blocks_alt = even_blocks(MAX_N, MAX_K, lambda i: 100 if i % 2 == 0 else 500_000)
    adv_pours_alt = [
        (i * 100_000 + 1, i * 100_000 + 50_000, 101 if i % 2 == 0 else 499_999)
        for i in range(MAX_K)
    ]
    suite.add("05_adversarial", "alternating_pm1", fmt_test([fmt_case(MAX_N, adv_blocks_alt, adv_pours_alt)]))

    adv_blocks_drain = [(10_000_000, 1)] + [(100_000, MAX_C) for _ in range(1900)]
    adv_pours_drain = [(1, 10_000_000, MAX_W) for _ in range(1000)]
    suite.add("05_adversarial", "huge_carry_drain", fmt_test([fmt_case(MAX_N, adv_blocks_drain, adv_pours_drain)]))

    adv_blocks_dist = even_blocks(MAX_N, MAX_K, lambda i: (i * 49_999) % MAX_C + 1)
    adv_pours_dist = [
        (MAX_N - 2 * i - 10_000_000, MAX_N - 2 * i, 1 + (i * 97) % MAX_W)
        for i in range(MAX_M)
    ]
    suite.add(
        "05_adversarial",
        "max_distinct_reverse_coords",
        fmt_test([fmt_case(MAX_N, adv_blocks_dist, adv_pours_dist)]),
    )

    adv_blocks_boundary = even_blocks(MAX_N, MAX_K, lambda i: 10 + i * 1000)
    adv_pours_boundary = [
        (i * 100_000 + 1, (i + 1) * 100_000, 10 + i * 1000)
        for i in range(MAX_K)
    ] + [
        (1 + (i * 13) % MAX_N, min(MAX_N, 1 + (i * 13) % MAX_N + (i % 7)), 1)
        for i in range(MAX_M - MAX_K)
    ]
    suite.add(
        "05_adversarial",
        "aligned_block_boundaries",
        fmt_test([fmt_case(MAX_N, adv_blocks_boundary, adv_pours_boundary)]),
    )

    def make_random(rng, _per_seed):
        tc_count = rng.randint(1, 5)
        cases = []
        for tci in range(tc_count):
            mode = rng.randint(0, 3)
            if mode == 0 or tci == 0:
                n = rng.randint(1, 150)
                k = rng.randint(1, min(n, 20))
                m = rng.randint(0, 40)
                cap_hi = rng.randint(1, 30)
                w_hi = rng.randint(1, 20)
            elif mode == 1:
                n = rng.randint(151, 2000)
                k = rng.randint(1, min(n, 80))
                m = rng.randint(1, 150)
                cap_hi = rng.randint(1, 500)
                w_hi = rng.randint(1, 200)
            elif mode == 2:
                n = rng.randint(10_000, 1_000_000)
                k = rng.randint(1, 200)
                m = rng.randint(1, 300)
                cap_hi = MAX_C
                w_hi = MAX_W
            else:
                n = rng.randint(1_000_000, MAX_N)
                k = rng.randint(1, 300)
                m = rng.randint(1, 500)
                cap_hi = rng.choice([10, 1000, MAX_C])
                w_hi = rng.choice([5, 1000, MAX_W])
            cuts = sorted(rng.sample(range(1, n), k - 1)) if k > 1 else []
            pts = [0] + cuts + [n]
            blocks = [(pts[i + 1] - pts[i], rng.randint(1, cap_hi)) for i in range(k)]
            pours = []
            for _ in range(m):
                a = rng.randint(1, n)
                b = rng.randint(1, n)
                if a > b:
                    a, b = b, a
                pours.append((a, b, rng.randint(1, w_hi)))
            cases.append(fmt_case(n, blocks, pours))
        return fmt_test(cases)

    suite.random_cases(make_random, seeds=32, per_seed=1)

    ex_cases = []
    for c1, c2 in itertools.product((1, 2, 3), repeat=2):
        for w1, w2 in itertools.product((0, 1, 3), repeat=2):
            ex_cases.append(fmt_case(2, [(1, c1), (1, c2)], [(1, 1, w1), (2, 2, w2)]))
    for batch_idx in range(0, len(ex_cases), MAX_T):
        suite.add(
            "07_exhaustive",
            f"n2_caps13_w013_b{batch_idx // MAX_T:02d}",
            fmt_test(ex_cases[batch_idx : batch_idx + MAX_T]),
        )

    ex_cases2 = []
    for c1, c2, c3 in itertools.product((1, 2), repeat=3):
        ex_cases2.append(
            fmt_case(3, [(1, c1), (1, c2), (1, c3)], [(1, 2, 2), (2, 3, 1)])
        )
    suite.add("07_exhaustive", "n3_caps12_pair_pours", fmt_test(ex_cases2))

    ex_cases3 = []
    for s in range(1, 4):
        for e in range(s, 4):
            for w in (1, 2, 3):
                ex_cases3.append(fmt_case(3, [(1, 2), (2, 3)], [(s, e, w)]))
    for batch_idx in range(0, len(ex_cases3), MAX_T):
        suite.add(
            "07_exhaustive",
            f"n3_all_intervals_b{batch_idx // MAX_T:02d}",
            fmt_test(ex_cases3[batch_idx : batch_idx + MAX_T]),
        )

    max_in_blocks = [(100_000, MAX_C) for _ in range(MAX_K)]
    max_in_pours = [
        (100_000_000 + (i % 50_000_000), 150_000_000 + (i % 50_000_001), MAX_W)
        for i in range(MAX_M)
    ]
    max_in_case = fmt_case(MAX_N, max_in_blocks, max_in_pours)
    suite.add("08_max_input", "t10_max_bytes", fmt_test([max_in_case] * MAX_T))

    max_out_case = fmt_case(MAX_N, [(MAX_N, 1)], [(1, MAX_N, MAX_W)] * MAX_M)
    suite.add("09_max_output", "t10_max_overflow_filled", fmt_test([max_out_case] * MAX_T))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  2  \n\n  10   2   1 \n  5\t6  \n\n  5   3\n  3   9   5  \n\n"
        "5   1   2\n5  4\n1  3  5\n\n4  5  2\n",
    )
    suite.add(
        "10_format",
        "many_spaces_between_tokens",
        "1\n   6    3     2   \n  2    5 \n 2   3 \n   2   10 \n  1   4   4 \n   3   6   1   \n",
    )

    state_cases = []
    for i in range(MAX_T):
        if i % 2 == 0:
            state_cases.append(fmt_case(100_000, [(100_000, 1)], [(1, 100_000, 1000)] * 50))
        else:
            state_cases.append(fmt_case(100_000, [(100_000, 1_000_000)], [(1, 1, 1)]))
    suite.add("11_state", "alternating_heavy_light", fmt_test(state_cases))
    suite.add(
        "11_state",
        "repeated_shrinking_k_m",
        fmt_test(
            [
                fmt_case(50, [(5, 2)] * 10, [(1, 25, 10)] * 20),
                fmt_case(1, [(1, 100)], []),
                fmt_case(50, [(50, 1)], [(1, 50, 1)]),
                fmt_case(5, [(1, 1000)] * 5, [(2, 4, 999)]),
            ]
        ),
    )

    suite.add(
        "12_numeric",
        "int64_overflow_boundaries",
        fmt_test(
            [
                fmt_case(MAX_N, [(MAX_N, 1)], [(1, MAX_N, MAX_W)] * MAX_M),
                fmt_case(MAX_N, [(MAX_N, 100_000_000)], [(1, MAX_N, MAX_W)] * 100),
                fmt_case(MAX_N, [(MAX_N, 100_000_000)], [(1, MAX_N, MAX_W)] * 101),
                fmt_case(MAX_N, [(MAX_N, 100_000_000)], [(1, MAX_N, MAX_W)] * 99),
                fmt_case(1, [(1, 1)], [(1, 1, MAX_W)] * 2148),
                fmt_case(1, [(1, 1)], [(1, 1, MAX_W)] * 4295),
            ]
        ),
    )
    suite.add(
        "12_numeric",
        "large_carry_and_deficit_product",
        fmt_test(
            [
                fmt_case(
                    MAX_N,
                    [(1, 1), (MAX_N - 1, MAX_C)],
                    [(1, 1, MAX_W)] * MAX_M,
                ),
                fmt_case(
                    MAX_N,
                    [(100_000_000, 1), (100_000_000, MAX_C)],
                    [(1, 100_000_000, MAX_W)] * 100,
                ),
                fmt_case(
                    MAX_N,
                    [(100_000_000, 1), (100_000_000, MAX_C)],
                    [(1, 100_000_000, MAX_W)] * 101,
                ),
            ]
        ),
    )
    suite.add(
        "12_numeric",
        "beyond_float64_exact",
        fmt_test(
            [
                fmt_case(
                    MAX_N,
                    [(100_000_000, 1), (100_000_000, 1)],
                    [(1, 100_000_000, MAX_W)] * 1000,
                ),
                fmt_case(
                    MAX_N,
                    [(100_000_000, 1), (100_000_000, 2)],
                    [(1, 100_000_000, MAX_W)] * 1000 + [(100_000_001, 100_000_001, 1)],
                ),
            ]
        ),
    )

    long_cases = []
    for tci in range(MAX_T):
        blocks = even_blocks(
            MAX_N,
            MAX_K,
            lambda i, tc=tci: 1 + ((i * 7919 + tc * 104729) % MAX_C),
        )
        pours = []
        for i in range(MAX_M):
            left = 1 + ((i * 19_997 + tci * 31_337) % (MAX_N - 10_000))
            span = 100 + ((i * 1237 + tci * 997) % 100_000)
            right = min(MAX_N, left + span)
            water = 1 + ((i * 65537 + tci * 1337) % MAX_W)
            pours.append((left, right, water))
        long_cases.append(fmt_case(MAX_N, blocks, pours))
    suite.add("13_long_run", "t10_full_k_m_varied", fmt_test(long_cases))

    extreme_cases = []
    for tci in range(MAX_T):
        blocks = even_blocks(
            MAX_N,
            MAX_K,
            lambda i, tc=tci: 1 if (i + tc) % 3 == 0 else (MAX_C if (i + tc) % 3 == 1 else 50_000_000),
        )
        pours = [
            (1, MAX_N, MAX_W) if i < 200 else (1 + (i * 19997) % MAX_N, min(MAX_N, 1 + (i * 19997) % MAX_N + 5_000_000), MAX_W)
            for i in range(MAX_M)
        ]
        extreme_cases.append(fmt_case(MAX_N, blocks, pours))
    suite.add("14_extreme", "t10_combined_maxima", fmt_test(extreme_cases))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros",
        "01\r\n00010\t002\t001\r\n05\t06\r\n05\t03\r\n03\t09\t05\r\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "no_trailing_newline_spaces",
        "2   \n10 2 1  \n5 6\n5 3\n3 9 5\n4 1 1\n4 3\n1 4 10",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Iterative coordinate compression sweep over at most 22001 intervals uses zero recursion or chain depth.",
    )

    mem_blocks = even_blocks(MAX_N, MAX_K, lambda i: 1000 + i)
    mem_pours = [
        (i * 9_000 + 1, i * 9_000 + 4_500, 1000 + (i % 500))
        for i in range(MAX_M)
    ]
    suite.add(
        "17_memory",
        "t10_max_distinct_coords",
        fmt_test([fmt_case(MAX_N, mem_blocks, mem_pours)] * MAX_T),
    )

    suite.skip(
        "18_precision",
        "All capacities, water volumes, overflows, and counts are exact integers without floating-point rounding.",
    )

    coll_blocks = even_blocks(MAX_N, MAX_K, lambda i: 1 << (i % 26))
    coll_pours = [
        (MAX_N // 2 - (i % 4), MAX_N // 2 + (i % 4), MAX_W - (i % 3))
        for i in range(MAX_M)
    ]
    suite.add(
        "19_collision",
        "clustered_midpoint_pow2_caps",
        fmt_test([fmt_case(MAX_N, coll_blocks, coll_pours)]),
    )

    rev_pours_sample = [(3, 9, 5), (1, 4, 3), (6, 10, 4), (2, 7, 2)]
    assert solve_one_sweep(10, [(5, 6), (5, 3)], rev_pours_sample) == solve_one_sweep(
        10, [(5, 6), (5, 3)], list(reversed(rev_pours_sample))
    )
    suite.add(
        "20_heuristic_trap",
        "order_independence_pair",
        fmt_test(
            [
                fmt_case(10, [(5, 6), (5, 3)], rev_pours_sample),
                fmt_case(10, [(5, 6), (5, 3)], list(reversed(rev_pours_sample))),
            ]
        ),
    )
    suite.add(
        "20_heuristic_trap",
        "miss_next_fill_by_one",
        fmt_test(
            [
                fmt_case(
                    20,
                    [(2, 1), (10, 100), (8, 5)],
                    [(1, 2, 101), (3, 12, 95), (13, 20, 4)],
                ),
                fmt_case(
                    20,
                    [(2, 1), (10, 100), (8, 5)],
                    [(1, 2, 100), (3, 12, 95), (13, 20, 4)],
                ),
            ]
        ),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}"
    )


if __name__ == "__main__":
    main()
