#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_COUNT = 10**16
MAX_TYPE = 100
MAX_NM = 100
MAX_T = 100
MAX_INPUT_BYTES = 4 + MAX_T * (8 + 2 * (MAX_NM * 22))
MAX_OUTPUT_BYTES = sum(len(f"Case #{i}: {10**18}\n") for i in range(1, MAX_T + 1))

SAMPLE = """4
3 3
10 1 20 2 25 3
10 2 30 3 20 1
3 5
10 1 6 2 10 1
5 1 3 2 10 1 3 2 5 1
3 5
10 1 6 2 10 1
5 1 6 2 10 1 6 2 5 1
1 1
5000000 10
5000000 100
"""


def solve_expanded_lcs(a_runs, b_runs):
    seq_a = []
    for cnt, ty in a_runs:
        seq_a.extend([ty] * cnt)
    seq_b = []
    for cnt, ty in b_runs:
        seq_b.extend([ty] * cnt)
    m = len(seq_b)
    dp = [0] * (m + 1)
    for x in seq_a:
        prev = 0
        for j, y in enumerate(seq_b, 1):
            cur = dp[j]
            if x == y:
                cand = prev + 1
            else:
                cand = cur if cur >= dp[j - 1] else dp[j - 1]
            dp[j] = cand
            prev = cur
    return dp[m]


def solve_memo_independent(a_runs, b_runs):
    n = len(a_runs)
    m = len(b_runs)
    memo = {}

    def go(i, ra, j, rb):
        if i == n or j == m:
            return 0
        key = (i, ra, j, rb)
        if key in memo:
            return memo[key]
        if a_runs[i][1] == b_runs[j][1]:
            if ra == rb:
                ans = ra + go(
                    i + 1, a_runs[i + 1][0] if i + 1 < n else 0,
                    j + 1, b_runs[j + 1][0] if j + 1 < m else 0,
                )
            elif ra < rb:
                ans = ra + go(
                    i + 1, a_runs[i + 1][0] if i + 1 < n else 0,
                    j, rb - ra,
                )
            else:
                ans = rb + go(
                    i, ra - rb,
                    j + 1, b_runs[j + 1][0] if j + 1 < m else 0,
                )
        else:
            c1 = go(
                i + 1, a_runs[i + 1][0] if i + 1 < n else 0,
                j, rb,
            )
            c2 = go(
                i, ra,
                j + 1, b_runs[j + 1][0] if j + 1 < m else 0,
            )
            ans = c1 if c1 >= c2 else c2
        memo[key] = ans
        return ans

    return go(0, a_runs[0][0], 0, b_runs[0][0])


