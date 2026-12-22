#!/usr/bin/env python3
import itertools
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def format_grid(grid, sep=" ", row_prefix="", row_suffix="", header_suffix="\n", end="\n", leading_zeros=False):
    def fmt(val):
        if leading_zeros:
            if val < 0:
                return f"-{abs(val):05d}"
            return f"{val:05d}"
        return str(val)

    lines = [f"{len(grid)}{header_suffix.rstrip(chr(10))}"]
    for row in grid:
        lines.append(row_prefix + sep.join(fmt(val) for val in row) + row_suffix)
    return "\n".join(lines) + end


def parse_grid(text):
    tokens = text.split()
    grid_size = int(tokens[0])
    assert len(tokens) == 1 + grid_size * grid_size
    values = [int(tok) for tok in tokens[1:]]
    return [values[r * grid_size:(r + 1) * grid_size] for r in range(grid_size)]


def brute_oracle_small(grid):
    grid_size = len(grid)
    rects = []
    for top in range(grid_size):
        for bottom in range(top, grid_size):
            for left in range(grid_size):
                for right in range(left, grid_size):
                    total = 0
                    for r in range(top, bottom + 1):
                        total += sum(grid[r][left:right + 1])
                    rects.append((top, bottom, left, right, total))
    pairs = 0
    count = len(rects)
    for idx1 in range(count):
        t1, b1, l1, r1, s1 = rects[idx1]
        for idx2 in range(idx1 + 1, count):
            t2, b2, l2, r2, s2 = rects[idx2]
            if s1 != s2:
                continue
            r_touch = (b1 + 1 == t2) or (b2 + 1 == t1)
            c_touch = (r1 + 1 == l2) or (r2 + 1 == l1)
            if r_touch and c_touch:
                pairs += 1
    return pairs


def collect_corner_sums(grid, split_row, split_col, row_step, col_step):
    grid_size = len(grid)
    start_row = split_row - 1 if row_step < 0 else split_row
    end_row = -1 if row_step < 0 else grid_size
    start_col = split_col - 1 if col_step < 0 else split_col
    end_col = -1 if col_step < 0 else grid_size
    width = abs(end_col - start_col)
    col_sums = [0] * width
    counts = Counter()
    for r in range(start_row, end_row, row_step):
        running = 0
        row_data = grid[r]
        offset = 0
        for c in range(start_col, end_col, col_step):
            col_sums[offset] += row_data[c]
            running += col_sums[offset]
            counts[running] += 1
            offset += 1
    return counts


def oracle_count(grid):
    grid_size = len(grid)
    if grid_size <= 1:
        return 0
    total_pairs = 0
    for split_row in range(1, grid_size):
        for split_col in range(1, grid_size):
            tl = collect_corner_sums(grid, split_row, split_col, -1, -1)
            br = collect_corner_sums(grid, split_row, split_col, 1, 1)
            if len(tl) <= len(br):
                for key, freq in tl.items():
                    if key in br:
                        total_pairs += freq * br[key]
            else:
                for key, freq in br.items():
                    if key in tl:
                        total_pairs += freq * tl[key]
            tr = collect_corner_sums(grid, split_row, split_col, -1, 1)
            bl = collect_corner_sums(grid, split_row, split_col, 1, -1)
            if len(tr) <= len(bl):
                for key, freq in tr.items():
                    if key in bl:
                        total_pairs += freq * bl[key]
            else:
                for key, freq in bl.items():
                    if key in tr:
                        total_pairs += freq * tr[key]
    return total_pairs


def oracle(text):
    return f"{oracle_count(parse_grid(text))}\n"


def self_check():
    sample_grid = [
        [1, 2, 3],
        [2, 3, 4],
        [3, 4, 8],
    ]
    assert brute_oracle_small(sample_grid) == 7
    assert oracle_count(sample_grid) == 7
    assert oracle_count([[5]]) == 0
    assert brute_oracle_small([[0, 0], [0, 0]]) == 2
    assert oracle_count([[0, 0], [0, 0]]) == 2
    neg_grid = [
        [-2, 1, -1],
        [1, -2, 2],
        [0, 1, -1],
    ]
    assert oracle_count(neg_grid) == brute_oracle_small(neg_grid)
    rng = random.Random(999)
    for size in (2, 3, 4):
        grid = [[rng.randint(-5, 5) for _ in range(size)] for _ in range(size)]
        assert oracle_count(grid) == brute_oracle_small(grid)


