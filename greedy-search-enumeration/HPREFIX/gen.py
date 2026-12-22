#!/usr/bin/env python3
"""Test generator and independent oracle for SPOJ HPREFIX (Yungom)."""
from collections import Counter
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def oracle_dp(n, weights):
    if n <= 1:
        return 0
    sorted_w = sorted(weights)
    d = len(sorted_w)
    inf = 10 ** 30
    best_for = [inf] * (n + 1)
    best_for[1] = 0
    for count in range(2, n + 1):
        dp = [inf] * (count + 1)
        dp[0] = 0
        limit = min(d, count)
        for idx in range(limit):
            cost = sorted_w[idx]
            next_dp = [inf] * (count + 1)
            for used in range(count + 1):
                base = dp[used]
                if base == inf:
                    continue
                max_take = count - used
                for take in range(1, max_take + 1):
                    if idx == 0 and take == count:
                        continue
                    cand = base + take * cost + best_for[take]
                    if cand < next_dp[used + take]:
                        next_dp[used + take] = cand
            dp = next_dp
            if idx >= 1 and dp[count] < best_for[count]:
                best_for[count] = dp[count]
    return best_for[n]


def oracle_two_heap(n, weights):
    if n <= 1:
        return 0
    all_min = [0]
    top_n = [0]
    top_sum = 0
    rest = []
    removed_top = Counter()
    removed_rest = Counter()

    def clean_top():
        while top_n and removed_top.get(-top_n[0], 0) > 0:
            val = -heapq.heappop(top_n)
            removed_top[val] -= 1

    def clean_rest():
        while rest and removed_rest.get(rest[0], 0) > 0:
            val = heapq.heappop(rest)
            removed_rest[val] -= 1

    top_size = 1
    rest_size = 0
    best = None

    for _ in range(n - 1):
        expand_cost = heapq.heappop(all_min)
        if top_size > 0:
            clean_top()
            top_max = -top_n[0]
            if expand_cost <= top_max:
                removed_top[expand_cost] += 1
                top_sum -= expand_cost
                top_size -= 1
            else:
                removed_rest[expand_cost] += 1
                rest_size -= 1
        for letter_cost in weights:
            val = expand_cost + letter_cost
            heapq.heappush(all_min, val)
            if top_size < n:
                heapq.heappush(top_n, -val)
                top_sum += val
                top_size += 1
            else:
                clean_top()
                if val < -top_n[0]:
                    moved = -heapq.heappop(top_n)
                    top_sum += val - moved
                    heapq.heappush(top_n, -val)
                    heapq.heappush(rest, moved)
                    rest_size += 1
                else:
                    heapq.heappush(rest, val)
                    rest_size += 1
        while top_size < n and rest_size > 0:
            clean_rest()
            moved = heapq.heappop(rest)
            rest_size -= 1
            heapq.heappush(top_n, -moved)
            top_sum += moved
            top_size += 1
        if top_size == n:
            if best is None or top_sum < best:
                best = top_sum

    return best


def verify_oracles():
    assert oracle_dp(3, [1, 10, 100, 1000]) == 23
    assert oracle_two_heap(3, [1, 10, 100, 1000]) == 23
    assert oracle_dp(1, [42]) == 0
    assert oracle_two_heap(1, [42]) == 0
    assert oracle_dp(5, [0, 10, 100]) == 40
    assert oracle_two_heap(5, [0, 10, 100]) == 40
    assert oracle_dp(4, [10, 10, 10, 10]) == 40
    assert oracle_two_heap(4, [10, 10, 10, 10]) == 40
    rng = random.Random(7)
    for _ in range(40):
        n = rng.randint(1, 10)
        d = rng.randint(1 if n == 1 else 2, 7)
        ws = [rng.randint(0, 30) for _ in range(d)]
        assert oracle_dp(n, ws) == oracle_two_heap(n, ws)


def solve_stream(text):
    tokens = text.split()
    out = []
    pos = 0
    total = len(tokens)
    while pos + 1 < total:
        n = int(tokens[pos])
        d = int(tokens[pos + 1])
        pos += 2
        if n == 0 and d == 0:
            break
        ws = [int(tokens[pos + idx]) for idx in range(d)]
        pos += d
        ans = oracle_two_heap(n, ws)
        if n <= 8:
            assert ans == oracle_dp(n, ws)
        out.append(str(ans))
    return "\n".join(out) + ("\n" if out else "")


