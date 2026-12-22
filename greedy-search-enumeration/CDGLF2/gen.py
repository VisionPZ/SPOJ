#!/usr/bin/env python3
import itertools
import operator
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def solve_case(n, w, ds, vs):
    cap = w // 2 if w > 0 else 0
    free_points = 0
    items = []
    for d, v in zip(ds, vs):
        if v <= 0:
            continue
        if d == 0:
            free_points += v
        elif 0 < d <= cap:
            items.append((d, v))
    if not items:
        return free_points
    total_d = sum(d for d, _ in items)
    if total_d <= cap:
        return free_points + sum(v for _, v in items)
    dp = [0] * (cap + 1)
    add = operator.add
    rep = itertools.repeat
    for d, v in items:
        dp = dp[:d] + list(map(max, dp[d:], map(add, dp, rep(v))))
    return free_points + dp[cap]


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    it = iter(tokens)
    t = int(next(it))
    out = []
    for _ in range(t):
        n = int(next(it))
        w = int(next(it))
        ds = [int(next(it)) for _ in range(n)]
        vs = [int(next(it)) for _ in range(n)]
        out.append(str(solve_case(n, w, ds, vs)))
    return "\n".join(out) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for n, w, ds, vs in cases:
        lines.append(f"{n} {w}")
        lines.append(" ".join(str(x) for x in ds))
        lines.append(" ".join(str(x) for x in vs))
    return "\n".join(lines) + "\n"


def brute_force(n, w, ds, vs):
    best = 0
    for mask in range(1 << n):
        cost = 0
        val = 0
        for i in range(n):
            if mask & (1 << i):
                cost += 2 * ds[i]
                val += vs[i]
        if cost <= w and val > best:
            best = val
    return best


def verify_small():
    import random
    rng = random.Random(123456)
    for _ in range(100):
        n = rng.randint(1, 10)
        w = rng.randint(1, 25)
        ds = [rng.randint(1, 15) for _ in range(n)]
        vs = [rng.randint(1, 1000) for _ in range(n)]
        got = solve_case(n, w, ds, vs)
        exp = brute_force(n, w, ds, vs)
        if got != exp:
            raise AssertionError(f"oracle mismatch: {n} {w} {ds} {vs}: got {got}, exp {exp}")


