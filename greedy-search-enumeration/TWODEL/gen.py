#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parent.parent / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

MAX_N = 100_000
MAX_COORD = 100_000_000
MAX_INPUT_BYTES = len(f"{MAX_N}\n") + MAX_N * len(f"-{MAX_COORD}\n")
MAX_OUTPUT_BYTES = len("6666700000000\n")


def parse_tokens(text):
    tokens = text.split()
    n = int(tokens[0])
    assert 1 <= n <= MAX_N
    assert len(tokens) == n + 1
    xs = [int(tok) for tok in tokens[1:]]
    for x in xs:
        assert -MAX_COORD <= x <= MAX_COORD
    return xs


def brute_oracle(xs):
    n = len(xs)
    memo = {}

    def rec(i, a, b):
        if i == n:
            return 0
        key = (i, a, b) if a <= b else (i, b, a)
        if key in memo:
            return memo[key]
        x = xs[i]
        c1 = abs(x - a) + rec(i + 1, x, b)
        c2 = abs(x - b) + rec(i + 1, a, x)
        res = c1 if c1 < c2 else c2
        memo[key] = res
        return res

    return rec(0, 0, 0)


def dict_dp_oracle(xs):
    dp = {0: 0}
    prev = 0
    for x in xs:
        if x == prev:
            continue
        step = abs(x - prev)
        best_switch = min(c + abs(x - p) for p, c in dp.items())
        ndp = {p: c + step for p, c in dp.items()}
        if prev not in ndp or best_switch < ndp[prev]:
            ndp[prev] = best_switch
        dp = ndp
        prev = x
    return min(dp.values())


def segtree_oracle(xs):
    filtered = []
    prev = 0
    for x in xs:
        if x != prev:
            filtered.append(x)
            prev = x
    if not filtered:
        return 0
    coords = sorted(set(filtered) | {0})
    m = len(coords)
    rank = {v: i for i, v in enumerate(coords)}
    size = 1
    while size < m:
        size <<= 1
    inf = 10**18
    tree_l = [inf] * (2 * size)
    tree_r = [inf] * (2 * size)

    def update(tree, idx, val):
        pos = idx + size
        if val >= tree[pos]:
            return
        tree[pos] = val
        pos >>= 1
        while pos:
            lval = tree[pos << 1]
            rval = tree[(pos << 1) | 1]
            nv = lval if lval < rval else rval
            if nv >= tree[pos]:
                break
            tree[pos] = nv
            pos >>= 1

    def query(tree, left, right):
        res = inf
        lpos = left + size
        rpos = right + size
        while lpos <= rpos:
            if lpos & 1:
                v = tree[lpos]
                if v < res:
                    res = v
                lpos += 1
            if not (rpos & 1):
                v = tree[rpos]
                if v < res:
                    res = v
                rpos -= 1
            lpos >>= 1
            rpos >>= 1
        return res

    prev_pos = 0
    prev_idx = rank[0]
    update(tree_l, prev_idx, 0)
    update(tree_r, prev_idx, 0)
    base = 0
    min_g = 0

    for cur_pos in filtered:
        cur_idx = rank[cur_pos]
        step = abs(cur_pos - prev_pos)
        best_l = query(tree_l, 0, cur_idx) + cur_pos
        best_r = query(tree_r, cur_idx, m - 1) - cur_pos
        best = best_l if best_l < best_r else best_r
        cand = best - step
        if cand < min_g:
            min_g = cand
        update(tree_l, prev_idx, cand - prev_pos)
        update(tree_r, prev_idx, cand + prev_pos)
        base += step
        prev_pos = cur_pos
        prev_idx = cur_idx

    return min_g + base


def greedy_nearest(xs):
    a = 0
    b = 0
    cost = 0
    for x in xs:
        da = abs(x - a)
        db = abs(x - b)
        if da <= db:
            cost += da
            a = x
        else:
            cost += db
            b = x
    return cost


def greedy_by_sign(xs):
    a = 0
    b = 0
    cost = 0
    for x in xs:
        if x >= 0:
            cost += abs(x - a)
            a = x
        else:
            cost += abs(x - b)
            b = x
    return cost