def fmt_cases(cases):
    lines = []
    for n, ws in cases:
        lines.append(f"{n} {len(ws)}")
        lines.append(" ".join(str(x) for x in ws))
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        roll = idx % 10
        if roll == 0:
            n = 1
            d = rng.randint(1, 12)
            ws = [rng.randint(0, 10 ** 6) for _ in range(d)]
        elif roll in (1, 2):
            n = rng.randint(2, 10)
            d = rng.randint(2, 10)
            ws = [rng.randint(0, 20) for _ in range(d)]
        elif roll in (3, 4):
            n = rng.randint(2, 40)
            d = rng.randint(2, 40)
            ws = [rng.randint(0, 1000) for _ in range(d)]
        elif roll in (5, 6):
            n = rng.randint(10, 80)
            d = rng.randint(2, 60)
            ws = [rng.randint(0, 10 ** 9) for _ in range(d)]
        elif roll == 7:
            n = rng.randint(2, 30)
            d = rng.randint(2, 25)
            ws = [rng.choice([0, 1, 2, 5, 10, 100]) for _ in range(d)]
        elif roll == 8:
            n = rng.randint(2, 25)
            d = 2
            ws = [rng.randint(0, 10 ** 9), rng.randint(0, 10 ** 9)]
        else:
            n = rng.randint(50, 200)
            d = rng.randint(2, 50)
            ws = [rng.randint(0, 10 ** 7) for _ in range(d)]
        cases.append((n, ws))
    return fmt_cases(cases)


