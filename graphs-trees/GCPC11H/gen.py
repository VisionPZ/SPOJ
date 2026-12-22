#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 10**30

SAMPLE_INPUT = """3
2 100
4 7 8 2 3
1 4 6 1 2
2 20
4 2 3 7 8
1 1 2 4 6
3 5
1 2 2 2 1
1 1 2 2 2
1 2 2 1 2
"""


def edge_cost(row, prev_dir, next_dir):
    _, cbb, cbe, ceb, cee = row
    if prev_dir == 0 and next_dir == 0:
        return ceb
    if prev_dir == 0 and next_dir == 1:
        return cee
    if prev_dir == 1 and next_dir == 0:
        return cbb
    return cbe


def brute_case(time_budget, rows):
    n = len(rows)
    base = sum(r[0] for r in rows)
    best = INF
    best_mask = -1
    ways = 0
    for mask in range(1 << n):
        trans = 0
        for i in range(n):
            d0 = (mask >> i) & 1
            d1 = (mask >> ((i + 1) % n)) & 1
            trans += edge_cost(rows[i], d0, d1)
        total = base + trans
        if total < best:
            best = total
            best_mask = mask
            ways = 1
        elif total == best:
            ways += 1
    if best > time_budget:
        return "IMPOSSIBLE", best, ways
    path = "".join("F" if ((best_mask >> i) & 1) == 0 else "B" for i in range(n))
    return path, best, ways


def solve_case_oracle(time_budget, rows):
    n = len(rows)
    base = sum(r[0] for r in rows)
    best_cost = INF
    best_seq = None
    best_ways = 0

    for start_dir in (0, 1):
        dp0 = [INF] * (n + 1)
        dp1 = [INF] * (n + 1)
        w0 = [0] * (n + 1)
        w1 = [0] * (n + 1)
        if start_dir == 0:
            dp0[0] = 0
            w0[0] = 1
        else:
            dp1[0] = 0
            w1[0] = 1

        for i in range(n):
            _, cbb, cbe, ceb, cee = rows[i]
            p0, p1 = dp0[i], dp1[i]
            pw0, pw1 = w0[i], w1[i]

            c00 = p0 + ceb
            c10 = p1 + cbb
            if c00 < c10:
                dp0[i + 1] = c00
                w0[i + 1] = pw0
            elif c10 < c00:
                dp0[i + 1] = c10
                w0[i + 1] = pw1
            else:
                dp0[i + 1] = c00
                w0[i + 1] = min(2, pw0 + pw1)

            c01 = p0 + cee
            c11 = p1 + cbe
            if c01 < c11:
                dp1[i + 1] = c01
                w1[i + 1] = pw0
            elif c11 < c01:
                dp1[i + 1] = c11
                w1[i + 1] = pw1
            else:
                dp1[i + 1] = c01
                w1[i + 1] = min(2, pw0 + pw1)

        trans_cost = dp0[n] if start_dir == 0 else dp1[n]
        trans_ways = w0[n] if start_dir == 0 else w1[n]
        total = base + trans_cost

        if total < best_cost:
            best_cost = total
            best_ways = trans_ways
            if total <= time_budget:
                seq = [0] * n
                cur = start_dir
                for i in range(n - 1, 0, -1):
                    _, cbb, cbe, ceb, cee = rows[i]
                    if cur == 0:
                        if dp0[i] + ceb == dp0[i + 1]:
                            cur = 0
                        else:
                            cur = 1
                    else:
                        if dp0[i] + cee == dp1[i + 1]:
                            cur = 0
                        else:
                            cur = 1
                    seq[i] = cur
                seq[0] = start_dir
                best_seq = "".join("F" if d == 0 else "B" for d in seq)
        elif total == best_cost:
            best_ways = min(2, best_ways + trans_ways)

    if best_cost > time_budget:
        ans = "IMPOSSIBLE"
    else:
        assert best_seq is not None
        check = base + sum(
            edge_cost(rows[i], 0 if best_seq[i] == "F" else 1,
                      0 if best_seq[(i + 1) % n] == "F" else 1)
            for i in range(n)
        )
        assert check == best_cost
        ans = best_seq

    if n <= 10:
        b_ans, b_cost, b_ways = brute_case(time_budget, rows)
        assert b_cost == best_cost, f"cost mismatch {b_cost} != {best_cost}"
        if best_cost <= time_budget and best_ways == 1:
            assert b_ways == 1 and b_ans == ans, f"ans mismatch {b_ans} != {ans}"
        elif best_cost > time_budget:
            assert b_ans == "IMPOSSIBLE"
    return ans, best_cost, best_ways


