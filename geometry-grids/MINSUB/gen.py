#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_VALUE = 1_000_000_000
MAX_T = 10
MAX_SIDE = 1000
OUT_PRIMES = (
    499_999_937,
    400_000_009,
    300_000_007,
    600_000_001,
    700_000_001,
    250_000_013,
    450_000_017,
    550_000_009,
    650_000_011,
    750_000_003,
)
OUT_STRIDES = (
    100_000_007,
    123_456_791,
    97_531_241,
    211_333_777,
    314_159_269,
    89_123_453,
    171_717_713,
    233_555_777,
    191_919_913,
    271_828_183,
)


def solve_case_rowpair(grid, need_area):
    rows = len(grid)
    cols = len(grid[0])
    if rows > cols:
        grid = [[grid[r][c] for r in range(rows)] for c in range(cols)]
        rows, cols = cols, rows
    best_min = -1
    best_area = 0
    for top in range(rows):
        col_min = grid[top][:]
        for bottom in range(top, rows):
            if bottom > top:
                cur_row = grid[bottom]
                for c in range(cols):
                    if cur_row[c] < col_min[c]:
                        col_min[c] = cur_row[c]
            height = bottom - top + 1
            need_width = (need_area + height - 1) // height
            if need_width > cols:
                continue
            dq = deque()
            band_min = -1
            for c in range(cols):
                val = col_min[c]
                while dq and col_min[dq[-1]] >= val:
                    dq.pop()
                dq.append(c)
                if dq[0] <= c - need_width:
                    dq.popleft()
                if c >= need_width - 1:
                    wmin = col_min[dq[0]]
                    if wmin > band_min:
                        band_min = wmin
            if band_min < best_min:
                continue
            if band_min > best_min:
                best_min = band_min
                best_area = 0
            run = 0
            max_run = 0
            for c in range(cols):
                if col_min[c] >= band_min:
                    run += 1
                    if run > max_run:
                        max_run = run
                else:
                    run = 0
            area = height * max_run
            if area > best_area:
                best_area = area
    return best_min, best_area


def solve_case_brute(grid, need_area):
    rows = len(grid)
    cols = len(grid[0])
    best_min = -1
    best_area = 0
    for r1 in range(rows):
        for r2 in range(r1, rows):
            for c1 in range(cols):
                for c2 in range(c1, cols):
                    area = (r2 - r1 + 1) * (c2 - c1 + 1)
                    if area < need_area:
                        continue
                    cur_min = MAX_VALUE + 1
                    for r in range(r1, r2 + 1):
                        row = grid[r]
                        for c in range(c1, c2 + 1):
                            if row[c] < cur_min:
                                cur_min = row[c]
                    if cur_min > best_min:
                        best_min = cur_min
                        best_area = area
                    elif cur_min == best_min and area > best_area:
                        best_area = area
    return best_min, best_area


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    out_lines = []
    for _ in range(case_count):
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        need_area = int(tokens[pos + 2])
        pos += 3
        grid = []
        for _ in range(rows):
            grid.append([int(tokens[pos + c]) for c in range(cols)])
            pos += cols
        best_min, best_area = solve_case_rowpair(grid, need_area)
        out_lines.append(f"{best_min} {best_area}")
    return "\n".join(out_lines) + "\n"


def format_cases(cases):
    parts = [str(len(cases))]
    for need_area, grid in cases:
        parts.append(f"{len(grid)} {len(grid[0])} {need_area}")
        for row in grid:
            parts.append(" ".join(str(x) for x in row))
    return "\n".join(parts) + "\n"


def build_const_block(rows, cols, need_area, val):
    row_str = ((f"{val} ") * (cols - 1)) + f"{val}\n"
    return f"{rows} {cols} {need_area}\n" + row_str * rows