def solve_case(a_runs, b_runs):
    if len(a_runs) <= 12 and len(b_runs) <= 12:
        ans = solve_memo_independent(a_runs, b_runs)
        if sum(c for c, _ in a_runs) <= 30 and sum(c for c, _ in b_runs) <= 30:
            lcs = solve_expanded_lcs(a_runs, b_runs)
            assert ans == lcs, f"memo={ans} != lcs={lcs}"
        return ans

    def merge(runs):
        out = []
        for cnt, ty in runs:
            if out and out[-1][1] == ty:
                out[-1][0] += cnt
            else:
                out.append([cnt, ty])
        return out

    a = merge(a_runs)
    b = merge(b_runs)
    n, m = len(a), len(b)
    pos_a = {}
    pref_a = {}
    occ_a = [0] * n
    for i, (cnt, ty) in enumerate(a):
        lst = pos_a.setdefault(ty, [])
        pl = pref_a.setdefault(ty, [0])
        occ_a[i] = len(lst)
        lst.append(i)
        pl.append(pl[-1] + cnt)
    pos_b = {}
    pref_b = {}
    occ_b = [0] * m
    for j, (cnt, ty) in enumerate(b):
        lst = pos_b.setdefault(ty, [])
        pl = pref_b.setdefault(ty, [0])
        occ_b[j] = len(lst)
        lst.append(j)
        pl.append(pl[-1] + cnt)

    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        ty = a[i][1]
        ia = occ_a[i]
        row = dp[i]
        row_next = dp[i + 1]
        if ty not in pos_b:
            for j in range(m - 1, -1, -1):
                v1 = row_next[j]
                v2 = row[j + 1]
                row[j] = v1 if v1 >= v2 else v2
            continue
        pa = pref_a[ty]
        psa = pos_a[ty]
        pb = pref_b[ty]
        psb = pos_b[ty]
        na = len(psa)
        nb = len(psb)
        base_a = pa[ia]
        for j in range(m - 1, -1, -1):
            v1 = row_next[j]
            v2 = row[j + 1]
            best = v1 if v1 >= v2 else v2
            if b[j][1] == ty:
                xa = ia
                xb = occ_b[j]
                base_b = pb[xb]
                while xa < na and xb < nb:
                    sa = pa[xa + 1] - base_a
                    sb = pb[xb + 1] - base_b
                    if sa < sb:
                        cand = sa + dp[psa[xa] + 1][psb[xb] + 1]
                        if cand > best:
                            best = cand
                        xa += 1
                    elif sb < sa:
                        cand = sb + dp[psa[xa] + 1][psb[xb] + 1]
                        if cand > best:
                            best = cand
                        xb += 1
                    else:
                        cand = sa + dp[psa[xa] + 1][psb[xb] + 1]
                        if cand > best:
                            best = cand
                        break
            row[j] = best
    return dp[0][0]


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    it = iter(tokens)
    t_count = int(next(it))
    assert 1 <= t_count <= MAX_T
    lines = []
    for tc in range(1, t_count + 1):
        n = int(next(it))
        m = int(next(it))
        assert 1 <= n <= MAX_NM and 1 <= m <= MAX_NM
        a_runs = []
        for _ in range(n):
            cnt = int(next(it))
            ty = int(next(it))
            assert 1 <= cnt <= MAX_COUNT and 1 <= ty <= MAX_TYPE
            a_runs.append((cnt, ty))
        b_runs = []
        for _ in range(m):
            cnt = int(next(it))
            ty = int(next(it))
            assert 1 <= cnt <= MAX_COUNT and 1 <= ty <= MAX_TYPE
            b_runs.append((cnt, ty))
        ans = solve_case(a_runs, b_runs)
        lines.append(f"Case #{tc}: {ans}")
    assert next(it, None) is None
    return "\n".join(lines) + "\n"


def fmt_case(a_runs, b_runs):
    la = " ".join(f"{c} {t}" for c, t in a_runs)
    lb = " ".join(f"{c} {t}" for c, t in b_runs)
    return f"{len(a_runs)} {len(b_runs)}\n{la}\n{lb}"


def fmt_block(cases):
    return f"{len(cases)}\n" + "\n".join(fmt_case(a, b) for a, b in cases) + "\n"


def alt_runs(length, t1, t2, fn):
    return [(fn(i), t1 if i % 2 == 0 else t2) for i in range(length)]


def check_cross_oracle():
    import random
    rng = random.Random(123456)
    for _ in range(25):
        n = rng.randint(1, 7)
        m = rng.randint(1, 7)
        k = rng.choice([2, 3])
        a = [(rng.randint(1, 4), rng.randint(1, k)) for _ in range(n)]
        b = [(rng.randint(1, 4), rng.randint(1, k)) for _ in range(m)]
        got_memo = solve_memo_independent(a, b)
        got_lcs = solve_expanded_lcs(a, b)
        a_fake = a + [(1, 100)] * (13 - len(a))
        b_fake = b + [(1, 99)] * (13 - len(b))
        got_dp = solve_case(a_fake, b_fake)
        assert got_memo == got_lcs == got_dp


