#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite


def format_case(rows, cols, low_bound, high_bound, grid):
    lines = [f"{rows} {cols}", f"{low_bound} {high_bound}"]
    for row in grid:
        lines.append(" ".join(str(val) for val in row))
    return "\n".join(lines)


def format_batch(cases):
    return "\n".join([str(len(cases))] + [format_case(*c) for c in cases])


def solve_single_set(rows, cols, low_bound, high_bound, grid):
    prev = [{grid[0][c]} for c in range(cols)]
    for r in range(1, rows):
        curr = [set() for _ in range(cols)]
        for c in range(cols):
            val = grid[r][c]
            reachable = curr[c]
            for dc in (-1, 0, 1):
                nc = c + dc
                if 0 <= nc < cols:
                    for total in prev[nc]:
                        reachable.add(total + val)
        prev = curr
    all_sums = set().union(*prev)
    valid = [s for s in all_sums if low_bound <= s <= high_bound]
    if not valid:
        return "NO NO"
    return f"{min(valid)} {max(valid)}"


def solve_single_bruteforce(rows, cols, low_bound, high_bound, grid):
    valid = []
    def dfs(r, c, total):
        next_total = total + grid[r][c]
        if r == rows - 1:
            if low_bound <= next_total <= high_bound:
                valid.append(next_total)
            return
        for dc in (-1, 0, 1):
            nc = c + dc
            if 0 <= nc < cols:
                dfs(r + 1, nc, next_total)
    for start_c in range(cols):
        dfs(0, start_c, 0)
    if not valid:
        return "NO NO"
    return f"{min(valid)} {max(valid)}"


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    idx = 0
    t = tokens[idx]
    idx += 1
    out = []
    for _ in range(t):
        rows = tokens[idx]
        cols = tokens[idx + 1]
        low_bound = tokens[idx + 2]
        high_bound = tokens[idx + 3]
        idx += 4
        grid = []
        for _r in range(rows):
            grid.append(tokens[idx:idx + cols])
            idx += cols
        out.append(solve_single_set(rows, cols, low_bound, high_bound, grid))
    return ("\n".join(out) + "\n") if out else ""


SAMPLE_INPUT = """2
3 3
5 10
2 5 10
-1 -10 3
-3 6 -2
2 3
8 11
2 5 10
-1 -10 2
"""

assert oracle(SAMPLE_INPUT) == "6 10\nNO NO\n"
assert solve_single_set(3, 3, 5, 10, [[2, 5, 10], [-1, -10, 3], [-3, 6, -2]]) == solve_single_bruteforce(3, 3, 5, 10, [[2, 5, 10], [-1, -10, 3], [-3, 6, -2]])
assert solve_single_set(3, 3, 1, 1, [[0, 0, 0], [-2, 2, -2], [0, 0, 0]]) == "NO NO"
assert solve_single_set(3, 3, 0, 0, [[2, 0, -2], [-2, 10, 2], [0, -10, 0]]) == solve_single_bruteforce(3, 3, 0, 0, [[2, 0, -2], [-2, 10, 2], [0, -10, 0]])


def make_grid(rows, cols, fn):
    return [[fn(r, c) for c in range(cols)] for r in range(rows)]


