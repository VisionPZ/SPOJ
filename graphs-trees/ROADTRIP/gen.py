#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, "/home/pingz/Code/SPOJ/skills/spoj/tools")
from spoj_hardcases import Suite

MAX_N = 50000
MAX_C = 100_000_000
MAX_D = 100_000_000
MAX_COST = 100_000_000
MAX_T = 10

SAMPLE_INPUT = """2
5 10
10
20
30
40
50
1
2
1
2
1
5 15
10
20
30
40
50
1
2
1
2
1
"""


def solve_case_deque(cap, dists, costs):
    n = len(dists)
    if n == 0:
        return 0
    dq = deque([(costs[0], cap)])
    total = 0
    prev = 0
    for i in range(n):
        seg = dists[i] - prev
        rem = seg
        while rem > 0:
            price, amt = dq[0]
            if amt <= rem:
                total += price * amt
                rem -= amt
                dq.popleft()
            else:
                total += price * rem
                dq[0] = (price, amt - rem)
                rem = 0
        if i + 1 < n:
            nxt_cost = costs[i + 1]
            refill = seg
            while dq and dq[-1][0] >= nxt_cost:
                refill += dq.pop()[1]
            dq.append((nxt_cost, refill))
        prev = dists[i]
    return total


def solve_case_bruteforce(cap, dists, costs):
    n = len(dists)
    if n == 0:
        return 0
    pos = [0] + list(dists)
    total = 0
    for mile in range(pos[-1]):
        best = None
        for i in range(n):
            if pos[i] <= mile < pos[i] + cap:
                if best is None or costs[i] < best:
                    best = costs[i]
        total += best
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    it = iter(tokens)
    t = int(next(it))
    lines = []
    for _ in range(t):
        n = int(next(it))
        cap = int(next(it))
        dists = [int(next(it)) for _ in range(n)]
        costs = [int(next(it)) for _ in range(n)]
        lines.append(str(solve_case_deque(cap, dists, costs)))
    return "\n".join(lines) + "\n"


def fmt_case(cap, dists, costs):
    n = len(dists)
    parts = [f"{n} {cap}"]
    parts.extend(str(d) for d in dists)
    parts.extend(str(c) for c in costs)
    return "\n".join(parts)


def fmt_multi(cases):
    return str(len(cases)) + "\n" + "\n".join(fmt_case(c, d, w) for c, d, w in cases) + "\n"


def make_strict_dists(rng, n, max_gap, max_total=MAX_D):
    if n == 0:
        return []
    gaps = []
    remaining = max_total
    for i in range(n):
        left = n - i - 1
        hi = min(max_gap, remaining - left)
        if hi < 1:
            hi = 1
        g = rng.randint(1, hi)
        gaps.append(g)
        remaining -= g
    dists = []
    cur = 0
    for g in gaps:
        cur += g
        dists.append(cur)
    return dists