def build_suite():
    verify_small()
    max_input_target = 3 + 50 * (10 + 1000 * 10 + 1000 * 10)
    max_output_target = 50 * (11 + 1)
    suite = Suite(
        "CDGLF2",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.sample("1\n3 10\n3 4 1\n100 200 300\n")

    suite.add("02_tiny", "w1_none_fit", format_cases([(1, 1, [1], [1])]))
    suite.add("02_tiny", "w2_exact_fit", format_cases([(1, 2, [1], [1])]))
    suite.add("02_tiny", "w2_too_far", format_cases([(1, 2, [2], [100000000])]))
    suite.add("02_tiny", "max_d_exact", format_cases([(1, 1000, [500], [100000000])]))
    suite.add("02_tiny", "max_d_over", format_cases([(1, 1000, [501], [100000000])]))

    suite.add("03_boundary", "odd_w_parity", format_cases([
        (3, 9, [2, 2, 1], [10, 10, 10]),
        (3, 9, [3, 2, 2], [50, 40, 40]),
        (2, 999, [499, 500], [100000000, 99999999]),
        (2, 1000, [499, 500], [99999999, 100000000]),
        (4, 1, [1, 1, 1, 1], [100000000, 100000000, 100000000, 100000000]),
    ]))
    suite.add("03_boundary", "exact_cap_vs_plus1", format_cases([
        (5, 100, [10, 20, 20, 21, 50], [10, 25, 25, 30, 59]),
        (4, 1000, [250, 250, 251, 500], [100000000, 100000000, 100000000, 199999999]),
        (3, 1000, [500, 501, 100000000], [100000000, 100000000, 100000000]),
    ]))
    suite.add("03_boundary", "min_and_max_vals", format_cases([
        (10, 1000, [1] * 10, [1] * 10),
        (10, 1000, [1] * 10, [100000000] * 10),
        (10, 1000, [100000000] * 10, [1] * 10),
        (10, 1000, [100000000] * 10, [100000000] * 10),
    ]))
    suite.add("03_boundary", "all_fit_exact", format_cases([
        (100, 1000, [5] * 100, [i + 1 for i in range(100)]),
        (500, 1000, [1] * 500, [100000000] * 500),
        (501, 1000, [1] * 501, [100000000] * 501),
    ]))
    suite.add("03_boundary", "single_item_sweep", format_cases([
        (1, 2 * d - 1, [d], [100000000]) for d in range(1, 26)
    ] + [
        (1, 2 * d, [d], [100000000]) for d in range(1, 26)
    ]))

    suite.add("04_structured", "sorted_inc", format_cases([
        (1000, 1000, [(i % 500) + 1 for i in range(1000)], [i * 100000 + 1 for i in range(1000)]),
        (500, 999, list(range(1, 501)), [i * 1000 for i in range(1, 501)]),
    ]))
    suite.add("04_structured", "sorted_dec", format_cases([
        (1000, 1000, [500 - (i % 500) for i in range(1000)], [100000000 - i * 1000 for i in range(1000)]),
        (500, 999, list(range(500, 0, -1)), [i * 1000 for i in range(500, 0, -1)]),
    ]))
    suite.add("04_structured", "all_equal_and_dups", format_cases([
        (1000, 1000, [5] * 1000, [777777] * 1000),
        (1000, 1000, [7] * 1000, [(i % 13) * 1000000 + 1 for i in range(1000)]),
        (1000, 1000, [500] * 1000, [i + 1 for i in range(1000)]),
    ]))
    suite.add("04_structured", "alternating", format_cases([
        (1000, 1000, [1 if i % 2 == 0 else 500 for i in range(1000)],
         [100 if i % 2 == 0 else 100000000 for i in range(1000)]),
        (1000, 1000, [10 if i % 2 == 0 else 100000000 for i in range(1000)],
         [100000000 - i if i % 2 == 0 else 100000000 for i in range(1000)]),
    ]))

    suite.add("05_adversarial", "strongly_correlated", format_cases([
        (1000, 1000, [(i * 37) % 100 + 1 for i in range(1000)],
         [((i * 37) % 100 + 1) * 1000000 + 100000 for i in range(1000)]),
        (1000, 999, [(i * 53) % 120 + 1 for i in range(1000)],
         [((i * 53) % 120 + 1) * 800000 + 50000 for i in range(1000)]),
    ]))
    suite.add("05_adversarial", "subset_sum", format_cases([
        (200, 1000, [(i * 17) % 97 + 3 for i in range(200)], [(i * 17) % 97 + 3 for i in range(200)]),
        (100, 999, [2 * ((i * 7) % 40 + 2) for i in range(100)], [2 * ((i * 7) % 40 + 2) for i in range(100)]),
    ]))
    suite.add("05_adversarial", "heavy_vs_light", format_cases([
        (501, 1000, [500] + [1] * 500, [100000000] + [200001] * 500),
        (501, 1000, [500] + [1] * 500, [100000000] + [199999] * 500),
        (3, 1000, [251, 250, 250], [100000000, 50000001, 50000001]),
    ]))
    suite.add("05_adversarial", "mixed_huge_and_small", format_cases([
        (1000, 1000, [100000000 if i % 5 != 0 else ((i * 11) % 50 + 1) for i in range(1000)],
         [100000000 if i % 5 != 0 else ((i * 29) % 1000000 + 1) for i in range(1000)])
        for _ in range(10)
    ]))
    suite.add("05_adversarial", "almost_all_same_d_prime", format_cases([
        (1000, 1000, [(i * 19) % 499 + 1 for i in range(1000)],
         [100000000 - ((i * 997) % 500000) for i in range(1000)])
        for _ in range(10)
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        count = 15
        for idx in range(count):
            mode = idx % 5
            if mode == 0:
                n = rng.randint(1, 20)
                w = rng.randint(1, 60)
                ds = [rng.randint(1, 40) for _ in range(n)]
                vs = [rng.randint(1, 1000) for _ in range(n)]
            elif mode == 1:
                n = rng.randint(20, 150)
                w = rng.randint(50, 1000)
                ds = [rng.randint(1, w // 2 + 10) for _ in range(n)]
                vs = [rng.randint(1, 100000000) for _ in range(n)]
            elif mode == 2:
                n = rng.randint(100, 500)
                w = rng.randint(200, 1000)
                ds = [rng.randint(1, 100000000) if rng.random() < 0.3 else rng.randint(1, 100) for _ in range(n)]
                vs = [rng.randint(1, 100000000) for _ in range(n)]
            elif mode == 3:
                n = rng.randint(100, 1000)
                w = rng.randint(1, 1000)
                base_d = [rng.randint(1, 500) for _ in range(n)]
                ds = base_d
                vs = [d * rng.randint(1, 100000) + rng.randint(1, 1000) for d in base_d]
            else:
                n = rng.randint(50, 300)
                w = rng.randint(1, 1000)
                ds = [rng.randint(1, 50) for _ in range(n)]
                vs = [rng.randint(90000000, 100000000) for _ in range(n)]
            cases.append((n, w, ds, vs))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=15)

    def make_exhaustive():
        items = []
        for w in (1, 2, 4, 5, 6):
            batch = []
            for d1 in (1, 2, 3):
                for d2 in (1, 2, 3):
                    for d3 in (1, 2, 3):
                        batch.append((3, w, [d1, d2, d3], [1, 2, 4]))
            items.append((f"all_d_w{w}", format_cases(batch[:50])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_case = (1000, 1000, [100000000] * 1000, [100000000] * 1000)
    suite.add("08_max_input", "t50_max_digits", format_cases([max_in_case] * 50))

    max_out_case = (1000, 1000, [1] * 1000, [100000000] * 1000)
    suite.add("09_max_output", "t50_max_answer", format_cases([max_out_case] * 50))

    suite.add("10_format", "blank_lines_spaces",
              "\n  2  \n\n  3   10  \n  3   4   1  \n\n  100   200   300 \n\n 2  5\n1 2\n10 20\n\n",
              raw=True)
    suite.add("10_format", "single_line_stream",
              "2 3 10 3 4 1 100 200 300 4 7 1 2 3 4 10 20 30 40\n",
              raw=True)
    suite.add("10_format", "wrapped_rows",
              "1\n5 10\n1\n2\n3\n4\n5\n10\n20\n30\n40\n50\n",
              raw=True)

    alt_state = []
    for i in range(50):
        if i % 2 == 0:
            alt_state.append((1000, 1000, [1] * 1000, [100000000] * 1000))
        else:
            alt_state.append((10, 1, [1] * 10, [100000000] * 10))
    suite.add("11_state", "max_then_zero", format_cases(alt_state))

    shrink_state = [(100, max(1, 1000 - i * 20), [(j % 30) + 1 for j in range(100)],
                     [10000000 + j for j in range(100)]) for i in range(50)]
    suite.add("11_state", "shrinking_cap", format_cases(shrink_state))

    suite.add("12_numeric", "int32_boundaries", format_cases([
        (22, 100, [1] * 22, [100000000] * 21 + [47483647]),
        (22, 100, [1] * 22, [100000000] * 21 + [47483648]),
        (22, 100, [1] * 22, [100000000] * 21 + [47483649]),
        (43, 100, [1] * 43, [100000000] * 42 + [94967295]),
        (43, 100, [1] * 43, [100000000] * 42 + [94967296]),
        (43, 100, [1] * 43, [100000000] * 42 + [94967297]),
    ]))
    suite.add("12_numeric", "max_sum_5e10", format_cases([
        (500, 1000, [1] * 500, [100000000] * 500),
        (1000, 1000, [1] * 500 + [2] * 500, [100000000] * 500 + [99999999] * 500),
    ]))
    suite.add("12_numeric", "huge_d_no_overflow", format_cases([
        (10, 1000, [100000000] * 9 + [500], [100000000] * 10),
        (10, 999, [100000000] * 9 + [500], [100000000] * 10),
    ]))

    long_run_cases = []
    for t in range(50):
        ds = [((i * 29 + t * 7) % 100) + 1 for i in range(1000)]
        vs = [((i * 9973 + t * 131) % 100000000) + 1 for i in range(1000)]
        long_run_cases.append((1000, 1000, ds, vs))
    suite.add("13_long_run", "t50_n1000_w1000_dense", format_cases(long_run_cases))

    extreme_cases = []
    for t in range(50):
        ds = [100000000 if (i % 10 == 0) else ((i * 13 + t) % 500 + 1) for i in range(1000)]
        vs = [100000000 - ((i * 17 + t * 3) % 1000) for i in range(1000)]
        extreme_cases.append((1000, 1000, ds, vs))
    suite.add("14_extreme", "t50_max_n_w_d_v", format_cases(extreme_cases))

    extreme_odd = []
    for t in range(50):
        ds = [((i * 31 + t * 5) % 499) + 1 for i in range(1000)]
        vs = [100000000 - (i % 100000) for i in range(1000)]
        extreme_odd.append((1000, 999, ds, vs))
    suite.add("14_extreme", "t50_odd_w999_max", format_cases(extreme_odd))

    suite.add("15_envelope", "crlf_tabs_leading_zeros",
              "002\t \r\n003\t010  \r\n003\t004\t001\t\r\n00100\t00200\t00300  \r\n002\t005\r\n001\t002\r\n00050\t00060",
              raw=True)
    suite.add("15_envelope", "no_trailing_nl_eof",
              "1\n4 12\n2 3 4 5\n10 20 30 40",
              raw=True)

    suite.skip("16_recursion",
               "Statement asks for 0/1 knapsack over independent site distances with no graph, tree, or recursive structure.")

    memory_cases = [
        (1000, 1000, [(i % 500) + 1 for i in range(1000)], [100000000 - i for i in range(1000)])
        for _ in range(50)
    ]
    suite.add("17_memory", "t50_full_dp_cycle", format_cases(memory_cases))

    suite.skip("18_precision",
               "Statement defines integer distances Di, integer values Vi, and integer distance cap W with no floating-point or division rounding.")

    collision_cases = [
        (1000, 1000, [17] * 1000, [(i * 991) % 100000000 + 1 for i in range(1000)]),
        (1000, 1000, [1, 2, 250, 251, 500] * 200, [(i * 773) % 100000000 + 1 for i in range(1000)]),
    ]
    suite.add("19_collision", "clustered_distances", format_cases(collision_cases))

    suite.add("20_heuristic_trap", "ratio_greedy_fails", format_cases([
        (3, 12, [1, 4, 3], [11, 40, 30]),
        (3, 100, [1, 25, 25], [1000, 24000, 24000]),
        (2, 100, [1, 50], [100, 4900]),
    ]))
    suite.add("20_heuristic_trap", "value_greedy_fails", format_cases([
        (3, 10, [5, 3, 2], [100, 60, 60]),
        (4, 20, [10, 4, 4, 2], [100, 40, 40, 40]),
    ]))
    suite.add("20_heuristic_trap", "distance_greedy_fails", format_cases([
        (4, 10, [1, 1, 1, 5], [1, 1, 1, 1000]),
        (3, 20, [2, 2, 10], [10, 10, 500]),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
