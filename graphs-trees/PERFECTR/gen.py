#!/usr/bin/env python3
from collections import defaultdict
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

COORD_LIM = 10**9
MAX_T = 1000
MAX_N = 50
MAX_INPUT_BYTES = 5 + MAX_T * (3 + MAX_N * len(f"-{COORD_LIM} -{COORD_LIM}\n"))
MAX_OUTPUT_BYTES = MAX_T * len("4000000000\n")

SAMPLE = """3
3
1 4
4 1
1 1
5
-1 -1
-2 3
-1 -3
0 0
2 3
4
1 1
1 10
1 100
1 1000
"""


def fmt_tests(tests):
    parts = [str(len(tests))]
    for pts in tests:
        parts.append(str(len(pts)))
        for x, y in pts:
            parts.append(f"{x} {y}")
    return "\n".join(parts) + "\n"


def update_top(top, val, x):
    if top[0] is None or val > top[0]:
        if top[0] is not None and x != top[1]:
            top[2] = top[0]
            top[3] = top[1]
        top[0] = val
        top[1] = x
    elif x != top[1] and (top[2] is None or val > top[2]):
        top[2] = val
        top[3] = x


def eval_diff_x_at_road(pts, road_y):
    top_pos = [None, None, None, None]
    top_neg = [None, None, None, None]
    for x, y in pts:
        dist_y = abs(y - road_y)
        update_top(top_pos, x + dist_y, x)
        update_top(top_neg, -x + dist_y, x)
    if top_pos[1] != top_neg[1]:
        return top_pos[0] + top_neg[0]
    return max(top_pos[0] + top_neg[2], top_pos[2] + top_neg[0])


def solve_case_oracle(pts):
    by_x = defaultdict(list)
    for x, y in pts:
        by_x[x].append(y)
    same_max = 0
    for ys in by_x.values():
        span = max(ys) - min(ys)
        if span > same_max:
            same_max = span
    if len(by_x) < 2:
        return same_max
    lo = min(y for _, y in pts)
    hi = max(y for _, y in pts)
    while lo < hi:
        mid = (lo + hi) // 2
        val_cur = eval_diff_x_at_road(pts, mid)
        val_nxt = eval_diff_x_at_road(pts, mid + 1)
        if val_cur == val_nxt:
            return max(same_max, val_cur)
        if val_cur < val_nxt:
            hi = mid
        else:
            lo = mid + 1
    return max(same_max, eval_diff_x_at_road(pts, lo))


def solve_case_brute(pts):
    ys = [y for _, y in pts]
    lo, hi = min(ys) - 2, max(ys) + 2
    best = None
    for road_y in range(lo, hi + 1):
        worst = 0
        for i in range(len(pts)):
            xi, yi = pts[i]
            for j in range(i + 1, len(pts)):
                xj, yj = pts[j]
                if xi == xj:
                    d = abs(yi - yj)
                else:
                    d = abs(xi - xj) + abs(yi - road_y) + abs(yj - road_y)
                if d > worst:
                    worst = d
        if best is None or worst < best:
            best = worst
    return best


def oracle(text):
    tokens = text.split()
    pos = 0
    t = int(tokens[pos])
    pos += 1
    out = []
    for _ in range(t):
        n = int(tokens[pos])
        pos += 1
        pts = []
        for _ in range(n):
            x = int(tokens[pos])
            y = int(tokens[pos + 1])
            pos += 2
            pts.append((x, y))
        out.append(str(solve_case_oracle(pts)))
    return "\n".join(out) + "\n"


def self_check():
    rng = random.Random(1234567)
    for _ in range(400):
        n = rng.randint(2, 12)
        distinct_x = rng.randint(1, min(n, 4))
        xs = [rng.randint(-8, 8) for _ in range(distinct_x)]
        pts = [(rng.choice(xs), rng.randint(-12, 12)) for _ in range(n)]
        a = solve_case_oracle(pts)
        b = solve_case_brute(pts)
        assert a == b, f"oracle mismatch on {pts}: oracle={a} brute={b}"
    sample_expected = "6\n9\n999\n"
    assert oracle(SAMPLE) == sample_expected, f"sample mismatch: {oracle(SAMPLE)!r}"


