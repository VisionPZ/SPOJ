from fractions import Fraction
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_VALUE = 1_000_000
MAX_DIM = 500
MAX_CASES = 10
MAX_INPUT_BYTES = MAX_CASES * (len("500 500\n") + MAX_DIM * MAX_DIM * 8) + len("10\n")
MAX_OUTPUT_BYTES = MAX_CASES * len("749500000.000000\n")


def format_exact_scaled(numerator, shift):
    scaled = numerator * 1_000_000
    quotient, remainder = divmod(scaled, 1 << shift)
    half = 1 << (shift - 1)
    if remainder > half or (remainder == half and (quotient & 1) == 1):
        quotient += 1
    whole, frac = divmod(quotient, 1_000_000)
    return f"{whole}.{frac:06d}"


def format_fraction(value):
    scaled = value * 1_000_000
    quotient, remainder = divmod(scaled.numerator, scaled.denominator)
    twice_rem = remainder * 2
    if twice_rem > scaled.denominator or (twice_rem == scaled.denominator and (quotient & 1) == 1):
        quotient += 1
    whole, frac = divmod(quotient, 1_000_000)
    return f"{whole}.{frac:06d}"


def oracle_fraction_memo(grid):
    rows = len(grid)
    cols = len(grid[0])
    memo = {(rows - 1, cols - 1): Fraction(grid[rows - 1][cols - 1])}

    def visit(row, col):
        key = (row, col)
        if key in memo:
            return memo[key]
        options = []
        if col + 1 < cols:
            options.append(visit(row, col + 1))
        if row + 1 < rows:
            options.append(visit(row + 1, col))
        if row + 1 < rows and col + 1 < cols:
            options.append(visit(row + 1, col + 1))
        best = Fraction(grid[row][col]) + (min(options) + max(options)) / 2
        memo[key] = best
        return best

    return format_fraction(visit(0, 0))


def oracle_uniform(rows, cols, value):
    dr = rows - 1
    dc = cols - 1
    twice_steps = 2 + max(dr, dc) + dr + dc
    return format_exact_scaled(value * twice_steps, 1)


def oracle_antidiag_exact(grid):
    rows = len(grid)
    cols = len(grid[0])
    shift = rows + cols - 2
    cur = {(rows - 1, cols - 1): grid[rows - 1][cols - 1] << shift}
    for diag_sum in range(rows + cols - 3, -1, -1):
        nxt = {}
        row_lo = max(0, diag_sum - (cols - 1))
        row_hi = min(rows - 1, diag_sum)
        if diag_sum == rows + cols - 3:
            for row in range(row_lo, row_hi + 1):
                col = diag_sum - row
                nxt[(row, col)] = (grid[row][col] << shift) + cur[(rows - 1, cols - 1)]
        else:
            for row in range(row_lo, row_hi + 1):
                col = diag_sum - row
                if row == rows - 1:
                    follow = cur[(row, col + 1)]
                elif col == cols - 1:
                    follow = cur[(row + 1, col)]
                else:
                    east = cur[(row, col + 1)]
                    south = cur[(row + 1, col)]
                    diag = prev[(row + 1, col + 1)]
                    lo = east if east < south else south
                    if diag < lo:
                        lo = diag
                    hi = east if east > south else south
                    if diag > hi:
                        hi = diag
                    follow = (lo + hi) >> 1
                nxt[(row, col)] = (grid[row][col] << shift) + follow
        prev = cur
        cur = nxt
    return format_exact_scaled(cur[(0, 0)], shift)


def oracle_grid(grid):
    rows = len(grid)
    cols = len(grid[0])
    first = grid[0][0]
    if all(cell == first for row in grid for cell in row):
        return oracle_uniform(rows, cols, first)
    if rows * cols <= 144:
        return oracle_fraction_memo(grid)
    return oracle_antidiag_exact(grid)


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    outputs = []
    for _ in range(case_count):
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        grid = []
        for _ in range(rows):
            row = [int(tok) for tok in tokens[pos:pos + cols]]
            pos += cols
            grid.append(row)
        outputs.append(oracle_grid(grid))
    return "\n".join(outputs) + "\n"