def oracle(text):
    tokens = text.split()
    assert tokens, "empty input"
    c = int(tokens[0])
    pos = 1
    out_lines = []
    for _ in range(c):
        n = int(tokens[pos])
        t = int(tokens[pos + 1])
        pos += 2
        rows = []
        for _ in range(n):
            cp = int(tokens[pos])
            cbb = int(tokens[pos + 1])
            cbe = int(tokens[pos + 2])
            ceb = int(tokens[pos + 3])
            cee = int(tokens[pos + 4])
            pos += 5
            rows.append((cp, cbb, cbe, ceb, cee))
        ans, _, _ = solve_case_oracle(t, rows)
        out_lines.append(ans)
    assert pos == len(tokens), f"leftover tokens: {pos} != {len(tokens)}"
    return "\n".join(out_lines) + "\n"


def format_cases(cases):
    parts = [str(len(cases))]
    for t, rows in cases:
        parts.append(f"{len(rows)} {t}")
        for r in rows:
            parts.append(f"{r[0]} {r[1]} {r[2]} {r[3]} {r[4]}")
    return "\n".join(parts) + "\n"


def build_forced_pattern(pattern, cp=0, low=0, high=10):
    n = len(pattern)
    rows = []
    for i in range(n):
        d0 = 0 if pattern[i] == "F" else 1
        d1 = 0 if pattern[(i + 1) % n] == "F" else 1
        costs = [high, high, high, high]
        if d0 == 0 and d1 == 0:
            costs[2] = low
        elif d0 == 0 and d1 == 1:
            costs[3] = low
        elif d0 == 1 and d1 == 0:
            costs[0] = low
        else:
            costs[1] = low
        rows.append((cp, costs[0], costs[1], costs[2], costs[3]))
    return rows


def make_unique_random_case(rng, n, max_cp=1000, max_edge=1000, feasible_prob=0.6):
    while True:
        rows = [
            (
                rng.randint(0, max_cp),
                rng.randint(0, max_edge),
                rng.randint(0, max_edge),
                rng.randint(0, max_edge),
                rng.randint(0, max_edge),
            )
            for _ in range(n)
        ]
        _, best_cost, ways = solve_case_oracle(10**18, rows)
        if best_cost <= 10**6 and rng.random() < feasible_prob:
            if ways != 1:
                continue
            slack = rng.randint(0, min(500, 10**6 - best_cost))
            return best_cost + slack, rows
        if best_cost > 0:
            t = min(10**6, max(0, best_cost - rng.randint(1, min(500, best_cost))))
            return t, rows