def make_random_block(rng, per_seed):
    t = rng.randint(3, 18)
    tests = []
    for _ in range(t):
        n = rng.randint(2, MAX_N)
        mode = rng.randint(0, 4)
        if mode == 0:
            lim = 5
        elif mode == 1:
            lim = 50
        elif mode == 2:
            lim = 10**4
        else:
            lim = COORD_LIM
        x_mode = rng.randint(0, 4)
        if x_mode == 0:
            xs = [rng.randint(-lim, lim)]
        elif x_mode == 1:
            xs = [rng.randint(-lim, lim) for _ in range(2)]
        elif x_mode == 2:
            xs = [rng.randint(-lim, lim) for _ in range(rng.randint(2, min(6, n)))]
        else:
            xs = None
        pts = []
        for _ in range(n):
            x = rng.randint(-lim, lim) if xs is None else rng.choice(xs)
            y = rng.randint(-lim, lim)
            pts.append((x, y))
        tests.append(pts)
    return fmt_tests(tests)


def make_residue_test(base_y, residue):
    if residue == 0:
        return [(0, base_y), (2, base_y), (0, base_y + 4), (2, base_y + 4)]
    if residue == 1:
        return [(0, base_y + 1), (1, base_y + 1), (0, base_y), (2, base_y)]
    if residue == 2:
        return [(0, base_y + 1), (1, base_y + 1), (0, base_y), (1, base_y)]
    return [(0, base_y + 2), (1, base_y + 2), (0, base_y + 1), (1, base_y), (2, base_y)]


def make_exhaustive_blocks():
    grid_pts = [(x, y) for x in (0, 1) for y in (0, 1, 2)]
    all_pairs = list(itertools.combinations_with_replacement(grid_pts, 2))
    blocks = []
    chunk = 7
    for idx in range(0, len(all_pairs), chunk):
        batch = [list(p) for p in all_pairs[idx:idx + chunk]]
        if len(batch) < 3:
            batch.extend([list(all_pairs[0])] * (3 - len(batch)))
        blocks.append((f"pairs_{idx // chunk:02d}", fmt_tests(batch)))
    triples_grid = [(0, 0), (0, 1), (1, 0), (1, 1), (1, 2)]
    all_triples = list(itertools.combinations_with_replacement(triples_grid, 3))
    for idx in range(0, len(all_triples), 12):
        batch = [list(p) for p in all_triples[idx:idx + 12]]
        if len(batch) < 3:
            batch.extend([list(all_triples[0])] * (3 - len(batch)))
        blocks.append((f"triples_{idx // 12:02d}", fmt_tests(batch)))
    return blocks


def make_max_input():
    tests = []
    for ti in range(MAX_T):
        pts = []
        for pi in range(MAX_N):
            x = -COORD_LIM + ((ti * 7 + pi * 13) % 1000)
            y = -COORD_LIM + ((ti * 17 + pi * 29) % 1000)
            pts.append((x, y))
        tests.append(pts)
    return fmt_tests(tests)


def make_max_output():
    rng = random.Random(990009)
    tests = []
    for ti in range(MAX_T):
        pts = [
            (-COORD_LIM, -COORD_LIM),
            (COORD_LIM, -COORD_LIM),
            (-COORD_LIM, COORD_LIM),
            (COORD_LIM, COORD_LIM),
        ]
        while len(pts) < MAX_N:
            pts.append((rng.randint(-COORD_LIM, COORD_LIM), rng.randint(-COORD_LIM, COORD_LIM)))
        pts[(ti % (MAX_N - 4)) + 4] = (ti - 500, (ti * 3) % 1000 - 500)
        tests.append(pts)
    return fmt_tests(tests)