def main():
    verify_oracles()
    suite = Suite(
        "HPREFIX",
        solve_stream,
        ROOT,
        level=2,
        max_input_bytes=100_000,
        max_output_bytes=20_000,
    )

    suite.sample("3 4\n1 10 100 1000\n0 0\n")

    suite.add("02_tiny", "n1_d1_zero", fmt_cases([(1, [0])]))
    suite.add("02_tiny", "n1_d1_pos", fmt_cases([(1, [1]), (1, [10 ** 9])]))
    suite.add("02_tiny", "n1_d2", fmt_cases([(1, [5, 10]), (1, [0, 0])]))
    suite.add("02_tiny", "n2_d2_zeros", fmt_cases([(2, [0, 0]), (2, [0, 1]), (2, [1, 0])]))
    suite.add("02_tiny", "n2_d2_pos", fmt_cases([(2, [1, 1]), (2, [1, 100]), (2, [100, 1])]))
    suite.add("02_tiny", "n3_d2", fmt_cases([(3, [0, 0]), (3, [0, 1]), (3, [2, 5])]))

    suite.add("03_boundary", "n1_d200", fmt_cases([(1, [10 ** 9] * 200)]))
    suite.add("03_boundary", "n2_d200", fmt_cases([(2, [0] + [10 ** 9] * 199), (2, [10 ** 9] * 200)]))
    suite.add("03_boundary", "n199_d200", fmt_cases([(199, [1] * 200), (199, list(range(200, 0, -1)))]))
    suite.add("03_boundary", "n200_d2", fmt_cases([(200, [1, 2]), (200, [0, 10 ** 9]), (200, [10 ** 9, 10 ** 9])]))
    suite.add("03_boundary", "n200_d199", fmt_cases([(200, [0] * 199), (200, [10 ** 9] * 199)]))
    suite.add("03_boundary", "n200_d200", fmt_cases([(200, [1] * 200), (200, list(range(1, 201)))]))

    suite.add("04_structured", "asc_desc", fmt_cases([(10, list(range(1, 11))), (10, list(range(10, 0, -1)))]))
    suite.add("04_structured", "equal_and_zero", fmt_cases([(20, [7] * 15), (50, [0] * 30)]))
    suite.add("04_structured", "leading_zeros", fmt_cases([(50, [0] + [100] * 29), (50, [0, 0] + [100] * 28)]))
    suite.add("04_structured", "alternating", fmt_cases([(40, [1, 1000] * 20), (60, [5 * i + 3 for i in range(50)])]))
    suite.add("04_structured", "geometric", fmt_cases([(40, [1 << i for i in range(25)]), (30, [10 ** i for i in range(10)])]))
    suite.add("04_structured", "two_clusters", fmt_cases([(80, [1] * 10 + [10000] * 10), (80, [10000] * 10 + [1] * 10)]))

    suite.add("05_adversarial", "skewed_chain", fmt_cases([(200, [1, 10 ** 9]), (200, [10 ** 9, 1])]))
    suite.add("05_adversarial", "zero_ties", fmt_cases([(200, [0, 1] + [10 ** 9] * 198)]))
    suite.add("05_adversarial", "flat_equal_200", fmt_cases([(200, [10] * 200)]))
    suite.add("05_adversarial", "dense_ties", fmt_cases([(200, [1, 1, 1, 100, 100, 100] + [10 ** 6] * 194), (150, [1, 2, 3] * 60)]))
    suite.add("05_adversarial", "huge_then_tiny", fmt_cases([(200, [10 ** 6] * 198 + [1, 2]), (200, [1, 2, 1000000, 1000001]), (120, [1, 100, 101, 102, 103])]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        d2_cases = []
        for n in range(1, 5):
            for a in range(4):
                if n == 1:
                    d2_cases.append((1, [a]))
                for b in range(a, 4):
                    d2_cases.append((n, [a, b]))
                    if a != b:
                        d2_cases.append((n, [b, a]))
        yield "d1_d2_small", fmt_cases(d2_cases)

        d3_n2 = [(2, [a, b, c]) for a in range(3) for b in range(a, 3) for c in range(b, 3)]
        yield "d3_n2_all", fmt_cases(d3_n2)

        d3_n3 = [(3, [a, b, c]) for a in range(3) for b in range(a, 3) for c in range(b, 3)]
        yield "d3_n3_all", fmt_cases(d3_n3)

        d4_n3 = [(3, [a, b, c, e]) for a in range(2) for b in range(a, 2) for c in range(b, 2) for e in range(c, 2)]
        yield "d4_n3_binary_w", fmt_cases(d4_n3)

    suite.exhaustive_cases(make_exhaustive)

    max_in_rng = random.Random(20260808)
    max_in_cases = []
    while len(fmt_cases(max_in_cases)) < 98_000:
        ws = [max_in_rng.randint(100_000_000, 999_999_999) for _ in range(200)]
        max_in_cases.append((200, ws))
    suite.add("08_max_input", "full_200x200", fmt_cases(max_in_cases))

    max_out_rng = random.Random(20260909)
    max_out_cases = []
    out_est = 0
    while out_est < 19_600:
        n = max_out_rng.randint(50, 200)
        d = max_out_rng.randint(2, 5)
        ws = [max_out_rng.randint(10 ** 8, 10 ** 9) for _ in range(d)]
        max_out_cases.append((n, ws))
        out_est += 13
    suite.add("09_max_output", "many_12digit_answers", fmt_cases(max_out_cases))

    suite.add(
        "10_format",
        "spacing_and_blanks",
        "\n\n  3   4  \n\n  1   10\n  100   1000 \n\n"
        "5 3\n  0   10   100\n\n"
        "4 4\n10\n10\n10\n10\n\n"
        "  0   0  \n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "wrapped_weights",
        "4 8\n100\n90\n80\n70\n60\n50\n40\n30\n0 0\n",
    )

    suite.add("11_state", "mixed_sizes", fmt_cases(
        [(200, [1] * 200), (1, [999]), (200, [0] * 200), (3, [1, 10, 100, 1000])] * 10
    ))
    suite.add("11_state", "identical_repeats", fmt_cases(
        [(5, [1000, 100, 10, 1])] * 20 + [(100, [1, 2, 1000, 1001])] * 5
    ))

    suite.add("12_numeric", "e12_costs", fmt_cases([(2, [10 ** 12, 10 ** 12]), (200, [10 ** 12] * 200), (200, [10 ** 12, 10 ** 12])]))
    suite.add("12_numeric", "e14_costs", fmt_cases([(200, [0, 10 ** 14]), (200, [1, 10 ** 14]), (200, [10 ** 14, 10 ** 14]), (200, [10 ** 14] * 200)]))
    suite.add("12_numeric", "e15_costs", fmt_cases([(50, [0] + [10 ** 15] * 49), (10, [10 ** 15, 10 ** 15 + 1])]))
    suite.add("12_numeric", "e17_and_zero", fmt_cases([(200, [0] * 200), (2, [10 ** 17, 10 ** 17])]))

    lr_rng = random.Random(20261313)
    long_run_a = [(200, list(range(1, 201))) for _ in range(40)]
    long_run_b = [(200, [1, 2] + [lr_rng.randint(3, 50) for _ in range(198)]) if idx % 2 == 0 else (200, [lr_rng.randint(1, 1000) for _ in range(200)]) for idx in range(80)]
    suite.add("13_long_run", "repeated_ramp_200", fmt_cases(long_run_a))
    suite.add("13_long_run", "repeated_random_200", fmt_cases(long_run_b))

    ext_rng = random.Random(20261414)
    extreme_cases = [
        (200, [1, 10 ** 12] + [10 ** 12 + idx for idx in range(198)]),
        (200, [10 ** 12] * 200),
        (200, [0, 10 ** 14] + [10 ** 14 + idx for idx in range(198)]),
        (200, [10 ** 13 - idx for idx in range(200)]),
    ]
    for _ in range(20):
        extreme_cases.append((200, [ext_rng.randint(10 ** 11, 10 ** 12) for _ in range(200)]))
    suite.add("14_extreme", "combined_max_all", fmt_cases(extreme_cases))

    suite.add(
        "15_envelope",
        "crlf_tabs_zeros_no_nl",
        "003\t004\r\n001\t010   0100\t1000  \r\n\r\n"
        "0005\t0003\r\n0000\t0010\t0100\r\n"
        "0000\t0000",
        expected="23\n40\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "trailing_after_sentinel",
        "3 4\n1 10 100 1000\n0 0\n999 999\n1 2 3\n",
        expected="23\n",
    )

    suite.skip(
        "16_recursion",
        "HPREFIX uses iterative flat-array frontier expansion with zero recursion or deep graph traversal.",
    )

    mem_cases = [(200, [idx % 17 for idx in range(200)]) for _ in range(25)]
    suite.add("17_memory", "max_200x200_buffers", fmt_cases(mem_cases))

    suite.skip(
        "18_precision",
        "HPREFIX operates strictly on exact non-negative integer costs and sums with no floating point.",
    )

    suite.add("19_collision", "equal_and_near_equal", fmt_cases([
        (200, [1_000_000] * 200),
        (200, [1_000_000 + (idx % 3) for idx in range(200)]),
    ]))
    suite.add("19_collision", "clustered_buckets", fmt_cases([
        (200, [1 << (idx % 20) for idx in range(200)]),
        (150, [0] * 100 + [1] * 100),
        (180, [10 ** 6] * 50 + [10 ** 6 + 1] * 50 + [10 ** 6 + 2] * 50 + [10 ** 6 + 3] * 50),
    ]))

    suite.add("20_heuristic_trap", "root_full_wrong", fmt_cases([(3, [1, 10, 100, 1000]), (4, [1, 10, 100])]))
    suite.add("20_heuristic_trap", "binary_only_wrong", fmt_cases([(3, [10, 10, 10, 10]), (4, [10, 10, 10, 10])]))
    suite.add("20_heuristic_trap", "unsorted_input_trap", fmt_cases([(4, [1000, 100, 10, 1])]))
    suite.add("20_heuristic_trap", "mixed_depth_trap", fmt_cases([(5, [1, 2, 100, 1000]), (6, [1, 10, 12])]))
    suite.add("20_heuristic_trap", "tie_branch_trap", fmt_cases([(7, [1, 3, 4, 5, 100]), (8, [2, 2, 3, 10, 10]), (12, [1, 10, 11, 12])]))

    suite.write()


if __name__ == "__main__":
    main()