def build_planted_block(rows, cols, need_area, r0, c0, ph, pw, threshold, out_mod, out_stride, offset):
    assert 0 <= r0 and r0 + ph <= rows
    assert 0 <= c0 and c0 + pw <= cols
    assert ph * pw >= need_area
    assert 0 < threshold <= MAX_VALUE
    assert out_mod <= threshold
    step = max(1, (need_area - 1) // max(ph, pw) + 1)
    assert (step - 1) * max(ph, pw) < need_area
    lines = [f"{rows} {cols} {need_area}"]
    span = MAX_VALUE - threshold
    r1 = r0 + ph
    c1 = c0 + pw
    for r in range(rows):
        base = (r * cols * out_stride + offset) % out_mod
        row_vals = [str((base + c * out_stride) % out_mod) for c in range(cols)]
        if r0 <= r < r1:
            if span == 0:
                for c in range(c0, c1):
                    row_vals[c] = str(threshold)
            else:
                on_row = ((r - r0) % step) == 0
                for c in range(c0, c1):
                    if on_row and ((c - c0) % step) == 0:
                        row_vals[c] = str(threshold)
                    else:
                        extra = 1 + ((r * 997 + c * 613 + offset) % span)
                        row_vals[c] = str(threshold + extra)
        lines.append(" ".join(row_vals))
    return "\n".join(lines) + "\n"


def make_max_input_target():
    return len("10\n") + 10 * len(build_const_block(MAX_SIDE, MAX_SIDE, 500_000, MAX_VALUE))


def make_max_output_target():
    return 10 * len(f"{MAX_VALUE} {MAX_SIDE * MAX_SIDE}\n")


def run_oracle_self_checks():
    assert solve_case_rowpair([[1, 1], [1, 1]], 2) == (1, 4)
    assert solve_case_rowpair([[1, 2, 3], [4, 5, 6], [7, 8, 9]], 2) == (8, 2)
    assert solve_case_rowpair([[0]], 1) == (0, 1)
    assert solve_case_rowpair([[5, 0, 5], [5, 5, 5]], 3) == (5, 3)
    rng = random.Random(20261222)
    for _ in range(40):
        rows = rng.randint(1, 6)
        cols = rng.randint(1, 6)
        hi = rng.choice((1, 2, 4, 15, 1000))
        grid = [[rng.randint(0, hi) for _ in range(cols)] for _ in range(rows)]
        need = rng.randint(1, rows * cols)
        assert solve_case_rowpair(grid, need) == solve_case_brute(grid, need)


def make_random_block(rng, per_seed):
    cases = []
    ranges = (1, 3, 15, 1023, 1048575, MAX_VALUE)
    for idx in range(per_seed):
        if idx == 0:
            rows, cols = rng.randint(1, 8), rng.randint(1, 8)
        elif idx % 4 == 0:
            rows, cols = rng.randint(1, 4), rng.randint(20, 60)
        elif idx % 4 == 1:
            rows, cols = rng.randint(20, 60), rng.randint(1, 4)
        else:
            rows, cols = rng.randint(1, 28), rng.randint(1, 28)
        hi = ranges[idx % len(ranges)]
        grid = [[rng.randint(0, hi) for _ in range(cols)] for _ in range(rows)]
        need = rng.randint(1, rows * cols)
        cases.append((need, grid))
    return format_cases(cases)


def make_exhaustive_cases():
    items = []
    for mask in range(16):
        grid = [
            [(mask >> 0) & 1, (mask >> 1) & 1],
            [(mask >> 2) & 1, (mask >> 3) & 1],
        ]
        items.append((f"b2x2_m{mask:02d}", format_cases([(k, grid) for k in range(1, 5)])))
    return items


def build_suite():
    run_oracle_self_checks()
    max_in_target = make_max_input_target()
    max_out_target = make_max_output_target()
    suite = Suite(
        "MINSUB",
        oracle,
        ROOT,
        min_random_seeds=32,
        max_total_bytes=700 * 1024 * 1024,
        level=2,
        max_input_bytes=max_in_target,
        max_output_bytes=max_out_target,
    )

    sample_text = "2\n2 2 2\n1 1\n1 1\n3 3 2\n1 2 3\n4 5 6\n7 8 9\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "single_zero", format_cases([(1, [[0]])]))
    suite.add("02_tiny", "single_max", format_cases([(1, [[MAX_VALUE]])]))
    suite.add("02_tiny", "row_1x3", format_cases([(1, [[4, 9, 4]]), (2, [[4, 9, 4]]), (3, [[4, 9, 4]])]))
    suite.add("02_tiny", "col_3x1", format_cases([(1, [[4], [9], [4]]), (2, [[4], [9], [4]]), (3, [[4], [9], [4]])]))

    suite.add(
        "03_boundary",
        "thin_rows_cols",
        format_cases([
            (1, [[i % 17 for i in range(MAX_SIDE)]]),
            (MAX_SIDE, [[i % 17 for i in range(MAX_SIDE)]]),
            (500, [[i for i in range(MAX_SIDE)]]),
            (1, [[i % 17] for i in range(MAX_SIDE)]),
            (MAX_SIDE, [[i % 17] for i in range(MAX_SIDE)]),
            (500, [[MAX_SIDE - 1 - i] for i in range(MAX_SIDE)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "radix_boundaries",
        format_cases([
            (4, [[1023, 1023, 0], [1023, 1023, 1024], [1024, 1024, 1024]]),
            (4, [[1048575, 1048575, 0], [1048575, 1048575, 1048576], [1048576, 1048576, 1048576]]),
            (9, [[MAX_VALUE if (r + c) % 2 == 0 else MAX_VALUE - 1 for c in range(3)] for r in range(3)]),
            (8, [[MAX_VALUE if r * 3 + c != 4 else 0 for c in range(3)] for r in range(3)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "ten_small_cases",
        format_cases([
            (k, [[(r * 7 + c * 11 + k) % 100 for c in range(5)] for r in range(4)])
            for k in range(1, 11)
        ]),
    )

    checker_10 = [[100 if (r + c) % 2 == 0 else 50 for c in range(10)] for r in range(10)]
    stripes_h = [[1000 if r % 2 == 0 else 1 for c in range(12)] for r in range(12)]
    stripes_v = [[1000 if c % 2 == 0 else 1 for c in range(12)] for r in range(12)]
    pyramid = [[min(r, c, 11 - r, 11 - c) * 10 for c in range(12)] for r in range(12)]
    asc = [[r * 12 + c for c in range(12)] for r in range(12)]
    desc = [[143 - (r * 12 + c) for c in range(12)] for r in range(12)]
    suite.add(
        "04_structured",
        "shapes",
        format_cases([
            (1, checker_10),
            (2, checker_10),
            (12, stripes_h),
            (13, stripes_h),
            (12, stripes_v),
            (13, stripes_v),
            (16, pyramid),
            (25, asc),
            (25, desc),
            (36, [[777 for _ in range(8)] for _ in range(8)]),
        ]),
    )

    notch = [[1000 for _ in range(15)] for _ in range(15)]
    notch[7][7] = 0
    two_rects = [[0 for _ in range(15)] for _ in range(10)]
    for r in range(2):
        for c in range(3):
            two_rects[r][c] = 50
    for r in range(5, 8):
        for c in range(5, 9):
            two_rects[r][c] = 50
    for r in range(8, 10):
        for c in range(10, 12):
            two_rects[r][c] = 99
    sawtooth = [[100 if r >= (c % 5) else 1 for c in range(20)] for r in range(10)]
    thin_vs_fat = [[0 for _ in range(12)] for _ in range(12)]
    for c in range(12):
        thin_vs_fat[0][c] = 80
    for r in range(3, 7):
        for c in range(3, 7):
            thin_vs_fat[r][c] = 79
    suite.add(
        "05_adversarial",
        "stack_and_ties",
        format_cases([
            (100, notch),
            (105, notch),
            (106, notch),
            (5, two_rects),
            (6, two_rects),
            (12, two_rects),
            (20, sawtooth),
            (12, thin_vs_fat),
            (13, thin_vs_fat),
            (16, thin_vs_fat),
        ]),
    )
    suite.add(
        "05_adversarial",
        "wide_vs_tall_histogram",
        format_cases([
            (500, [[1 if (r == 0 and c == 500) else 50 for c in range(MAX_SIDE)] for r in range(2)]),
            (500, [[1 if (c == 0 and r == 500) else 50 for c in range(2)] for r in range(MAX_SIDE)]),
            (1000, [[500000000 + c for c in range(MAX_SIDE)] for _ in range(2)]),
            (1000, [[500000000 + r for _ in range(2)] for r in range(MAX_SIDE)]),
        ]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=8)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_text = "10\n" + "".join(
        build_const_block(MAX_SIDE, MAX_SIDE, 500_000, MAX_VALUE) for _ in range(MAX_T)
    )
    max_in_exp = f"{MAX_VALUE} {MAX_SIDE * MAX_SIDE}\n" * MAX_T
    suite.add("08_max_input", "max_10x1000x1000", max_in_text, expected=max_in_exp)

    out_ks = (1, 2, 17, 500, 1000, 25000, 100000, 500000, 999999, 1_000_000)
    max_out_text = "10\n" + "".join(
        build_const_block(MAX_SIDE, MAX_SIDE, k, MAX_VALUE) for k in out_ks
    )
    suite.add("09_max_output", "max_output_varied_k", max_out_text, expected=max_in_exp)

    fmt_text = (
        "\n  3  \n\n"
        "  2   2   2  \n"
        "   1   1   \n"
        "   1   1 \n\n\n"
        "3 3 2\n"
        "  1  2   3\n"
        "4    5 6\n"
        "7 8\t9   \n\n"
        "1 4 3\n"
        "  9   8   7   6  \n"
    )
    suite.add("10_format", "blank_and_spaces", fmt_text)

    suite.add(
        "11_state",
        "mixed_radix_and_transpose",
        format_cases([
            (1, [[MAX_VALUE, MAX_VALUE], [MAX_VALUE, MAX_VALUE]]),
            (4, [[0, 0], [0, 0]]),
            (2, [[5, 6, 7, 8, 9]]),
            (2, [[5], [6], [7], [8], [9]]),
            (6, [[1022, 1023, 1022], [1023, 1022, 1023], [1022, 1023, 1022]]),
            (4, [[999_999_999, 500_000_000, 1], [2, 1_000_000_000, 3], [4, 5, 6]]),
            (1, [[0, 1, 2], [3, 4, 5]]),
            (3, [[100, 200, 100], [100, 100, 200]]),
        ]),
    )

    suite.add(
        "12_numeric",
        "extremes_and_zero",
        format_cases([
            (1, [[0, 0], [0, 0]]),
            (4, [[0, 0], [0, 0]]),
            (1, [[MAX_VALUE - 1, MAX_VALUE], [MAX_VALUE - 2, MAX_VALUE - 3]]),
            (2, [[MAX_VALUE - 1, MAX_VALUE], [MAX_VALUE - 2, MAX_VALUE - 3]]),
            (4, [[MAX_VALUE - 1, MAX_VALUE], [MAX_VALUE - 2, MAX_VALUE - 3]]),
            (2, [[1023, 1024], [1024, 1023]]),
            (2, [[1048575, 1048576], [1048576, 1048575]]),
            (3, [[0, MAX_VALUE, 0], [MAX_VALUE, MAX_VALUE, MAX_VALUE]]),
        ]),
    )

    long_specs = (
        (1000, 100, 100, 300, 250, 500_000_000, 70_000),
        (5000, 250, 400, 120, 120, 400_000_011, 12_000),
        (25000, 50, 50, 200, 200, 300_000_019, 35_000),
        (100000, 200, 10, 400, 300, 600_000_007, 110_000),
        (250000, 100, 200, 500, 600, 700_000_009, 280_000),
        (50000, 600, 600, 250, 250, 250_000_017, 60_000),
        (12345, 333, 444, 111, 150, 450_000_023, 15_000),
        (80000, 20, 300, 300, 300, 550_000_013, 85_000),
        (300000, 150, 50, 600, 550, 650_000_019, 310_000),
        (150000, 400, 250, 450, 400, 750_000_011, 175_000),
    )
    long_parts = ["10\n"]
    long_exp = []
    for idx, (need_k, r0, c0, ph, pw, thr, _dummy) in enumerate(long_specs):
        assert ph * pw >= need_k
        long_parts.append(
            build_planted_block(
                MAX_SIDE,
                MAX_SIDE,
                need_k,
                r0,
                c0,
                ph,
                pw,
                thr,
                OUT_PRIMES[idx],
                OUT_STRIDES[idx],
                1000 + idx * 137,
            )
        )
        long_exp.append(f"{thr} {ph * pw}")
    suite.add("13_long_run", "ten_distinct_planted", "".join(long_parts), expected="\n".join(long_exp) + "\n")

    ext_parts = ["10\n"]
    ext_exp = []
    for idx in range(MAX_T):
        if idx % 2 == 0:
            need_k = 1 if idx == 0 else MAX_SIDE * MAX_SIDE
            ext_parts.append(build_const_block(MAX_SIDE, MAX_SIDE, need_k, MAX_VALUE))
            ext_exp.append(f"{MAX_VALUE} {MAX_SIDE * MAX_SIDE}")
        else:
            ph, pw = 999, 1000
            need_k = 900_000
            ext_parts.append(
                build_planted_block(
                    MAX_SIDE,
                    MAX_SIDE,
                    need_k,
                    0 if idx % 4 == 1 else 1,
                    0,
                    ph,
                    pw,
                    MAX_VALUE - 1,
                    OUT_PRIMES[idx],
                    OUT_STRIDES[idx],
                    777 + idx,
                )
            )
            ext_exp.append(f"{MAX_VALUE - 1} {ph * pw}")
    suite.add("14_extreme", "combined_maxima", "".join(ext_parts), expected="\n".join(ext_exp) + "\n")

    env_text = (
        "2\r\n"
        "2\t2\t2   \r\n"
        "000001\t000000000001  \r\n"
        "001 00001\r\n"
        "   \r\n"
        "0003\t0003\t0002\r\n"
        "0000000001\t0000000002\t0000000003\r\n"
        "0000000004\t0000000005\t0000000006\r\n"
        "0000000007\t0000000008\t0000000009"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", env_text, expected="1 4\n8 2\n", raw=True)

    suite.skip(
        "16_recursion",
        "Matrix subrectangle problem is solved purely iteratively with explicit stacks and no recursive calls or tree/graph depth in the statement.",
    )

    mem_parts = ["10\n"]
    mem_exp = []
    for idx in range(MAX_T):
        ph, pw = 50, 200
        need_k = 10_000
        thr = 800_000_011 + idx * 100
        mem_parts.append(
            build_planted_block(
                MAX_SIDE,
                MAX_SIDE,
                need_k,
                idx * 90,
                idx * 70,
                ph,
                pw,
                thr,
                OUT_PRIMES[idx],
                OUT_STRIDES[idx],
                5000 + idx * 53,
            )
        )
        mem_exp.append(f"{thr} {ph * pw}")
    suite.add("17_memory", "max_distinct_table", "".join(mem_parts), expected="\n".join(mem_exp) + "\n")

    suite.skip(
        "18_precision",
        "All matrix entries, K, minimum values, and rectangle areas are exact non-negative integers with no floating-point or rounding arithmetic.",
    )

    suite.skip(
        "19_collision",
        "Solution uses flat arrays, radix counting sort, and monotonic stacks with no hash table or hash-based container that can suffer collisions.",
    )

    expand_trap = [
        [MAX_VALUE, 0, 0, 0, 0],
        [0, 500, 500, 500, 0],
        [0, 500, 500, 500, 0],
        [0, 0, 0, 0, 0],
    ]
    dsu_trap = [
        [0, 100, 0, 0],
        [100, 100, 100, 0],
        [0, 100, 0, 0],
        [50, 50, 50, 50],
    ]
    first_area_trap = [
        [20, 20, 0, 0, 0],
        [20, 20, 0, 20, 20],
        [0, 0, 0, 20, 20],
        [0, 0, 0, 20, 20],
    ]
    kth_trap = [
        [99, 0, 98, 0, 97],
        [0, 96, 0, 95, 0],
        [10, 10, 10, 10, 10],
    ]
    suite.add(
        "20_heuristic_trap",
        "greedy_and_dsu_traps",
        format_cases([
            (4, expand_trap),
            (4, dsu_trap),
            (5, dsu_trap),
            (4, first_area_trap),
            (4, kth_trap),
            (5, kth_trap),
        ]),
    )

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