def make_long_run():
    rng = random.Random(130013)
    tests = []
    for ti in range(MAX_T):
        kind = ti % 5
        if kind == 0:
            base = rng.randint(-COORD_LIM + 50, COORD_LIM - 50)
            pts = make_residue_test(base, 2)
            while len(pts) < MAX_N:
                pts.append((rng.randint(0, 1), base))
        elif kind == 1:
            sx = rng.randint(-COORD_LIM, COORD_LIM)
            pts = [(sx, rng.randint(-COORD_LIM, COORD_LIM)) for _ in range(MAX_N)]
        elif kind == 2:
            pts = [(i, COORD_LIM - (i % 3)) for i in range(MAX_N)]
            pts[0] = (0, -COORD_LIM)
        elif kind == 3:
            pts = [(rng.randint(-COORD_LIM, COORD_LIM), rng.randint(-COORD_LIM, COORD_LIM)) for _ in range(MAX_N)]
        else:
            xs = [rng.randint(-COORD_LIM, COORD_LIM), rng.randint(-COORD_LIM, COORD_LIM)]
            pts = [(xs[i & 1], rng.randint(-COORD_LIM, COORD_LIM)) for i in range(MAX_N)]
        tests.append(pts)
    return fmt_tests(tests)


def make_extreme():
    tests = []
    for ti in range(MAX_T):
        pts = [
            (-COORD_LIM, COORD_LIM),
            (COORD_LIM, COORD_LIM),
            (-COORD_LIM, -COORD_LIM),
            (COORD_LIM, -COORD_LIM),
        ]
        if ti % 2 == 0:
            pts.append((-COORD_LIM, 0))
            pts.append((COORD_LIM, 0))
        while len(pts) < MAX_N:
            sx = -COORD_LIM if len(pts) % 3 == 0 else (COORD_LIM if len(pts) % 3 == 1 else (ti % 101) - 50)
            sy = -COORD_LIM + ((ti * 31 + len(pts) * 97) % (2 * COORD_LIM + 1))
            pts.append((sx, sy))
        tests.append(pts)
    return fmt_tests(tests)


def make_memory():
    rng = random.Random(170017)
    tests = []
    for _ in range(MAX_T):
        pts = [(rng.randint(-COORD_LIM, COORD_LIM), rng.randint(-COORD_LIM, COORD_LIM)) for _ in range(MAX_N)]
        tests.append(pts)
    return fmt_tests(tests)