def oracle(text):
    xs = parse_tokens(text)
    if len(xs) <= 12:
        ans = dict_dp_oracle(xs)
        assert brute_oracle(xs) == ans
        assert segtree_oracle(xs) == ans
        return str(ans)
    distinct = len(set(xs))
    if distinct <= 8:
        ans = dict_dp_oracle(xs)
        if len(xs) <= 2000:
            assert segtree_oracle(xs) == ans
        return str(ans)
    ans = segtree_oracle(xs)
    if len(xs) <= 400:
        assert dict_dp_oracle(xs) == ans
    return str(ans)


def fmt(xs):
    return f"{len(xs)}\n" + "\n".join(str(x) for x in xs) + "\n"


def make_random_block(rng, _per_seed):
    mode = rng.randrange(5)
    if mode == 0:
        n = rng.randint(1, 12)
        lo, hi = -10, 10
        xs = [rng.randint(lo, hi) for _ in range(n)]
    elif mode == 1:
        n = rng.randint(5, 80)
        lo, hi = -50, 50
        xs = [rng.randint(lo, hi) for _ in range(n)]
    elif mode == 2:
        n = rng.randint(10, 200)
        pool = [rng.randint(-MAX_COORD, MAX_COORD) for _ in range(rng.randint(2, 6))]
        xs = [rng.choice(pool) for _ in range(n)]
    elif mode == 3:
        n = rng.randint(10, 300)
        xs = [rng.randint(-MAX_COORD, MAX_COORD) for _ in range(n)]
    else:
        n = rng.randint(10, 120)
        cur = rng.randint(-1000, 1000)
        xs = []
        for _ in range(n):
            if rng.random() < 0.25:
                xs.append(cur)
            else:
                cur = max(-MAX_COORD, min(MAX_COORD, cur + rng.randint(-5000, 5000)))
                xs.append(cur)
    return fmt(xs)


def make_exhaustive():
    vals = (-1, 0, 1)
    cases = []
    idx = 0
    for a in vals:
        for b in vals:
            for c in vals:
                cases.append((f"len3_{idx:02d}", fmt([a, b, c])))
                idx += 1
    return cases


def verify_small_exhaustive():
    vals = (-2, -1, 0, 1, 2)
    for a in vals:
        for b in vals:
            for c in vals:
                for d in vals:
                    xs = [a, b, c, d]
                    assert brute_oracle(xs) == dict_dp_oracle(xs) == segtree_oracle(xs)


def verify_greedy_traps():
    t1 = [11, 6, 2, 11]
    assert oracle(fmt(t1)) == "21"
    assert greedy_nearest(t1) == 23
    t2 = [10, 1, -1, 100]
    assert oracle(fmt(t2)) == "103"
    assert greedy_by_sign(t2) == 119