def build_suite():
    self_check()
    suite = Suite(
        "RATAR",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=12503,
        max_output_bytes=10,
    )

    sample_text = "3\n1 2 3\n2 3 4\n3 4 8\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_zero", format_grid([[0]]))
    suite.add("02_tiny", "n1_pos", format_grid([[999]]))
    suite.add("02_tiny", "n1_neg", format_grid([[-999]]))
    suite.add("02_tiny", "n2_diag_match", format_grid([[3, 1], [1, 3]]))
    suite.add("02_tiny", "n2_anti_match", format_grid([[1, -4], [-4, 2]]))

    suite.add("03_boundary", "n2_min_all", format_grid([[-999, -999], [-999, -999]]))
    suite.add("03_boundary", "n2_max_all", format_grid([[999, 999], [999, 999]]))
    suite.add("03_boundary", "n50_all_max", format_grid([[999] * 50 for _ in range(50)]))
    suite.add("03_boundary", "n50_all_min", format_grid([[-999] * 50 for _ in range(50)]))
    suite.add("03_boundary", "n50_single_corner_match", format_grid(
        [[1 if (r == 0 and c == 0) or (r == 49 and c == 49) else (100 if r < 25 else -200) for c in range(50)] for r in range(50)]
    ))

    suite.add("04_structured", "n20_checkerboard", format_grid(
        [[1 if (r + c) % 2 == 0 else -1 for c in range(20)] for r in range(20)]
    ))
    suite.add("04_structured", "n25_row_gradient", format_grid(
        [[r * 40 - 480 for c in range(25)] for r in range(25)]
    ))
    suite.add("04_structured", "n25_col_gradient_rev", format_grid(
        [[480 - c * 40 for c in range(25)] for r in range(25)]
    ))
    suite.add("04_structured", "n30_all_ones", format_grid([[1] * 30 for _ in range(30)]))
    suite.add("04_structured", "n30_distinct_linear", format_grid(
        [[(r * 30 + c) - 450 for c in range(30)] for r in range(30)]
    ))
    suite.add("04_structured", "n40_stripes", format_grid(
        [[999 if c % 2 == 0 else -999 for c in range(40)] for r in range(40)]
    ))

    suite.add("05_adversarial", "n50_wide_pos_neg_halves", format_grid(
        [[999 if r < 25 else -999 for c in range(50)] for r in range(50)]
    ))
    adv_rng = random.Random(314159)
    suite.add("05_adversarial", "n50_extreme_pm", format_grid(
        [[adv_rng.choice([-999, -997, -991, 991, 997, 999]) for _ in range(50)] for _ in range(50)]
    ))
    suite.add("05_adversarial", "n50_max_spread_distinct", format_grid(
        [[(999 - (r * 7 + c * 13) % 50) if (r < 25 and c < 25) else (-(999 - (r * 11 + c * 17) % 50)) for c in range(50)] for r in range(50)]
    ))
    suite.add("05_adversarial", "n50_quadrant_signs", format_grid(
        [[999 if (r < 25) == (c < 25) else -999 for c in range(50)] for r in range(50)]
    ))

    def make_random_grid(rng, _per_seed):
        size = rng.choice([15, 16, 18, 20, 22, 24, 25, 28, 30])
        mode = rng.randrange(4)
        if mode == 0:
            lo, hi = -999, 999
        elif mode == 1:
            lo, hi = -5, 5
        elif mode == 2:
            lo, hi = -1, 1
        else:
            lo, hi = 900, 999
        return format_grid([[rng.randint(lo, hi) for _ in range(size)] for _ in range(size)])

    suite.random_cases(make_random_grid, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for idx, bits in enumerate(itertools.product((-1, 1), repeat=4)):
            grid = [[bits[0], bits[1]], [bits[2], bits[3]]]
            items.append((f"n2_pm_{idx:02d}", format_grid(grid)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_input_grid = [[-999 for _ in range(50)] for _ in range(50)]
    max_input_grid[0][0] = -998
    suite.add("08_max_input", "n50_all_neg999_bytes", format_grid(max_input_grid))

    suite.add("09_max_output", "n50_all_zeros", format_grid([[0] * 50 for _ in range(50)]))

    fmt_grid = [[1, -2, 3, 4], [-2, 1, 0, -1], [3, 0, 2, -2], [4, -1, -2, 1]]
    suite.add("10_format", "crlf_blank_lines",
              format_grid(fmt_grid, sep="   ", row_prefix="  ", row_suffix="  ").replace("\n", "\r\n") + "\r\n",
              raw=True, expected=oracle(format_grid(fmt_grid)))
    suite.add("10_format", "tabs_leading_zeros",
              format_grid(fmt_grid, sep="\t", leading_zeros=True))
    suite.add("10_format", "extra_blank_after_n",
              "4\n\n1 -2 3 4\n\n-2 1 0 -1\n3 0 2 -2\n4 -1 -2 1\n")

    suite.add("11_state", "n10_constant_neg7", format_grid([[-7] * 10 for _ in range(10)]))
    suite.add("11_state", "n10_constant_pos7", format_grid([[7] * 10 for _ in range(10)]))
    suite.add("11_state", "n10_zero_after_nonzero", format_grid([[0] * 10 for _ in range(10)]))

    suite.add("12_numeric", "n50_max_sum_pos_neg", format_grid(
        [[999 if r == 0 and c == 0 else (-999 if r == 49 and c == 49 else 0) for c in range(50)] for r in range(50)]
    ))
    suite.add("12_numeric", "n50_checkerboard_999", format_grid(
        [[999 if (r + c) % 2 == 0 else -999 for c in range(50)] for r in range(50)]
    ))
    suite.add("12_numeric", "n50_exact_max_answer_offset", format_grid(
        [[1 if r == 24 and c == 24 else 0 for c in range(50)] for r in range(50)]
    ))

    long_rng = random.Random(20261222)
    suite.add("13_long_run", "n50_full_random", format_grid(
        [[long_rng.randint(-999, 999) for _ in range(50)] for _ in range(50)]
    ))
    suite.add("13_long_run", "n50_dense_small", format_grid(
        [[long_rng.randint(-3, 3) for _ in range(50)] for _ in range(50)]
    ))

    suite.add("14_extreme", "n50_half_zero_half_extremes", format_grid(
        [[0 if (r < 25 and c < 25) else (999 if (r + c) % 2 == 0 else -999) for c in range(50)] for r in range(50)]
    ))
    suite.add("14_extreme", "n50_border_extremes_inner_zero", format_grid(
        [[999 if r in (0, 49) else (-999 if c in (0, 49) else 0) for c in range(50)] for r in range(50)]
    ))

    env_grid = [[0, -1, 2], [-1, 0, -2], [2, -2, 0]]
    env_no_nl = format_grid(env_grid, end="")
    suite.add("15_envelope", "no_trailing_newline", env_no_nl,
              raw=True, expected=oracle(env_no_nl))
    suite.add("15_envelope", "leading_zeros_tabs_crlf_eof",
              "  003 \t \r\n\t -000 -0001  00002 \r\n  -001\t0\t-2\r\n2  -2   0  ",
              raw=True, expected=oracle(format_grid(env_grid)))

    suite.skip(
        "16_recursion",
        "fixed 50x50 grid counting needs only nested loops and has no graph, tree, or recursive input structure",
    )

    suite.add("17_memory", "n50_full_span_buckets", format_grid(
        [[999 - ((r * 37 + c * 19) % 100) for c in range(50)] for r in range(50)]
    ))

    suite.skip(
        "18_precision",
        "all cell incomes Aij and resulting pair counts are exact integers with no floating-point values or rounding",
    )

    suite.add("19_collision", "n50_multiples_of_64", format_grid(
        [[((r * 7 + c * 13) % 15 - 7) * 64 for c in range(50)] for r in range(50)]
    ))
    suite.add("19_collision", "n50_multiples_of_997", format_grid(
        [[997 if (r * 3 + c * 5) % 2 == 0 else -997 for c in range(50)] for r in range(50)]
    ))

    trap_grid = [
        [5, 5, 100, 100],
        [5, 5, 100, 100],
        [-5, -5, 5, -5],
        [-5, 5, -5, -5],
    ]
    suite.add("20_heuristic_trap", "edge_sharing_and_negative_sums", format_grid(trap_grid))
    trap_all_neg = [
        [-1, -2, -3, -4],
        [-2, -1, -4, -3],
        [-3, -4, -1, -2],
        [-4, -3, -2, -1],
    ]
    suite.add("20_heuristic_trap", "all_negative_matching_plots", format_grid(trap_all_neg))

    report = suite.write()
    print(f"wrote {report['case_count']} cases across {len({c['class'] for c in report['cases']})} active classes")


if __name__ == "__main__":
    build_suite()