def check_oracle_asserts():
    assert oracle_fraction_memo([[1, 2, 2], [3, 5, 1]]) == "8.250000"
    assert oracle_uniform(2, 2, 1) == "2.500000"
    assert oracle_uniform(5, 7, MAX_VALUE) == oracle_fraction_memo(
        [[MAX_VALUE] * 7 for _ in range(5)]
    )
    assert oracle_antidiag_exact([[1, 2, 2], [3, 5, 1]]) == "8.250000"
    assert oracle_uniform(MAX_DIM, MAX_DIM, MAX_VALUE) == "749500000.000000"
    tie_even = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 0]]
    assert oracle_fraction_memo(tie_even) == oracle_antidiag_exact(tie_even)
    frac_128 = Fraction(1, 128)
    frac_3_128 = Fraction(3, 128)
    assert format_fraction(frac_128) == "0.007812"
    assert format_fraction(frac_3_128) == "0.023438"
    assert oracle_fraction_memo(make_tie_128_grid(1)) == "0.007812"
    assert oracle_fraction_memo(make_tie_128_grid(3)) == "0.023438"
    assert oracle_fraction_memo(make_tie_128_grid(5)) == "0.039062"
    assert oracle_fraction_memo(make_tie_128_grid(7)) == "0.054688"


def format_case(grid):
    rows = len(grid)
    cols = len(grid[0])
    lines = [f"{rows} {cols}"]
    for row in grid:
        lines.append(" ".join(str(v) for v in row))
    return "\n".join(lines)


def format_cases(grids):
    parts = [str(len(grids))]
    for grid in grids:
        parts.append(format_case(grid))
    return "\n".join(parts) + "\n"


def make_uniform_text(rows, cols, value, case_count=1):
    line = " ".join([str(value)] * cols) + "\n"
    block = f"{rows} {cols}\n" + line * rows
    return f"{case_count}\n" + block * case_count


def make_rand_block(rng, per_seed):
    grids = []
    cells_generated = 0
    while len(grids) < MAX_CASES and (cells_generated < per_seed or len(grids) < 2):
        rows = rng.randint(2, 12)
        cols = rng.randint(2, 12)
        mode = rng.randint(0, 3)
        if mode == 0:
            high = 5
        elif mode == 1:
            high = 100
        elif mode == 2:
            high = 10_000
        else:
            high = MAX_VALUE
        grid = [[rng.randint(0, high) for _ in range(cols)] for _ in range(rows)]
        grids.append(grid)
        cells_generated += rows * cols
    while len(grids) < MAX_CASES:
        rows = rng.randint(2, 6)
        cols = rng.randint(2, 6)
        grid = [[rng.randint(0, MAX_VALUE) for _ in range(cols)] for _ in range(rows)]
        grids.append(grid)
    return format_cases(grids)


def make_exhaustive_2x2():
    items = []
    for mask in range(16):
        grid = [
            [(mask >> 3) & 1, (mask >> 2) & 1],
            [(mask >> 1) & 1, mask & 1],
        ]
        items.append((f"bin{mask:02d}", format_cases([grid])))
    return items


def build_max_input():
    parts = [f"{MAX_CASES}\n"]
    high_line_a = ("1000000 " * 499 + "1000000\n")
    high_line_b = ("1000000 " * 450 + " ".join(str(900000 + i) for i in range(50)) + "\n")
    for case_idx in range(MAX_CASES):
        parts.append(f"{MAX_DIM} {MAX_DIM}\n")
        for row_idx in range(MAX_DIM):
            if (row_idx + case_idx) % 4 == 0:
                parts.append(high_line_b)
            else:
                parts.append(high_line_a)
    return "".join(parts)