def build():
    self_check()
    suite = Suite(
        "PERFECTR",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "same_x_pairs", fmt_tests([
        [(0, 0), (0, 0)],
        [(5, -3), (5, 7)],
        [(-COORD_LIM, -COORD_LIM), (-COORD_LIM, COORD_LIM)],
    ]))
    suite.add("02_tiny", "diff_x_pairs", fmt_tests([
        [(0, 0), (1, 0)],
        [(-3, 4), (5, 4)],
        [(-COORD_LIM, COORD_LIM), (COORD_LIM, -COORD_LIM)],
    ]))
    suite.add("02_tiny", "all_equal_points", fmt_tests([
        [(0, 0), (0, 0), (0, 0)],
        [(42, -17), (42, -17), (42, -17), (42, -17)],
        [(COORD_LIM, -COORD_LIM)] * 5,
    ]))

    suite.add("03_boundary", "vertical_lines", fmt_tests([
        [(-COORD_LIM, -100 + i * 4) for i in range(MAX_N)],
        [(0, -COORD_LIM + i * 40000000) for i in range(MAX_N)],
        [(COORD_LIM, COORD_LIM - i) for i in range(MAX_N)],
    ]))
    suite.add("03_boundary", "horizontal_lines", fmt_tests([
        [(-COORD_LIM + i * 40000000, -COORD_LIM) for i in range(MAX_N)],
        [(-25 + i, 0) for i in range(MAX_N)],
        [(-COORD_LIM + i * 40000000, COORD_LIM) for i in range(MAX_N)],
    ]))
    suite.add("03_boundary", "two_x_columns", fmt_tests([
        [(-COORD_LIM if i < 25 else COORD_LIM, -COORD_LIM + i * 1000) for i in range(MAX_N)],
        [(0 if i % 2 == 0 else 1, COORD_LIM - i * 20000000) for i in range(MAX_N)],
        [(5 if i < 49 else 6, -500 + i * 10) for i in range(MAX_N)],
    ]))

    suite.add("04_structured", "sorted_and_reverse", fmt_tests([
        [(i, i * 2) for i in range(MAX_N)],
        [(MAX_N - i, i * 2 - 40) for i in range(MAX_N)],
        [(i // 2, (i * 7) % 30 - 15) for i in range(MAX_N)],
    ]))
    suite.add("04_structured", "duplicates_and_alternating", fmt_tests([
        [(i % 3, -10 if i % 2 == 0 else 10) for i in range(MAX_N)],
        [(100, 100)] * 25 + [(-100, -100)] * 25,
        [(i % 2, 0 if i % 4 < 2 else 1) for i in range(MAX_N)],
    ]))
    suite.add("04_structured", "diamond_and_grid", fmt_tests([
        [(x, y) for x in range(-3, 4) for y in range(-3, 4)],
        [(i, abs(25 - i)) for i in range(MAX_N)],
        [(i - 25, -(i - 25)) for i in range(MAX_N)],
    ]))

    suite.add("05_adversarial", "integer_road_gap_r2", fmt_tests([
        [(0, 1), (1, 1), (0, 0), (1, 0)],
        [(0, -5), (1, -5), (0, -6), (1, -6)],
        [(0, COORD_LIM), (1, COORD_LIM), (0, COORD_LIM - 1), (1, COORD_LIM - 1)],
        [(0, -COORD_LIM + 1), (1, -COORD_LIM + 1), (0, -COORD_LIM), (1, -COORD_LIM)],
        [(0, 100), (10, 100), (0, 99), (10, 99)],
    ]))
    suite.add("05_adversarial", "same_x_dominates", fmt_tests([
        [(0, -COORD_LIM), (0, COORD_LIM), (1, 0)],
        [(5, -100), (5, 100), (6, 0), (7, 0)],
        [(0, -50), (0, 50), (10, 0), (-10, 0), (0, 10)],
    ]))
    suite.add("05_adversarial", "all_maxima_share_x", fmt_tests([
        [(0, COORD_LIM), (0, -COORD_LIM), (1, 0), (2, 0), (3, 1)],
        [(100, COORD_LIM), (100, -COORD_LIM), (101, 5), (99, -5)],
        [(-50, 100), (-50, -100), (-49, 0), (-51, 0), (-48, 2)],
    ]))
    suite.add("05_adversarial", "tied_maxima_diff_x", fmt_tests([
        [(-10, 10), (10, 10), (-10, -10), (10, -10), (0, 0)],
        [(-10, 10), (10, 10), (0, 0), (1, 0)],
        [(0, 10), (0, 10), (1, 9), (1, 9), (2, -10), (2, -10)],
    ]))

    suite.random_cases(make_random_block, seeds=36, per_seed=50)
    suite.exhaustive_cases(make_exhaustive_blocks)

    suite.add("08_max_input", "max_n_max_t", make_max_input())
    suite.add("09_max_output", "max_4e9_lines", make_max_output())

    suite.add("10_format", "blank_lines_and_spaces",
              "  3  \n\n  3\n   1    4   \n\n4  1\n1   1\n\n\n5\n -1   -1\n-2\t3\n-1  -3\n0 0\n2 3\n\n4\n1 1\n1 10\n1 100\n1 1000   \n\n")

    state_tests = []
    for ti in range(MAX_T):
        if ti % 4 == 0:
            state_tests.append([(0, -COORD_LIM), (0, COORD_LIM)])
        elif ti % 4 == 1:
            state_tests.append([(0, 0), (0, 0)])
        elif ti % 4 == 2:
            state_tests.append([(0, 1), (1, 1), (0, 0), (1, 0)])
        else:
            state_tests.append([(-COORD_LIM, -COORD_LIM), (COORD_LIM, COORD_LIM)])
    suite.add("11_state", "alternating_extremes", fmt_tests(state_tests))

    suite.add("12_numeric", "int32_overflow_boundaries", fmt_tests([
        [(-1073741824, 0), (1073741823, 0)],
        [(-1073741824, 0), (1073741824, 0)],
        [(-1073741824, 1), (1073741824, 0)],
        [(-COORD_LIM, -COORD_LIM), (COORD_LIM, COORD_LIM)],
        [(-COORD_LIM, COORD_LIM), (COORD_LIM, -COORD_LIM)],
        [(-COORD_LIM, 0), (COORD_LIM, COORD_LIM), (0, -COORD_LIM)],
    ]))

    suite.add("13_long_run", "thousand_mixed_n50", make_long_run())
    suite.add("14_extreme", "combined_maxima", make_extreme())

    env_text = (
        "0003\r\n"
        "\t03\r\n"
        "001\t004  \r\n"
        "+4\t1\r\n"
        "1 -0\r\n"
        "0005\r\n"
        "-001\t-001\r\n"
        "-2\t+003\r\n"
        "-1   -3\r\n"
        "-0\t+0\r\n"
        "002\t003\r\n"
        "4\r\n"
        "01 01\r\n"
        "01 10\r\n"
        "01 100\r\n"
        "01 1000"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_eof", env_text, expected="6\n9\n999\n", raw=True)

    suite.skip(
        "16_recursion",
        "statement gives a flat list of at most 50 coordinate pairs with no recursion or chain",
    )

    suite.add("17_memory", "max_allocation_random", make_memory())

    precision_tests = []
    for base in (-COORD_LIM + 1, -100000, -3, -1, 0, 1, 3, 100000, COORD_LIM - 10):
        for residue in range(4):
            precision_tests.append(make_residue_test(base, residue))
    precision_tests.append([(-COORD_LIM, COORD_LIM), (COORD_LIM, COORD_LIM), (-COORD_LIM, COORD_LIM - 1), (COORD_LIM, COORD_LIM - 1)])
    precision_tests.append([(-COORD_LIM, -COORD_LIM + 1), (COORD_LIM, -COORD_LIM + 1), (-COORD_LIM, -COORD_LIM), (COORD_LIM, -COORD_LIM)])
    suite.add("18_precision", "mod4_residues_and_signs", fmt_tests(precision_tests))

    suite.add("19_collision", "clustered_and_same_x", fmt_tests([
        [(0, -COORD_LIM + i * 33) for i in range(MAX_N)],
        [(1 << 20 if i % 2 == 0 else -(1 << 20), i * 10000 - 250000) for i in range(MAX_N)],
        [(1000003 * (i % 3) - 1000003, -COORD_LIM if i % 2 == 0 else COORD_LIM) for i in range(MAX_N)],
        [(999999937 if i < 20 else (-999999937 if i < 40 else 0), (i * 19999999) % (2 * COORD_LIM) - COORD_LIM) for i in range(MAX_N)],
    ]))

    suite.add("20_heuristic_trap", "mean_median_midpoint_and_r2", fmt_tests([
        [(i, 0) for i in range(48)] + [(0, COORD_LIM), (1, COORD_LIM)],
        [(i, COORD_LIM) for i in range(MAX_N)],
        [(-COORD_LIM, 100), (COORD_LIM, 100), (0, -100), (1, -100)],
        [(-COORD_LIM, COORD_LIM), (COORD_LIM, COORD_LIM), (0, -COORD_LIM), (1, -COORD_LIM)],
        [(0, 1), (10, 1), (0, 0), (10, 0)],
        [(5, -COORD_LIM), (5, COORD_LIM), (0, COORD_LIM), (1, COORD_LIM)],
    ]))

    report = suite.write()
    print(
        f"wrote level={report['suite_level']} cases={report['case_count']} "
        f"unique={report['unique_inputs']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']} "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    build()