def main():
    verify_small_exhaustive()
    verify_greedy_traps()

    suite = Suite(
        "TWODEL",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("5\n1\n-1\n2\n-2\n3\n")

    suite.add("02_tiny", "n1_zero", fmt([0]))
    suite.add("02_tiny", "n1_pos", fmt([1]))
    suite.add("02_tiny", "n1_neg", fmt([-1]))
    suite.add("02_tiny", "n1_max", fmt([MAX_COORD]))
    suite.add("02_tiny", "n1_min", fmt([-MAX_COORD]))
    suite.add("02_tiny", "n2_same_pos", fmt([5, 5]))
    suite.add("02_tiny", "n2_same_neg", fmt([-5, -5]))
    suite.add("02_tiny", "n2_opp", fmt([-5, 5]))
    suite.add("02_tiny", "n2_zero_pos", fmt([0, 7]))
    suite.add("02_tiny", "n2_neg_zero", fmt([-7, 0]))

    suite.add("03_boundary", "all_zeros_max_n", fmt([0] * MAX_N))
    suite.add("03_boundary", "all_pos_max_n", fmt([MAX_COORD] * MAX_N))
    suite.add("03_boundary", "all_neg_max_n", fmt([-MAX_COORD] * MAX_N))
    suite.add("03_boundary", "alt_extremes_max_n", fmt([MAX_COORD if i % 2 == 0 else -MAX_COORD for i in range(MAX_N)]))
    suite.add("03_boundary", "off_by_one_zero", fmt([-1, 0, 1, -1, 0, 1, 0, -1, 1]))
    suite.add("03_boundary", "near_coord_limits", fmt([MAX_COORD - 1, MAX_COORD, -(MAX_COORD - 1), -MAX_COORD, MAX_COORD]))
    suite.add("03_boundary", "single_switch_max_n", fmt([-MAX_COORD] * (MAX_N // 2) + [MAX_COORD] * (MAX_N // 2)))

    suite.add("04_structured", "sorted_inc", fmt(list(range(1, 1001))))
    suite.add("04_structured", "sorted_dec", fmt(list(range(1000, 0, -1))))
    suite.add("04_structured", "sorted_cross_zero", fmt(list(range(-500, 501))))
    suite.add("04_structured", "all_equal_nonzero", fmt([42] * 500))
    suite.add("04_structured", "duplicate_blocks", fmt([x for x in (-100, 50, -25, 200, 0, -100, 50) for _ in range(40)]))
    suite.add("04_structured", "alt_expanding", fmt([((i // 2) + 1) * (1 if i % 2 == 0 else -1) for i in range(1000)]))
    suite.add("04_structured", "sawtooth", fmt([(i % 50) * 10 - 250 for i in range(1000)]))

    suite.add("05_adversarial", "cyc3_drift_max_n", fmt([(-MAX_COORD + i) if i % 3 == 0 else ((MAX_COORD - i) if i % 3 == 1 else (i - 50000)) for i in range(MAX_N)]))
    suite.add("05_adversarial", "alt_far_distinct_max_n", fmt([(-MAX_COORD + i) if i % 2 == 0 else (MAX_COORD - i) for i in range(MAX_N)]))
    suite.add("05_adversarial", "nested_intervals", fmt([((MAX_COORD - i * 100) if i % 2 == 0 else (-MAX_COORD + i * 100)) for i in range(2000)]))
    suite.add("05_adversarial", "radix_boundaries", fmt([(-MAX_COORD + ((i * 16384) % (2 * MAX_COORD))) for i in range(5000)]))
    suite.add("05_adversarial", "frequent_switch_outliers", fmt([(-1000000 if i % 5 == 0 else (1000000 if i % 5 == 1 else (-1000000 + i))) for i in range(4000)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)
    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "neg_all_plus_one_pos", fmt([-MAX_COORD] * (MAX_N - 1) + [MAX_COORD]))
    suite.add("08_max_input", "neg_cluster_distinct", fmt([-MAX_COORD + i for i in range(MAX_N)]))
    suite.add("08_max_input", "neg_pos_stride_max_len", fmt([(-MAX_COORD + i) if i % 2 == 0 else -(10000000 + i) for i in range(MAX_N)]))

    suite.add("09_max_output", "cyc3_0_neg_pos", fmt([[0, -MAX_COORD, MAX_COORD][i % 3] for i in range(MAX_N)]))
    suite.add("09_max_output", "cyc3_neg_0_pos", fmt([[-MAX_COORD, 0, MAX_COORD][i % 3] for i in range(MAX_N)]))
    suite.add("09_max_output", "cyc3_shift1", fmt([[-MAX_COORD, -1, MAX_COORD][i % 3] for i in range(MAX_N)]))

    suite.add("10_format", "blank_lines", "5\n\n1\n\n-1\n\n2\n\n-2\n\n3\n\n", raw=True, expected="5\n")
    suite.add("10_format", "leading_trailing_spaces", "  5  \n   1 \n  -1   \n 2\n-2  \n  3\n", raw=True, expected="5\n")
    suite.add("10_format", "single_line_tokens", "5 1 -1 2 -2 3\n", raw=True, expected="5\n")
    suite.add("10_format", "mixed_layout", "4\n10 1\n\n-1\n   100\n", raw=True, expected="103\n")

    suite.add("11_state", "revisit_zero_many", fmt([0, 10, 0, -10, 0, 20, -20, 0, 5, 0, -5, 0]))
    suite.add("11_state", "revisit_same_coords", fmt([100, -100, 50, -50, 100, -100, 50, -50, 0, 100, -100]))
    suite.add("11_state", "zero_runs_interleaved", fmt([0, 0, 0, 1000, 1000, 0, 0, -1000, -1000, 500, 500, 0]))

    suite.add("12_numeric", "gt_uint32", fmt([[0, -MAX_COORD, MAX_COORD][i % 3] for i in range(100)]))
    suite.add("12_numeric", "gt_int32_small", fmt([[0, -MAX_COORD, MAX_COORD][i % 3] for i in range(40)]))
    suite.add("12_numeric", "powers_of_two", fmt([-(1 << k) if k % 2 else (1 << k) for k in range(27)]))
    suite.add("12_numeric", "neg_offset_deep", fmt([[0, -MAX_COORD, MAX_COORD][i % 3] for i in range(99999)]))
    suite.add("12_numeric", "exact_bounds_pair_mix", fmt([MAX_COORD, -MAX_COORD, 0, MAX_COORD - 1, -MAX_COORD + 1, 1, -1, 0]))

    suite.add("13_long_run", "cyc5_max_n", fmt([[-MAX_COORD, -50_000_000, 0, 50_000_000, MAX_COORD][i % 5] for i in range(MAX_N)]))
    suite.add("13_long_run", "bounce4_max_n", fmt([[-MAX_COORD, 0, MAX_COORD, 0][i % 4] for i in range(MAX_N)]))

    suite.add("14_extreme", "all_max_distinct_huge_out", fmt([(-MAX_COORD + (i // 3)) if i % 3 == 0 else ((MAX_COORD - (i // 3)) if i % 3 == 1 else ((i // 3) - 16666)) for i in range(MAX_N)]))

    suite.add("15_envelope", "crlf_lines", "5\r\n1\r\n-1\r\n2\r\n-2\r\n3\r\n", raw=True, expected="5\n")
    suite.add("15_envelope", "leading_zeros_plus", "00005\n+0001\n-0001\n00002\n-0002\n+0003\n", raw=True, expected="5\n")
    suite.add("15_envelope", "tabs_no_trailing_nl", "5\t1\t-1\t2\t-2\t3", raw=True, expected="5\n")
    suite.add("15_envelope", "negative_zero", "3\n-000\n+000\n-100000000\n", raw=True, expected="100000000\n")

    suite.skip("16_recursion", "TWODEL input is a flat sequence of house addresses on a straight street with no tree or graph structure, and the solution is fully iterative.")

    mem_xs = [(-MAX_COORD + ((i * 1999) % (2 * MAX_COORD + 1))) for i in range(MAX_N)]
    suite.add("17_memory", "distinct_full_span", fmt(mem_xs))

    suite.skip("18_precision", "TWODEL addresses and minimum travel distances are exact integers inside signed 64-bit arithmetic with no division or floating-point rounding.")

    col_xs = [((i & 7) << 14) - (1 << 17) + ((i >> 3) << 17) for i in range(10000)]
    col_xs = [max(-MAX_COORD, min(MAX_COORD, x)) for x in col_xs]
    suite.add("19_collision", "radix_low14_collision", fmt(col_xs))
    col_xs2 = [((i % 200) * 16384 - 1638400) for i in range(4000)]
    suite.add("19_collision", "radix_exact_stride", fmt(col_xs2))

    suite.add("20_heuristic_trap", "nearest_greedy_trap", fmt([11, 6, 2, 11]))
    suite.add("20_heuristic_trap", "sign_split_trap", fmt([10, 1, -1, 100]))
    suite.add("20_heuristic_trap", "scaled_nearest_trap", fmt([11000000, 6000000, 2000000, 11000000, -11000000, -6000000, -2000000, -11000000]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