def build_long_run():
    parts = [f"{MAX_CASES}\n"]
    for case_idx in range(MAX_CASES):
        parts.append(f"{MAX_DIM} {MAX_DIM}\n")
        row_even = " ".join(str((case_idx + col) % 10) for col in range(MAX_DIM)) + "\n"
        row_odd = " ".join(str((case_idx + 9 - col) % 10) for col in range(MAX_DIM)) + "\n"
        for row_idx in range(MAX_DIM):
            parts.append(row_even if row_idx % 2 == 0 else row_odd)
    return "".join(parts)


def make_tie_128_grid(val):
    grid = [[0] * 9 for _ in range(2)]
    grid[0][7] = val
    return grid


def build_precision_exact_ties():
    return format_cases([
        make_tie_128_grid(1),
        make_tie_128_grid(3),
        make_tie_128_grid(5),
        make_tie_128_grid(7),
        [[1, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 1]],
    ])


def main():
    check_oracle_asserts()
    suite = Suite(
        "INS14E",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n2 3\n1 2 2\n3 5 1\n")

    suite.add("02_tiny", "tiny_zeros", format_cases([[[0, 0], [0, 0]], [[0, 0, 0], [0, 0, 0]]]))
    suite.add("02_tiny", "tiny_ones", format_cases([[[1, 1], [1, 1]], [[1, 1], [1, 1], [1, 1]]]))
    suite.add("02_tiny", "2x2_corners", format_cases([
        [[1, 0], [0, 0]],
        [[0, 1], [0, 0]],
        [[0, 0], [1, 0]],
        [[0, 0], [0, 1]],
    ]))
    suite.add("02_tiny", "2x3_and_3x2", format_cases([
        [[0, 1, 2], [3, 4, 5]],
        [[5, 4], [3, 2], [1, 0]],
    ]))

    suite.add("03_boundary", "2x2_max_val", format_cases([[[MAX_VALUE, MAX_VALUE], [MAX_VALUE, MAX_VALUE]]]))
    suite.add("03_boundary", "2x500_max", make_uniform_text(2, MAX_DIM, MAX_VALUE))
    suite.add("03_boundary", "500x2_max", make_uniform_text(MAX_DIM, 2, MAX_VALUE))
    suite.add("03_boundary", "500x500_zeros", make_uniform_text(MAX_DIM, MAX_DIM, 0))
    suite.add("03_boundary", "max_cases_small", format_cases([
        [[i, i + 1], [i + 2, i + 3]] for i in range(MAX_CASES)
    ]))

    suite.add("04_structured", "increasing", format_cases([
        [[r * 10 + c for c in range(10)] for r in range(10)]
    ]))
    suite.add("04_structured", "decreasing", format_cases([
        [[(9 - r) * 10 + (9 - c) for c in range(10)] for r in range(10)]
    ]))
    suite.add("04_structured", "checkerboard", format_cases([
        [[MAX_VALUE if (r + c) % 2 == 0 else 0 for c in range(20)] for r in range(20)]
    ]))
    suite.add("04_structured", "row_stripes", format_cases([
        [[MAX_VALUE if r % 2 == 0 else 0 for c in range(20)] for r in range(20)]
    ]))
    suite.add("04_structured", "col_stripes", format_cases([
        [[MAX_VALUE if c % 2 == 0 else 0 for c in range(20)] for r in range(20)]
    ]))
    suite.add("04_structured", "diag_ridge", format_cases([
        [[MAX_VALUE if r == c else 0 for c in range(25)] for r in range(25)]
    ]))
    suite.add("04_structured", "antidiag_ridge", format_cases([
        [[MAX_VALUE if r + c == 24 else 0 for c in range(25)] for r in range(25)]
    ]))

    suite.add("05_adversarial", "alternating_layers", format_cases([
        [[MAX_VALUE if (r + c) % 3 == 0 else (500_000 if (r + c) % 3 == 1 else 0) for c in range(60)] for r in range(60)]
    ]))
    suite.add("05_adversarial", "wide_spread_border", format_cases([
        [[MAX_VALUE if (r == 0 or c == 0 or r == 39 or c == 39) else 0 for c in range(40)] for r in range(40)]
    ]))
    suite.add("05_adversarial", "sawtooth_100", format_cases([
        [[((r * 17 + c * 31) % 2) * MAX_VALUE for c in range(100)] for r in range(100)]
    ]))

    suite.random_cases(make_rand_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_2x2)

    suite.add("08_max_input", "max_10x500x500", build_max_input())

    suite.add("09_max_output", "max_10_lines", make_uniform_text(70, 70, MAX_VALUE, case_count=MAX_CASES))

    suite.add(
        "10_format",
        "blank_and_spaces",
        "\n  2  \n\n  2   3  \n  1   2   2  \n\n  3   5   1  \n\n\n   2    2 \n 100   0 \n  50  25 \n",
    )

    suite.add("11_state", "mixed_reset", format_cases([
        [[MAX_VALUE, MAX_VALUE], [MAX_VALUE, MAX_VALUE]],
        [[0, 0], [0, 0]],
        [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
        [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
        [[MAX_VALUE] * 10 for _ in range(10)],
        [[0] * 10 for _ in range(10)],
        [[10, 20], [30, 40]],
        [[10, 20], [30, 40]],
        [[999999, 1], [1, 999999]],
        [[0, 1], [1, 0]],
    ]))

    suite.add("12_numeric", "large_sums_and_edges", format_cases([
        [[MAX_VALUE] * 500, [MAX_VALUE] * 500],
        [[999999, MAX_VALUE], [MAX_VALUE, 999999]],
        [[MAX_VALUE, 0], [0, MAX_VALUE]],
        [[0, MAX_VALUE], [MAX_VALUE, 0]],
    ]))

    suite.add("13_long_run", "ten_500x500_small", build_long_run())

    suite.add("14_extreme", "all_max_10x500x500", make_uniform_text(MAX_DIM, MAX_DIM, MAX_VALUE, case_count=MAX_CASES))

    raw_envelope = (
        "002\r\n"
        "\r\n"
        "  0002\t0003   \r\n"
        "00001\t000002  00002\t\r\n"
        "\t  \r\n"
        "0003   0005\t0001  \r\n"
        "   \r\n"
        "002\t002\r\n"
        "0000000\t1000000\r\n"
        "0500000  0000001"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_nl", raw_envelope, raw=True)

    suite.skip(
        "16_recursion",
        "Iterative bottom-up DP sweeps the 500x500 grid in two nested loops with zero recursion depth, and the statement bounds M and N to at most 500.",
    )

    suite.add("17_memory", "single_500x500_full", make_uniform_text(MAX_DIM, MAX_DIM, 999999, case_count=1))

    suite.add("18_precision", "exact_half_ties", build_precision_exact_ties())
    rng_42 = random.Random(42)
    rand_max_500 = [[rng_42.randint(0, MAX_VALUE) for _ in range(MAX_DIM)] for _ in range(MAX_DIM)]
    suite.add("18_precision", "float64_ulp_flip_500", format_cases([rand_max_500]))
    suite.add("18_precision", "magnitude_cliff", format_cases([
        [[MAX_VALUE if (r == 0 and c == 0) else (1 if (r + c) % 2 == 0 else 0) for c in range(30)] for r in range(30)]
    ]))

    suite.skip(
        "19_collision",
        "The payoff matrix cells are indexed directly by integer row and column coordinates in dense arrays with no hashing or key container anywhere.",
    )

    suite.add("20_heuristic_trap", "greedy_immediate_wrong", format_cases([
        [
            [0, 1, 100, 100],
            [2, 100, 100, 100],
            [100, 100, 100, 100],
            [100, 100, 100, 0],
        ],
        [
            [0, 5, 1000],
            [1, 1000, 1000],
            [1000, 0, 0],
        ],
        [
            [1, 10, 1],
            [10, 0, 10],
            [1, 10, 1],
        ],
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, total={report['total_input_bytes']}B in + {report['total_output_bytes']}B out")


if __name__ == "__main__":
    main()