def make_random_batch(rng, _per_seed):
    cases = []
    for _ in range(10):
        mode = rng.randrange(5)
        if mode == 0:
            rows = rng.randint(1, 5)
            cols = rng.randint(1, 5)
            grid = make_grid(rows, cols, lambda r, c: rng.randint(-5, 5))
            low_bound = rng.randint(-25, 25)
            high_bound = rng.randint(low_bound, 25)
        elif mode == 1:
            rows = rng.randint(1, 25)
            cols = rng.randint(1, 25)
            grid = make_grid(rows, cols, lambda r, c: rng.randint(-25, 25))
            low_bound = rng.randint(-1000, 999)
            high_bound = rng.randint(low_bound, 999)
        elif mode == 2:
            rows = rng.randint(10, 25)
            cols = rng.randint(10, 25)
            grid = make_grid(rows, cols, lambda r, c: rng.randint(-25, 25))
            center = rng.randint(-200, 200)
            span = rng.randint(0, 15)
            low_bound = max(-1000, center - span)
            high_bound = min(999, center + span)
        elif mode == 3:
            rows = rng.randint(1, 25)
            cols = rng.randint(1, 25)
            grid = make_grid(rows, cols, lambda r, c: rng.choice([-25, 0, 25]))
            low_bound = rng.randint(-625, 625)
            high_bound = rng.randint(low_bound, 625)
        else:
            rows = 25
            cols = 25
            grid = make_grid(rows, cols, lambda r, c: rng.randint(-25, 25))
            low_bound = rng.randint(-650, 650)
            high_bound = rng.randint(low_bound, min(999, low_bound + rng.randint(0, 40)))
        cases.append((rows, cols, low_bound, high_bound, grid))
    return format_batch(cases)