def make_random_case(rng, max_n=200):
    n = rng.randint(1, max_n)
    mode = rng.randint(0, 4)
    if mode == 0:
        cap = rng.randint(1, 20)
        dists = make_strict_dists(rng, n, cap, MAX_D)
        costs = [rng.randint(1, 10) for _ in range(n)]
    elif mode == 1:
        cap = rng.randint(1, 5000)
        dists = make_strict_dists(rng, n, cap, MAX_D)
        costs = [rng.randint(1, 1000) for _ in range(n)]
    elif mode == 2:
        cap = rng.randint(1, MAX_C)
        avg_max = max(1, MAX_D // n)
        dists = make_strict_dists(rng, n, min(cap, avg_max * 2), MAX_D)
        cap = max(cap, max(dists[i] - (dists[i - 1] if i else 0) for i in range(n)))
        cap = min(cap, MAX_C)
        costs = [rng.randint(1, MAX_COST) for _ in range(n)]
    elif mode == 3:
        cap = rng.randint(5, 50)
        dists = make_strict_dists(rng, n, max(1, cap // 2), MAX_D)
        palette = [rng.randint(1, 100) for _ in range(rng.randint(1, 4))]
        costs = [rng.choice(palette) for _ in range(n)]
    else:
        max_step = max(1, min(MAX_C, MAX_D // n))
        dists = make_strict_dists(rng, n, max_step, MAX_D)
        max_gap = max(dists[i] - (dists[i - 1] if i else 0) for i in range(n))
        cap = rng.randint(max_gap, min(MAX_C, dists[-1] + 5))
        costs = [rng.randint(0, MAX_COST) for _ in range(n)]
    return (cap, dists, costs)


def make_random_block(rng, _per_seed):
    t = rng.randint(3, MAX_T)
    max_n = rng.choice([25, 80, 200, 400])
    cases = [make_random_case(rng, max_n) for _ in range(t)]
    return fmt_multi(cases)


def make_exhaustive_blocks():
    all_cases = []
    for cap in (2, 3, 5):
        for w in itertools.product((1, 2, 3), repeat=4):
            dists = [1, 2, 3, 4]
            all_cases.append((cap, dists, list(w)))
    blocks = []
    chunk = 10
    for idx in range(0, len(all_cases), chunk):
        group = all_cases[idx:idx + chunk]
        if idx // chunk < 12:
            blocks.append((f"e{idx // chunk:02d}", fmt_multi(group)))
    return blocks


def self_check():
    assert oracle(SAMPLE_INPUT) == "70\n60\n"
    rng = random.Random(123456)
    for _ in range(200):
        n = rng.randint(1, 15)
        cap = rng.randint(1, 12)
        dists = make_strict_dists(rng, n, min(cap, 6), 120)
        costs = [rng.randint(0, 20) for _ in range(n)]
        assert solve_case_deque(cap, dists, costs) == solve_case_bruteforce(cap, dists, costs)
    assert solve_case_deque(MAX_C, [MAX_D], [MAX_COST]) == MAX_D * MAX_COST


def build_suite():
    root = Path(__file__).resolve().parent
    max_in_case_d = [99_950_000 + i for i in range(1, MAX_N + 1)]
    max_in_case_c = [MAX_COST] * MAX_N
    max_in_text = fmt_multi([(MAX_C, max_in_case_d, max_in_case_c)] * MAX_T)
    max_in_bytes = len(max_in_text.encode("utf-8"))
    max_out_text = fmt_multi([(MAX_C, [MAX_D], [MAX_COST])] * MAX_T)
    max_out_bytes = len(oracle(max_out_text).encode("utf-8"))

    suite = Suite(
        "ROADTRIP",
        oracle,
        root,
        level=2,
        min_random_seeds=36,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_min", fmt_multi([(1, [1], [1])]))
    suite.add("02_tiny", "single_zero_cost", fmt_multi([(100, [50], [0])]))
    suite.add("02_tiny", "two_up", fmt_multi([(1, [1, 2], [1, 2])]))
    suite.add("02_tiny", "two_down_tight", fmt_multi([(1, [1, 2], [2, 1])]))
    suite.add("02_tiny", "two_down_wide", fmt_multi([(2, [1, 2], [2, 1])]))
    suite.add("02_tiny", "single_max", fmt_multi([(MAX_C, [MAX_D], [MAX_COST])]))

    suite.add("03_boundary", "cap_vs_gap", fmt_multi([
        (10, [10, 20, 30], [5, 1, 10]),
        (11, [10, 20, 30], [5, 1, 10]),
        (19, [10, 20, 30], [1, 5, 1]),
        (20, [10, 20, 30], [1, 5, 1]),
        (21, [10, 20, 30], [1, 5, 1]),
        (29, [10, 20, 30], [1, 5, 10]),
        (30, [10, 20, 30], [1, 5, 10]),
        (31, [10, 20, 30], [1, 5, 10]),
    ]))
    suite.add("03_boundary", "next_cheaper_edge", fmt_multi([
        (10, [4, 9, 10, 11, 20], [5, 4, 3, 2, 1]),
        (10, [4, 9, 10, 11, 20], [5, 6, 7, 1, 2]),
        (10, [4, 9, 10, 11, 20], [5, 6, 1, 7, 2]),
        (10, [4, 9, 10, 11, 20], [5, 1, 6, 7, 2]),
        (10, [10, 11, 21, 31], [1, 10, 10, 1]),
        (10, [10, 11, 21, 31], [10, 1, 10, 10]),
    ]))
    suite.add("03_boundary", "all_zero_costs", fmt_multi([
        (1, [1, 2, 3, 4, 5], [0, 0, 0, 0, 0]),
        (MAX_C, [MAX_D // 2, MAX_D], [0, 0]),
    ]))

    suite.add("04_structured", "shapes", fmt_multi([
        (15, [i * 5 for i in range(1, 21)], list(range(1, 21))),
        (15, [i * 5 for i in range(1, 21)], list(range(20, 0, -1))),
        (15, [i * 5 for i in range(1, 21)], [7] * 20),
        (10, [i * 5 for i in range(1, 21)], [1 if i % 2 == 0 else 10 for i in range(20)]),
        (15, [i * 5 for i in range(1, 21)], [abs(10 - i) + 1 for i in range(20)]),
        (15, [i * 5 for i in range(1, 21)], [20 - abs(10 - i) for i in range(20)]),
        (12, [i * 4 for i in range(1, 21)], [((i // 4) + 1) * 3 for i in range(20)]),
    ]))

    adv_d_unit = list(range(1, MAX_N + 1))
    suite.add("05_adversarial", "inc_50k", fmt_multi([
        (MAX_N, adv_d_unit, list(range(1, MAX_N + 1))),
    ]))
    suite.add("05_adversarial", "dec_50k", fmt_multi([
        (MAX_N, adv_d_unit, list(range(MAX_N, 0, -1))),
    ]))
    suite.add("05_adversarial", "saw_50k", fmt_multi([
        (100, adv_d_unit, [1000 - (i % 97) if i % 101 != 0 else 1 for i in range(MAX_N)]),
    ]))
    suite.add("05_adversarial", "alt_50k", fmt_multi([
        (50, [i * 25 for i in range(1, MAX_N + 1)], [1 if i % 2 == 0 else MAX_COST for i in range(MAX_N)]),
    ]))

    suite.random_cases(make_random_block, seeds=36, per_seed=1)

    for label, text in make_exhaustive_blocks():
        suite.add("07_exhaustive", label, text)

    suite.add("08_max_input", "t10_n50k_max", max_in_text)
    suite.add("09_max_output", "t10_n1_maxout", max_out_text)

    suite.add(
        "10_format",
        "whitespace",
        "\n\n  3\n\n\t5   10  \n\n10\n20\n\t30\n40\n50\n1\n2\n1\n2\n1\n\n"
        "1\t100\n\n50\n\n7\n   2  10\n10 20\n3\n4\n",
    )

    suite.add("11_state", "alternating_sizes", fmt_multi([
        (1000, list(range(1, MAX_N + 1)), [100000 - i for i in range(MAX_N)]),
        (5, [5], [3]),
        (2, [2, 4, 6], [9, 1, 8]),
        (500, list(range(1, MAX_N + 1)), [(i * 37) % 1000 + 1 for i in range(MAX_N)]),
        (1, [1], [0]),
        (10, [10, 20, 30, 40], [100, 10, 100, 1]),
        (100, list(range(1, MAX_N + 1)), [i + 1 for i in range(MAX_N)]),
        (MAX_C, [MAX_D], [MAX_COST]),
        (3, [1, 2, 3, 4], [5, 4, 3, 2]),
        (1, [1, 2, 3], [1, 2, 3]),
    ]))

    suite.add("12_numeric", "overflow_64", fmt_multi([
        (MAX_C, [MAX_D], [MAX_COST]),
        (MAX_C, [MAX_D - 1, MAX_D], [MAX_COST, MAX_COST]),
        (50_000_000, [50_000_000, 100_000_000], [99_999_989, 99_999_971]),
        (MAX_C, [1, 50_000_000, 100_000_000], [100_000_000, 99_999_999, 1]),
        (2, [2, 4, 6, 8, 10], [100_000_000, 99_999_999, 100_000_000, 99_999_999, 100_000_000]),
        (40_000_000, [30_000_000, 60_000_000, 90_000_000, 100_000_000], [1, 99_999_999, 99_999_998, 99_999_997]),
    ]))

    rng_long = random.Random(20269901)
    long_cases = []
    for k in range(MAX_T):
        dists = [1000 * i + (i % 7) + 1 for i in range(1, MAX_N + 1)]
        if dists[-1] > MAX_D:
            dists = [i * 2000 for i in range(1, MAX_N + 1)]
        cap = rng_long.randint(2500, 40000)
        costs = [rng_long.randint(10_000_000, MAX_COST) for _ in range(MAX_N)]
        long_cases.append((cap, dists, costs))
    suite.add("13_long_run", "t10_n50k_random", fmt_multi(long_cases))

    ext_cases = []
    for k in range(MAX_T):
        dists = [99_950_000 - k * 1000 + i for i in range(1, MAX_N + 1)]
        costs = [
            MAX_COST - ((i * (k + 3)) % 50000)
            if i % (1000 + k * 7) != 0
            else MAX_COST - 90_000_000 + k
            for i in range(MAX_N)
        ]
        ext_cases.append((MAX_C - k, dists, costs))
    suite.add("14_extreme", "t10_n50k_combined", fmt_multi(ext_cases))

    envelope_in = (
        "0002\r\n"
        "0005\t0010   \r\n"
        "0010\r\n0020\r\n0030\r\n0040\r\n0050\r\n"
        "0001\r\n0002\r\n0001\r\n0002\r\n0001\r\n"
        "\r\n"
        "0003\t\t0015\r\n"
        "0005\t0010\t0020  \r\n"
        "0007\t0003\t0009"
    )
    suite.add("15_envelope", "crlf_zeros_eof", envelope_in, expected=oracle(envelope_in), raw=True)

    suite.skip(
        "16_recursion",
        "Iterative greedy and monotonic stack use constant call depth; problem has no recursive structure.",
    )

    suite.add("17_memory", "max_stack_two_50k", fmt_multi([
        (MAX_C, list(range(1, MAX_N + 1)), list(range(1, MAX_N + 1))),
        (MAX_C, list(range(1, MAX_N + 1)), list(range(MAX_N, 0, -1))),
    ]))

    suite.add("18_precision", "above_f64_exact", fmt_multi([
        (MAX_C, [99_999_999, 100_000_000], [99_999_999, 99_999_998]),
        (MAX_C, [1, 100_000_000], [99_999_999, 99_999_997]),
        (50_000_001, [50_000_001, 99_999_999], [99_999_999, 99_999_998]),
        (MAX_C, [1, 2, 3, 100_000_000], [99_999_999, 99_999_998, 99_999_997, 99_999_996]),
    ]))

    suite.skip(
        "19_collision",
        "Stations use dense sequential array indices 0..N-1; no hash map or key lookup exists.",
    )

    suite.add("20_heuristic_trap", "greedy_traps", fmt_multi([
        (10, [3, 6, 9, 12], [10, 5, 2, 1]),
        (10, [3, 6, 9, 12], [1, 10, 10, 10]),
        (10, [3, 6, 9, 12], [5, 1, 10, 10]),
        (10, [4, 8, 12, 16, 20], [2, 5, 3, 4, 1]),
        (10, [5, 10, 15, 20], [3, 3, 1, 10]),
        (10, [2, 4, 6, 8, 10], [5, 6, 5, 4, 10]),
        (20, [5, 10, 15, 30, 50], [2, 5, 3, 4, 1]),
        (15, [10, 20, 30, 40, 50], [2, 2, 1, 2, 2]),
    ]))

    return suite


def main():
    self_check()
    report = build_suite().write()
    print(f"wrote {report['case_count']} cases (level {report['suite_level']})")


if __name__ == "__main__":
    main()