def main():
    check_cross_oracle()
    suite = Suite(
        "GCJ121CC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.skip(
        "16_recursion",
        "N and M are at most 100 and the DP runs iteratively with fixed-size loops, so there is no recursion depth risk.",
    )
    suite.skip(
        "17_memory",
        "N, M, and types are all at most 100 with a 1536 MB limit, so static arrays use well under 1 MB.",
    )
    suite.skip(
        "19_collision",
        "Types are integers in 1..100 indexed directly in fixed arrays with no hashing or key bucketing.",
    )

    suite.sample(SAMPLE)
    assert oracle(SAMPLE) == (
        "Case #1: 35\n"
        "Case #2: 20\n"
        "Case #3: 21\n"
        "Case #4: 0\n"
    )

    suite.add("02_tiny", "single_equal", fmt_block([([(5, 1)], [(5, 1)])]))
    suite.add("02_tiny", "single_diff", fmt_block([([(5, 1)], [(5, 2)])]))
    suite.add(
        "02_tiny",
        "single_partial",
        fmt_block([([(1, 1)], [(7, 1)]), ([(9, 2)], [(2, 2)])]),
    )
    suite.add(
        "02_tiny",
        "one_by_two_and_two_by_one",
        fmt_block([
            ([(10, 1)], [(3, 2), (4, 1)]),
            ([(3, 2), (4, 1)], [(10, 1)]),
            ([(1, 1)], [(1, 1), (1, 1)]),
        ]),
    )

    suite.add(
        "03_boundary",
        "min_max_values",
        fmt_block([
            ([(1, 1)], [(1, 1)]),
            ([(MAX_COUNT, 100)], [(MAX_COUNT, 100)]),
            ([(MAX_COUNT - 1, 1)], [(MAX_COUNT, 1)]),
            ([(MAX_COUNT, 100)], [(MAX_COUNT - 1, 100)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "one_vs_hundred_runs",
        fmt_block([
            ([(MAX_COUNT, 1)], [(10**14, 1) if i % 2 == 0 else (1, 2) for i in range(MAX_NM)]),
            ([(10**14, 1) if i % 2 == 0 else (1, 2) for i in range(MAX_NM)], [(MAX_COUNT, 1)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "off_by_one_types",
        fmt_block([
            ([(5, 1), (5, 99)], [(5, 2), (5, 100)]),
            ([(5, 1), (5, 100)], [(5, 100), (5, 1)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "hundred_singleton_runs",
        fmt_block([
            ([(1, i + 1) for i in range(MAX_NM)], [(1, i + 1) for i in range(MAX_NM)]),
            ([(1, i + 1) for i in range(MAX_NM)], [(1, MAX_NM - i) for i in range(MAX_NM)]),
        ]),
    )

    suite.add(
        "04_structured",
        "all_same_type_merges",
        fmt_block([
            ([(i + 1, 7) for i in range(MAX_NM)], [(100 - i, 7) for i in range(MAX_NM)]),
            ([(10**14, 42)] * MAX_NM, [(10**14, 42)] * MAX_NM),
        ]),
    )
    suite.add(
        "04_structured",
        "strictly_inc_dec",
        fmt_block([
            ([(i + 1, i + 1) for i in range(50)], [(i + 1, i + 1) for i in range(50)]),
            ([(i + 1, i + 1) for i in range(50)], [(50 - i, 50 - i) for i in range(50)]),
        ]),
    )
    suite.add(
        "04_structured",
        "alternating_equal",
        fmt_block([
            (alt_runs(MAX_NM, 1, 2, lambda i: 100), alt_runs(MAX_NM, 1, 2, lambda i: 100)),
            (alt_runs(MAX_NM, 1, 2, lambda i: 100), alt_runs(MAX_NM, 2, 1, lambda i: 100)),
        ]),
    )
    suite.add(
        "04_structured",
        "palindromes",
        fmt_block([
            ([(10, 1 + abs(i - 10) % 4) for i in range(21)],
             [(10, 1 + abs(i - 10) % 4) for i in range(21)]),
        ]),
    )
    suite.add(
        "04_structured",
        "grouped_duplicates",
        fmt_block([
            ([(i + 1, 1 + (i // 5)) for i in range(50)],
             [(50 - i, 1 + (i // 5)) for i in range(50)]),
        ]),
    )

    suite.add(
        "05_adversarial",
        "alt_coprime_counts",
        fmt_block([
            (alt_runs(MAX_NM, 99, 100, lambda i: 10**15 + i * 97 + 1),
             alt_runs(MAX_NM, 99, 100, lambda i: 10**15 + i * 101 + 3)),
            (alt_runs(MAX_NM, 99, 100, lambda i: 10**15 + i * 103 + 7),
             alt_runs(MAX_NM, 100, 99, lambda i: 10**15 + i * 107 + 11)),
        ]),
    )
    suite.add(
        "05_adversarial",
        "deep_skip_chains",
        fmt_block([
            ([(100, 1)] + [(1, 2 + (i % 3)) for i in range(20)] + [(100, 1)],
             [(10, 1) if i % 2 == 0 else (1000, 5) for i in range(21)]),
            ([(10, 1) if i % 2 == 0 else (1000, 5) for i in range(21)],
             [(100, 1)] + [(1, 2 + (i % 3)) for i in range(20)] + [(100, 1)]),
        ]),
    )
    suite.add(
        "05_adversarial",
        "exact_tie_then_more",
        fmt_block([
            ([(5, 1), (10, 2), (5, 1), (10, 2), (7, 1)],
             [(2, 1), (1, 3), (3, 1), (1, 3), (10, 2), (4, 1), (1, 3), (3, 1)]),
            ([(10, 1), (1, 2), (10, 1), (1, 2), (10, 1)],
             [(10, 1), (1, 3), (10, 1), (1, 3), (10, 1)]),
        ]),
    )
    suite.add(
        "05_adversarial",
        "three_type_cycle",
        fmt_block([
            ([(10**12 + i * 13, 1 + i % 3) for i in range(MAX_NM)],
             [(10**12 + i * 17 + 5, 1 + (i + 1) % 3) for i in range(MAX_NM)]),
        ]),
    )

    def make_random(rng, _per_seed):
        tc = rng.randint(2, 6)
        cases = []
        for _ in range(tc):
            mode = rng.randint(0, 4)
            if mode == 0:
                n = rng.randint(1, 8)
                m = rng.randint(1, 8)
                k = rng.randint(1, 3)
                max_c = 12
            elif mode == 1:
                n = rng.randint(5, 25)
                m = rng.randint(5, 25)
                k = rng.choice([2, 3, 4])
                max_c = 100
            elif mode == 2:
                n = rng.randint(10, 40)
                m = rng.randint(10, 40)
                k = rng.choice([2, 5, 15, 100])
                max_c = 10**9
            elif mode == 3:
                n = rng.randint(20, 60)
                m = rng.randint(20, 60)
                k = rng.choice([2, 3, 4])
                max_c = MAX_COUNT
            else:
                n = rng.randint(1, 12)
                m = rng.randint(1, 12)
                k = rng.randint(2, 4)
                max_c = MAX_COUNT
            a = [(rng.randint(1, max_c), rng.randint(1, k)) for _ in range(n)]
            b = [(rng.randint(1, max_c), rng.randint(1, k)) for _ in range(m)]
            cases.append((a, b))
        return fmt_block(cases)

    suite.random_cases(make_random, seeds=32, per_seed=1)

    def make_exhaustive():
        items = []
        batch_cases = []
        idx = 0
        for t1, t2 in itertools.product((1, 2), repeat=2):
            for c1, c2, d1, d2 in itertools.product((1, 2), repeat=4):
                batch_cases.append(([(c1, t1), (c2, t2)], [(d1, 1), (d2, 2)]))
                if len(batch_cases) == 16:
                    items.append((f"n2m2_b{idx}", fmt_block(batch_cases)))
                    batch_cases = []
                    idx += 1
        assert not batch_cases
        b3 = []
        for s1 in ((1, 2, 1), (1, 1, 2), (2, 1, 2)):
            for s2 in ((1, 2, 1), (2, 1, 2)):
                for c in (1, 2):
                    b3.append(([(c if k % 2 == 0 else 1, s1[k]) for k in range(3)],
                               [(1 if k % 2 == 0 else c, s2[k]) for k in range(3)]))
        items.append(("n3m3_shapes", fmt_block(b3)))
        items.append((
            "n2m3_alt",
            fmt_block([
                ([(1, 1), (2, 2)], [(1, 1), (1, 2), (1, 1)]),
                ([(2, 1), (1, 2)], [(1, 1), (1, 2), (1, 1)]),
                ([(2, 1), (2, 2)], [(1, 1), (2, 2), (1, 1)]),
                ([(3, 1), (1, 2)], [(1, 1), (2, 2), (2, 1)]),
                ([(2, 1), (2, 2)], [(1, 2), (2, 1), (1, 2)]),
                ([(1, 1), (3, 2)], [(2, 2), (1, 1), (2, 2)]),
            ]),
        ))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_case = ([(MAX_COUNT, MAX_TYPE)] * MAX_NM, [(MAX_COUNT, MAX_TYPE)] * MAX_NM)
    suite.add("08_max_input", "all_max", fmt_block([max_in_case] * MAX_T))

    max_out_case = ([(MAX_COUNT, MAX_TYPE - 1)] * MAX_NM, [(MAX_COUNT, MAX_TYPE - 1)] * MAX_NM)
    suite.add("09_max_output", "all_1e18", fmt_block([max_out_case] * MAX_T))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "2\n\n  3   3  \n  10   1   20   2   25   3 \n\n  10  2  30  3  20  1  \n\n\n1  1\n  5000000  10\n5000000  10\n\n",
    )
    suite.add(
        "10_format",
        "split_across_lines",
        "1\n3\n5\n10\n1\n6\n2\n10\n1\n5\n1\n3\n2\n10\n1\n3\n2\n5\n1\n",
    )

    state_cases = []
    for k in range(MAX_T):
        if k % 5 == 0:
            state_cases.append(([(MAX_COUNT, 100)] * MAX_NM, [(MAX_COUNT, 100)] * MAX_NM))
        elif k % 5 == 1:
            state_cases.append(([(1, 1)], [(1, 100)]))
        elif k % 5 == 2:
            state_cases.append(([(7, 50), (3, 51)], [(4, 51), (6, 50)]))
        elif k % 5 == 3:
            state_cases.append(([(i + 1, i + 1) for i in range(50)], [(i + 1, 51 + i) for i in range(50)]))
        else:
            state_cases.append(([(10, 1), (6, 2), (10, 1)], [(5, 1), (3, 2), (10, 1), (3, 2), (5, 1)]))
    suite.add("11_state", "mixed_100_cases", fmt_block(state_cases))
    suite.add(
        "11_state",
        "disjoint_then_full",
        fmt_block([
            ([(10, 1), (20, 2)], [(10, 3), (20, 4)]),
            ([(10, 1), (20, 2)], [(10, 1), (20, 2)]),
            ([(10, 3), (20, 4)], [(10, 1), (20, 2)]),
            ([(10, 3), (20, 4)], [(10, 3), (20, 4)]),
        ]),
    )

    suite.add(
        "12_numeric",
        "bit_boundaries",
        fmt_block([
            ([(2**31 - 1, 1), (1, 1)], [(2**31, 1)]),
            ([(2**32 - 1, 1), (2, 1)], [(2**32 + 1, 1)]),
            ([(2**52, 1), (2**52, 1)], [(2**53, 1)]),
            ([(2**53, 1), (1, 1)], [(2**53 + 1, 1)]),
            ([(2**53 + 1, 1), (2, 1)], [(2**53 + 3, 1)]),
            ([(MAX_COUNT, 1)] * 100, [(MAX_COUNT, 1)] * 100),
        ]),
    )
    suite.add(
        "12_numeric",
        "sum_just_under_1e18",
        fmt_block([
            ([(MAX_COUNT - i, 1) for i in range(100)],
             [(MAX_COUNT - 99 + i, 1) for i in range(100)]),
        ]),
    )

    long_cases = []
    for k in range(MAX_T):
        long_cases.append((
            alt_runs(MAX_NM, 99, 100, lambda i, k=k: 10**15 + (k + 1) * 1000 + i * 37),
            alt_runs(MAX_NM, 99, 100, lambda i, k=k: 10**15 + (k + 1) * 1003 + i * 41),
        ))
    suite.add("13_long_run", "t100_alt_worst", fmt_block(long_cases))

    extreme_cases = []
    for k in range(MAX_T):
        extreme_cases.append((
            alt_runs(MAX_NM, 99, 100, lambda i, k=k: MAX_COUNT - (k * 101 + i * 17 + 1)),
            alt_runs(MAX_NM, 99, 100, lambda i, k=k: MAX_COUNT - (k * 103 + i * 19 + 2)),
        ))
    suite.add("14_extreme", "t100_n100_m100_near_1e16", fmt_block(extreme_cases))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros",
        "2\r\n"
        "03\t05\r\n"
        "00010\t001\t00006\t002\t00010\t001\r\n"
        "00005\t001\t00003\t002\t00010\t001\t00003\t002\t00005\t001\r\n"
        "01\t01\r\n"
        "000010000000000000000\t100\r\n"
        "000010000000000000000\t100\r\n",
        expected="Case #1: 20\nCase #2: 10000000000000000\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "1\n3 3\n10 1 20 2 25 3\n10 2 30 3 20 1",
        expected="Case #1: 35\n",
        raw=True,
    )

    suite.add(
        "18_precision",
        "above_2_53_unit_diff",
        fmt_block([
            ([(2**53, 1), (1, 2), (2**53 + 1, 1)], [(2**53, 1), (1, 2), (2**53 + 1, 1)]),
            ([(2**53, 1), (2, 2), (1, 1)], [(2**53, 1), (1, 1), (2, 2)]),
            ([(MAX_COUNT - 1, 1)] * 100, [(MAX_COUNT - 2, 1)] * 100),
        ]),
    )
    suite.add(
        "18_precision",
        "exact_1_choice_large",
        fmt_block([
            ([(2**53, 1), (2**53, 2), (2**53 + 1, 1)],
             [(2**53, 1), (2**53 + 1, 2), (2**53, 1)]),
        ]),
    )

    suite.add(
        "20_heuristic_trap",
        "skip_middle_beats_take",
        fmt_block([
            ([(10, 1), (6, 2), (10, 1)], [(5, 1), (3, 2), (10, 1), (3, 2), (5, 1)]),
            ([(100, 1), (50, 2), (100, 1)], [(40, 1), (10, 2), (100, 1), (10, 2), (60, 1)]),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "take_middle_beats_skip",
        fmt_block([
            ([(10, 1), (6, 2), (10, 1)], [(5, 1), (6, 2), (10, 1), (6, 2), (5, 1)]),
            ([(100, 1), (80, 2), (100, 1)], [(40, 1), (80, 2), (100, 1), (80, 2), (60, 1)]),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "naive_no_carryover_fails",
        fmt_block([
            ([(100, 1), (1, 2), (1, 3), (1, 4)],
             [(10, 1), (1, 5), (20, 1), (1, 6), (30, 1), (1, 7), (40, 1)]),
            ([(10, 1), (1, 5), (20, 1), (1, 6), (30, 1), (1, 7), (40, 1)],
             [(100, 1), (1, 2), (1, 3), (1, 4)]),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "largest_run_greedy_fails",
        fmt_block([
            ([(10, 1), (10, 2), (10, 3), (12, 4)],
             [(12, 4), (10, 1), (10, 2), (10, 3)]),
            ([(1, 1), (2, 2), (1, 1), (2, 2), (1, 1)],
             [(2, 1), (1, 2), (2, 1), (1, 2)]),
        ]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"{report['random_seed_count']} seeds, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