def main():
    suite = Suite(
        "GCPC11H",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=4000000,
        max_output_bytes=300000,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_all", format_cases([
        (10, [(4, 5, 6, 2, 7)]),
        (10, [(4, 5, 2, 6, 7)]),
        (6, [(4, 5, 6, 2, 7)]),
        (5, [(4, 5, 6, 2, 7)]),
        (0, [(0, 1, 1, 0, 1)]),
        (0, [(0, 1, 0, 1, 1)]),
        (0, [(0, 1, 1, 1, 1)]),
    ]))

    suite.add("02_tiny", "n2_four_dirs", format_cases([
        (100, build_forced_pattern("FF", cp=3, low=1, high=9)),
        (100, build_forced_pattern("FB", cp=3, low=1, high=9)),
        (100, build_forced_pattern("BF", cp=3, low=1, high=9)),
        (100, build_forced_pattern("BB", cp=3, low=1, high=9)),
    ]))

    suite.add("02_tiny", "n1_edge_symmetry", format_cases([
        (100, [(0, 10, 5, 6, 10)]),
        (100, [(0, 10, 6, 5, 10)]),
        (5, [(0, 0, 5, 6, 0)]),
        (4, [(0, 0, 5, 6, 0)]),
    ]))

    suite.add("03_boundary", "tight_budget", format_cases([
        (1000000, build_forced_pattern("FBFBFBFBFB", cp=99999, low=1, high=5)),
        (999999, build_forced_pattern("FBFBFBFBFB", cp=99999, low=1, high=5)),
        (1000000, build_forced_pattern("F" * 100000, cp=10, low=0, high=5)),
        (999999, build_forced_pattern("F" * 100000, cp=10, low=0, high=5)),
        (0, build_forced_pattern("BBFFBB", cp=0, low=0, high=1000000)),
        (1000000, build_forced_pattern("B" * 100000, cp=9, low=1, high=1000000)),
    ]))

    suite.add("03_boundary", "single_large_costs", format_cases([
        (1000000, [(1000000, 1000000, 1000000, 0, 1000000)]),
        (999999, [(1000000, 1000000, 1000000, 0, 1000000)]),
        (1000000, [(0, 1000000, 1000000, 1000000, 1000000)]),
        (1000000, [(0, 1000000, 1000000, 1000000, 0)]),
        (1000000, [(0, 0, 1000000, 1000000, 1000000)]),
        (1000000, [(0, 1000000, 1000000, 0, 1000000)]),
    ]))

    suite.add("03_boundary", "n100k_zero_budget", format_cases([
        (0, build_forced_pattern("FBFBF" * 20000, cp=0, low=0, high=1)),
        (0, build_forced_pattern("B" * 100000, cp=0, low=0, high=1000000)),
    ]))

    suite.add("04_structured", "patterns", format_cases([
        (1000000, build_forced_pattern("F" * 500, cp=2, low=1, high=100)),
        (1000000, build_forced_pattern("B" * 500, cp=2, low=1, high=100)),
        (1000000, build_forced_pattern("FB" * 250, cp=2, low=1, high=100)),
        (1000000, build_forced_pattern("FFBB" * 125, cp=2, low=1, high=100)),
        (1000000, build_forced_pattern("F" * 250 + "B" * 250, cp=2, low=1, high=100)),
        (1000000, build_forced_pattern("B" + "F" * 499, cp=2, low=1, high=100)),
        (1000000, build_forced_pattern("F" * 499 + "B", cp=2, low=1, high=100)),
        (1000000, build_forced_pattern("F" * 249 + "B" + "F" * 250, cp=2, low=1, high=100)),
    ]))

    suite.add("04_structured", "all_equal_impossible", format_cases([
        (100, [(5, 7, 7, 7, 7)] * 10),
        (119, [(5, 7, 7, 7, 7)] * 10),
        (0, [(0, 1, 1, 1, 1)] * 5),
        (5, [(1, 0, 0, 0, 0)] * 6),
    ]))

    suite.add("04_structured", "odd_even_cycles", format_cases([
        (1000000, build_forced_pattern("FB" * 50 + "F", cp=3, low=2, high=1000)),
        (1000000, build_forced_pattern("FB" * 50, cp=3, low=2, high=1000)),
        (1000000, build_forced_pattern("FFB" * 33 + "F", cp=3, low=2, high=1000)),
        (1000000, build_forced_pattern("BBF" * 33 + "BB", cp=3, low=2, high=1000)),
    ]))

    n_adv = 10000
    wrap_rows = []
    for i in range(n_adv):
        if i == 0:
            wrap_rows.append((0, 1000, 50, 0, 1000))
        elif i == n_adv - 1:
            wrap_rows.append((0, 1000, 1, 1000, 1000))
        else:
            wrap_rows.append((0, 1000, 0, 0, 1000))
    suite.add("05_adversarial", "wrap_flip_cascade", format_cases([
        (1000000, wrap_rows),
        (49, wrap_rows),
        (50, wrap_rows),
        (51, wrap_rows),
    ]))

    twist_rows = []
    for i in range(5000):
        if i == 0:
            twist_rows.append((0, 10, 1, 20, 20))
        elif i == 4999:
            twist_rows.append((0, 5, 500, 500, 5))
        else:
            twist_rows.append((0, 0, 100, 100, 0))
    suite.add("05_adversarial", "start_b_beats_start_f", format_cases([
        (1000000, twist_rows),
        (1000000, [(0, 0, 1, 1, 100), (0, 100, 1, 1, 0), (0, 2, 100, 100, 1)]),
    ]))

    closing_rows = [(0, 1000, 100, 0, 1000)]
    for _ in range(998):
        closing_rows.append((0, 1000, 0, 0, 1000))
    closing_rows.append((0, 1000, 0, 1000000, 1000))
    suite.add("05_adversarial", "closing_edge_dominates", format_cases([
        (1000000, closing_rows),
        (99, closing_rows),
        (100, closing_rows),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            if idx < 10:
                n = rng.randint(1, 10)
                cases.append(make_unique_random_case(rng, n, max_cp=50, max_edge=50))
            elif idx < 22:
                n = rng.randint(11, 80)
                cases.append(make_unique_random_case(rng, n, max_cp=500, max_edge=500))
            else:
                n = rng.randint(81, 200)
                cases.append(make_unique_random_case(rng, n, max_cp=100000, max_edge=100000))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=26)

    def make_exhaustive():
        cases_n1 = []
        for cbb in (0, 1):
            for cbe in (0, 1):
                for ceb in (0, 1):
                    for cee in (0, 1):
                        if ceb != cbe:
                            cases_n1.append((1, [(0, cbb, cbe, ceb, cee)]))
                            cases_n1.append((0, [(0, cbb, cbe, ceb, cee)]))
        yield "n1_all_binary", format_cases(cases_n1)

        cases_n2 = []
        rng = random.Random(12345)
        for pat in ("FF", "FB", "BF", "BB"):
            for cp in (0, 1, 2):
                rows = build_forced_pattern(pat, cp=cp, low=0, high=3)
                _, best, _ = solve_case_oracle(10**9, rows)
                cases_n2.append((best, rows))
                if best > 0:
                    cases_n2.append((best - 1, rows))
        for _ in range(32):
            cases_n2.append(make_unique_random_case(rng, 2, max_cp=5, max_edge=5))
        yield "n2_all_patterns", format_cases(cases_n2)

        cases_n3 = []
        for mask in range(8):
            pat = "".join("F" if ((mask >> i) & 1) == 0 else "B" for i in range(3))
            rows = build_forced_pattern(pat, cp=1, low=0, high=4)
            _, best, _ = solve_case_oracle(10**9, rows)
            cases_n3.append((best, rows))
            cases_n3.append((best - 1, rows))
        yield "n3_all_masks", format_cases(cases_n3)

        cases_n4 = []
        for mask in range(16):
            pat = "".join("F" if ((mask >> i) & 1) == 0 else "B" for i in range(4))
            rows = build_forced_pattern(pat, cp=0, low=1, high=5)
            _, best, _ = solve_case_oracle(10**9, rows)
            cases_n4.append((best, rows))
        yield "n4_all_masks", format_cases(cases_n4)

    suite.exhaustive_cases(make_exhaustive)

    max_rows = [(1000000, 1000000, 1000000, 1000000, 1000000) for _ in range(100000)]
    suite.add("08_max_input", "n100k_all_max", format_cases([(1000000, max_rows)]))

    max_out_pat = "FBFBFFBBF" * 11111 + "F"
    max_out_cases = [
        (1000000, build_forced_pattern(max_out_pat, cp=1, low=0, high=100000)),
        (1000000, build_forced_pattern("BF" * 50000, cp=2, low=1, high=100000)),
        (1000000, build_forced_pattern("F" * 50000 + "B" * 50000, cp=0, low=0, high=100000)),
    ]
    suite.add("09_max_output", "c3_n100k_feasible", format_cases(max_out_cases))

    fmt_text = (
        "\n\n  3  \n\n"
        "   2\t100   \n"
        "4   7\t8  2   3\n"
        "  1 4   6 1\t2  \n\n"
        "2  20\n"
        "4 2 3 7 8\n"
        "1 1 2 4 6\n\n"
        "   3\t\t5\n"
        "1 2 2 2 1\n"
        "1 1 2 2 2\n"
        "1 2 2 1 2\n\n"
    )
    suite.add("10_format", "whitespace_tabs_blanks", fmt_text)

    state_cases = [
        (1000000, build_forced_pattern("F" * 5000, cp=1, low=0, high=500)),
        (100, [(10, 5, 5, 1, 5)]),
        (5, [(10, 5, 5, 1, 5)]),
        (1000000, build_forced_pattern("B" * 2000, cp=2, low=0, high=500)),
        (100, [(10, 5, 1, 5, 5)]),
        (0, [(0, 1, 1, 0, 1)]),
        (0, [(0, 1, 1, 1, 1)]),
    ]
    rng_state = random.Random(99991)
    for idx in range(93):
        n = 1 if idx % 3 == 0 else rng_state.randint(2, 50)
        state_cases.append(make_unique_random_case(rng_state, n, max_cp=100, max_edge=100))
    suite.add("11_state", "c100_mixed_sizes", format_cases(state_cases))

    suite.add("12_numeric", "int64_overflow", format_cases([
        (1000000, [(1000000, 1000000, 1000000, 0, 1000000)] * 4295),
        (1000000, [(1000000, 0, 1000000, 1000000, 0)] * 5000),
        (1000000, [(0, 1000000, 1000000, 1000000, 1000000)] * 5000),
        (1000000, [(1000000, 999999, 1000000, 0, 1000000)] * 10000),
        (1000000, [(0, 1000000, 0, 1000000, 1000000), (0, 0, 1000000, 1000000, 1000000)]),
    ]))

    suite.add("12_numeric", "exact_32bit_wrap", format_cases([
        (1000000, [(1000000, 0, 0, 0, 0)] * 4294 + [(967296, 0, 0, 0, 0)]),
        (1000000, [(0, 1000000, 1000000, 1000000, 1000000)] * 4294 + [(0, 967296, 967296, 967296, 967296)]),
    ]))

    suite.add("12_numeric", "large_transition_sum_only", format_cases([
        (1000000, [(0, 1000000, 1000000, 1000000, 1000000)] * 10000),
        (1000000, [(1000000, 0, 0, 0, 0)] * 10000),
    ]))

    rng_long = random.Random(314159)
    long_cases = []
    for idx in range(100):
        pat = "".join("F" if rng_long.randint(0, 1) == 0 else "B" for _ in range(1000))
        rows = build_forced_pattern(pat, cp=1, low=0, high=5000)
        budget = 1000 if idx % 2 == 0 else 999
        long_cases.append((budget, rows))
    suite.add("13_long_run", "c100_n1000", format_cases(long_cases))

    ext_rows = []
    for i in range(100000):
        if i % 2 == 0:
            ext_rows.append((9, 1000000, 1000000, 1000000, 1))
        else:
            ext_rows.append((9, 1, 1000000, 1000000, 1000000))
    suite.add("14_extreme", "n100k_exact_budget_extreme_edges", format_cases([
        (1000000, ext_rows),
        (999999, ext_rows),
    ]))

    env_text = (
        "0003\r\n"
        "0002\t0100\r\n"
        "0004 0007 0008 0002 0003  \r\n"
        "0001 0004 0006 0001 0002\r\n"
        "2 20\r\n"
        "4 2 3 7 8\r\n"
        "1 1 2 4 6\r\n"
        "3 5\r\n"
        "1 2 2 2 1\r\n"
        "1 1 2 2 2\r\n"
        "1 2 2 1 2"
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", env_text, expected=oracle(SAMPLE_INPUT), raw=True)

    rec_rows = []
    for i in range(100000):
        if i == 0:
            rec_rows.append((0, 1000000, 1, 0, 1000000))
        elif i == 99999:
            rec_rows.append((0, 1000000, 0, 1000000, 1000000))
        else:
            rec_rows.append((0, 1000000, 0, 0, 1000000))
    suite.add("16_recursion", "n100k_full_chain_backtrack", format_cases([(1000000, rec_rows)]))

    mem_rows_a = build_forced_pattern("FB" * 50000, cp=5, low=0, high=999999)
    mem_rows_b = build_forced_pattern("B" * 100000, cp=5, low=0, high=999999)
    suite.add("17_memory", "c2_n100k_reuse", format_cases([
        (1000000, mem_rows_a),
        (1000000, mem_rows_b),
    ]))

    suite.skip(
        "18_precision",
        "All costs, lengths, and vacation time limits are exact non-negative integers with no division, floating-point, or rounding operations in the problem statement.",
    )
    suite.skip(
        "19_collision",
        "Tracks are indexed sequentially from 0 to N-1 with no keys, strings, or hash tables required by the problem statement.",
    )

    greedy_trap_1 = [
        (0, 100, 100, 1, 2),
        (0, 100, 100, 100, 0),
        (0, 0, 100, 100, 100),
    ]
    greedy_trap_2 = [
        (0, 10, 10, 0, 100),
        (0, 100, 0, 0, 100),
        (0, 100, 100, 100, 0),
    ]
    greedy_trap_3 = [
        (0, 1, 50, 0, 50),
        (0, 50, 50, 0, 50),
        (0, 50, 50, 0, 50),
        (0, 1000, 1000, 1000, 0),
    ]
    greedy_trap_4 = [
        (0, 50, 1, 0, 50),
        (0, 0, 50, 50, 0),
        (0, 50, 0, 0, 50),
        (0, 1000, 1000, 1000, 0),
    ]
    suite.add("20_heuristic_trap", "greedy_and_open_path_traps", format_cases([
        (1000, greedy_trap_1),
        (1000, greedy_trap_2),
        (1000, greedy_trap_3),
        (1000, greedy_trap_4),
    ]))

    suite.add("20_heuristic_trap", "long_trap_against_start_f", format_cases([
        (1000000, [(0, 1000, 1, 0, 1000)] + [(0, 1000, 0, 0, 1000)] * 498 + [(0, 1000, 0, 500, 1000)]),
        (1000000, [(0, 1, 1000, 1000, 0)] + [(0, 1000, 0, 0, 1000)] * 498 + [(0, 0, 1000, 500, 1000)]),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