def main():
    suite = Suite(
        "BTCODE_F",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=25183,
        max_output_bytes=100,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_hit_zero", format_batch([(1, 1, 0, 0, [[0]])]))
    suite.add("02_tiny", "single_miss_pos", format_batch([(1, 1, 1, 5, [[0]])]))
    suite.add("02_tiny", "single_row_and_col", format_batch([
        (1, 1, -25, -25, [[-25]]),
        (1, 1, 25, 25, [[25]]),
        (1, 2, -5, 5, [[-10, 3]]),
        (2, 1, -5, 5, [[-4], [6]]),
    ]))
    suite.add("02_tiny", "zero_bounds_neg_pos", format_batch([
        (1, 3, -1, 1, [[-2, 0, 2]]),
        (1, 3, -1, 1, [[-2, 2, -2]]),
        (2, 2, 0, 0, [[1, -1], [-1, 1]]),
    ]))

    suite.add("03_boundary", "tall_narrow_25x1", format_batch([
        (25, 1, -1000, 999, make_grid(25, 1, lambda r, c: -25)),
        (25, 1, -1000, 999, make_grid(25, 1, lambda r, c: 25)),
        (25, 1, -625, -625, make_grid(25, 1, lambda r, c: -25)),
        (25, 1, 625, 625, make_grid(25, 1, lambda r, c: 25)),
        (25, 1, -624, -624, make_grid(25, 1, lambda r, c: -25)),
        (25, 1, 624, 624, make_grid(25, 1, lambda r, c: 25)),
    ]))
    suite.add("03_boundary", "wide_flat_1x25", format_batch([
        (1, 25, -25, 25, [[-25 + 2 * c for c in range(25)]]),
        (1, 25, -1000, -26, [[-25 + 2 * c for c in range(25)]]),
        (1, 25, 26, 999, [[-25 + 2 * c for c in range(25)]]),
        (1, 25, 0, 0, [[-25 + 2 * c for c in range(25)]]),
    ]))
    suite.add("03_boundary", "ab_extremes", format_batch([
        (2, 2, -1000, -1000, [[0, 0], [0, 0]]),
        (2, 2, 999, 999, [[0, 0], [0, 0]]),
        (2, 2, -1000, 999, [[-25, 25], [25, -25]]),
        (2, 2, 0, 0, [[0, 0], [0, 0]]),
    ]))
    suite.add("03_boundary", "all_min_potion", format_batch([
        (25, 25, -625, -625, make_grid(25, 25, lambda r, c: -25)),
    ]))
    suite.add("03_boundary", "all_max_potion", format_batch([
        (25, 25, 625, 625, make_grid(25, 25, lambda r, c: 25)),
    ]))
    suite.add("03_boundary", "all_zero_potion", format_batch([
        (25, 25, -1, 1, make_grid(25, 25, lambda r, c: 0)),
        (25, 25, 1, 999, make_grid(25, 25, lambda r, c: 0)),
        (25, 25, -1000, -1, make_grid(25, 25, lambda r, c: 0)),
    ]))

    suite.add("04_structured", "sorted_and_reverse", format_batch([
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c: c - 12)),
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c: 12 - c)),
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c: r - 12)),
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c: 12 - r)),
    ]))
    suite.add("04_structured", "checkerboard_25", format_batch([
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c: 25 if (r + c) % 2 == 0 else -25)),
        (25, 25, 1, 1, make_grid(25, 25, lambda r, c: 25 if (r + c) % 2 == 0 else -25)),
        (25, 25, -25, 25, make_grid(25, 25, lambda r, c: 25 if (r + c) % 2 == 0 else -25)),
    ]))
    suite.add("04_structured", "alternating_rows_cols", format_batch([
        (25, 25, -50, 50, make_grid(25, 25, lambda r, c: 25 if r % 2 == 0 else -25)),
        (25, 25, -50, 50, make_grid(25, 25, lambda r, c: 25 if c % 2 == 0 else -25)),
        (25, 25, 0, 0, make_grid(25, 25, lambda r, c: 24 if r % 2 == 0 else -24)),
    ]))
    suite.add("04_structured", "diagonal_ridge", format_batch([
        (25, 25, 100, 625, make_grid(25, 25, lambda r, c: 25 if r == c else -25)),
        (25, 25, 625, 625, make_grid(25, 25, lambda r, c: 25 if r + c == 24 else -25)),
    ]))

    suite.add("05_adversarial", "dense_parity_shift", format_batch([
        (25, 25, -1, 1, make_grid(25, 25, lambda r, c: 2 * ((r * 7 + c * 11) % 25 - 12))),
        (25, 25, 1, 1, make_grid(25, 25, lambda r, c: 2 * ((r * 7 + c * 11) % 25 - 12))),
        (25, 25, 0, 0, make_grid(25, 25, lambda r, c: 2 * ((r * 7 + c * 11) % 25 - 12))),
    ]))
    suite.add("05_adversarial", "word_boundary_shifts", format_batch([
        (25, 25, 60, 68, make_grid(25, 25, lambda r, c: 25 if c % 3 == 0 else -25)),
        (25, 25, -68, -60, make_grid(25, 25, lambda r, c: -25 if c % 3 == 0 else 25)),
        (25, 25, 125, 130, make_grid(25, 25, lambda r, c: (c * 5 + r * 3) % 51 - 25)),
        (25, 25, -130, -125, make_grid(25, 25, lambda r, c: (c * 5 + r * 3) % 51 - 25)),
    ]))
    suite.add("05_adversarial", "single_hit_in_full_span", format_batch([
        (25, 25, 625, 625, make_grid(25, 25, lambda r, c: 25 if (r == 0 and c == 12) or abs(c - 12) == r else -25)),
        (25, 25, -625, -625, make_grid(25, 25, lambda r, c: -25 if c == 12 else 25)),
        (25, 25, 0, 0, make_grid(25, 25, lambda r, c: 1 if r == 24 and c == 24 else 25)),
    ]))

    suite.random_cases(make_random_batch, seeds=36, per_seed=10)

    all_2x2 = []
    for vals in itertools.product((-25, 25), repeat=4):
        grid = [[vals[0], vals[1]], [vals[2], vals[3]]]
        all_2x2.append((2, 2, -1000, 999, grid))
    suite.add("07_exhaustive", "all_2x2_a", format_batch(all_2x2[:8]))
    suite.add("07_exhaustive", "all_2x2_b", format_batch(all_2x2[8:]))

    gap_grid = [[1, -1], [0, 0]]
    all_windows = []
    for low_bound in range(-2, 3):
        for high_bound in range(low_bound, 3):
            all_windows.append((2, 2, low_bound, high_bound, gap_grid))
    suite.add("07_exhaustive", "all_windows_a", format_batch(all_windows[:8]))
    suite.add("07_exhaustive", "all_windows_b", format_batch(all_windows[8:]))

    suite.add("08_max_input", "exact_25183_bytes", format_batch([
        (25, 25, -1000, -1000, make_grid(25, 25, lambda r, c, k=k: -10 - (r + c + k) % 16))
        for k in range(10)
    ]))
    suite.add("08_max_input", "wide_ab_max_grid", format_batch([
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c, k=k: -10 - (r * 3 + c + k) % 16))
        for k in range(10)
    ]))

    suite.add("09_max_output", "all_neg_625_100b", format_batch([
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c: -25))
        for _ in range(10)
    ]))
    suite.add("09_max_output", "all_pos_625_90b", format_batch([
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c: 25))
        for _ in range(10)
    ]))

    suite.add("10_format", "blank_lines", "2\n\n3 3\n\n5 10\n2 5 10\n-1 -10 3\n-3 6 -2\n\n\n2 3\n8 11\n2 5 10\n-1 -10 2\n")
    suite.add("10_format", "extra_spaces", "  2  \n  3   3 \n 5    10\n  2  5   10 \n-1  -10   3\n -3   6  -2 \n 2  3\n 8   11\n 2  5  10\n -1  -10  2  \n")
    suite.add("10_format", "compact_tokens", "2 3 3 5 10 2 5 10 -1 -10 3 -3 6 -2 2 3 8 11 2 5 10 -1 -10 2\n")

    suite.add("11_state", "repeated_identical", format_batch([
        (4, 4, -5, 10, [[1, -2, 3, -4], [5, -6, 7, -8], [-1, 2, -3, 4], [-5, 6, -7, 8]])
        for _ in range(10)
    ]))
    suite.add("11_state", "mixed_sizes_and_no", format_batch([
        (25, 25, -625, 625, make_grid(25, 25, lambda r, c: 25 if c % 2 == 0 else -25)),
        (1, 1, 5, 5, [[0]]),
        (3, 3, -1000, -900, [[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
        (2, 2, 0, 0, [[25, -25], [-25, 25]]),
        (25, 1, 625, 625, make_grid(25, 1, lambda r, c: 25)),
        (1, 25, -25, -25, [[-25] * 25]),
        (4, 4, 1, 1, make_grid(4, 4, lambda r, c: 2)),
        (2, 3, -2, 2, [[-1, 0, 1], [1, 0, -1]]),
        (25, 25, -625, -625, make_grid(25, 25, lambda r, c: -25)),
        (1, 1, 0, 0, [[0]]),
    ]))

    suite.add("12_numeric", "exact_bounds_miss", format_batch([
        (25, 25, -1000, -626, make_grid(25, 25, lambda r, c: -25)),
        (25, 25, 626, 999, make_grid(25, 25, lambda r, c: 25)),
        (25, 25, -625, -625, make_grid(25, 25, lambda r, c: -25)),
        (25, 25, 625, 625, make_grid(25, 25, lambda r, c: 25)),
    ]))
    suite.add("12_numeric", "sign_flipping_zero_cross", format_batch([
        (25, 25, -25, 25, make_grid(25, 25, lambda r, c: -25 if r % 2 == 0 else 25)),
        (24, 24, -1, 1, make_grid(24, 24, lambda r, c: -25 if r % 2 == 0 else 25)),
        (25, 2, 0, 0, make_grid(25, 2, lambda r, c: -25 if r % 2 == 0 else 25)),
    ]))
    suite.add("12_numeric", "negative_only_range", format_batch([
        (25, 25, -625, -1, make_grid(25, 25, lambda r, c: -10 - (r + c) % 16)),
        (25, 25, -300, -250, make_grid(25, 25, lambda r, c: -10 - (r + c) % 16)),
    ]))

    suite.add("13_long_run", "max_dense_a", format_batch([
        (25, 25, -625, 625, make_grid(25, 25, lambda r, c, k=k: ((r * 17 + c * 31 + k * 13) % 51) - 25))
        for k in range(10)
    ]))
    suite.add("13_long_run", "max_dense_b", format_batch([
        (25, 25, -10, 10, make_grid(25, 25, lambda r, c, k=k: ((r * 23 + c * 19 + k * 7) % 51) - 25))
        for k in range(10)
    ]))

    suite.add("14_extreme", "combined_max_in_out_a", format_batch([
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c: -10 if c == 0 else -25))
        for _ in range(10)
    ]))
    suite.add("14_extreme", "combined_max_in_out_b", format_batch([
        (25, 25, -1000, 999, make_grid(25, 25, lambda r, c, k=k: -10 if c < 10 else (-25 if c >= 15 else -10 - (r + c + k) % 16)))
        for k in range(10)
    ]))

    suite.add("15_envelope", "no_trailing_nl", "2\n3 3\n5 10\n2 5 10\n-1 -10 3\n-3 6 -2\n2 3\n8 11\n2 5 10\n-1 -10 2", raw=True)
    suite.add("15_envelope", "crlf_lines", "2\r\n3 3\r\n5 10\r\n2 5 10\r\n-1 -10 3\r\n-3 6 -2\r\n2 3\r\n8 11\r\n2 5 10\r\n-1 -10 2\r\n", raw=True)
    suite.add("15_envelope", "tabs_and_leading_zeros", "002\t003\t003\n05\t010\n02\t005\t010\n-01\t-010\t03\n-003\t06\t-02\n002\t003\n008\t011\n002\t005\t010\n-01\t-010\t002\n", raw=True)
    suite.add("15_envelope", "blank_and_trailing_ws", "\n   \n\t2\t \n3 3 \n5 10\t\n2 5 10\n-1 -10 3\n-3 6 -2\n \t \n2 3\n8 11\n2 5 10\n-1 -10 2 \t  \n   \n", raw=True)

    suite.skip("16_recursion", "Statement bounds M <= 25 rows with fixed three-neighbor transitions solved iteratively without recursion.")
    suite.skip("17_memory", "Grid limits M <= 25 and N <= 25 cap reachable sums at 1251 values, so total DP state fits inside 8 KB.")
    suite.skip("18_precision", "All potion values Vij and health bounds A, B are exact integers with no floating point or rounding.")
    suite.skip("19_collision", "Reachable health sums span integer interval [-625, 625] indexed directly in a fixed bitset without hashing.")

    suite.add("20_heuristic_trap", "interior_only_hit", format_batch([
        (3, 3, 0, 0, [[2, 0, -2], [-2, 10, 2], [0, -10, 0]]),
        (3, 3, 0, 0, [[-25, 0, 25], [-25, 25, 25], [25, -25, 25]]),
        (4, 3, 5, 5, [[10, 0, -10], [10, 5, -10], [-10, 0, 10], [-5, 0, 5]]),
    ]))
    suite.add("20_heuristic_trap", "parity_gap_miss", format_batch([
        (25, 25, 1, 1, make_grid(25, 25, lambda r, c: 2 if (r + c) % 2 == 0 else -2)),
        (25, 25, -1, -1, make_grid(25, 25, lambda r, c: 2 if (r + c) % 2 == 0 else -2)),
        (10, 10, 0, 0, make_grid(10, 10, lambda r, c: 2 if (r + c) % 2 == 0 else -2)),
    ]))
    suite.add("20_heuristic_trap", "greedy_fails_narrow_target", format_batch([
        (5, 3, 1, 1, [
            [10, 0, -10],
            [10, 0, -10],
            [10, 0, -10],
            [10, 0, -10],
            [1, 10, -1],
        ]),
        (5, 3, 0, 0, [
            [25, 1, -25],
            [-25, 0, 25],
            [25, -1, -25],
            [-25, 0, 25],
            [25, 0, -25],
        ]),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, "
          f"max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
