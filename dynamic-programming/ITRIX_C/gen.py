#!/usr/bin/env python3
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

MAX_T = 50
MAX_M = 15
MAX_AB = 5000
MAX_C = 10**9
MAX_INPUT_BYTES = 3 + MAX_T * (
    3
    + MAX_M * (MAX_M * 4 + (MAX_M - 1) + 1)
    + MAX_M * (MAX_M * 4 + (MAX_M - 1) + 1)
    + MAX_M * (MAX_M * 10 + (MAX_M - 1) + 1)
)
MAX_OUTPUT_BYTES = MAX_T * (len(str(MAX_M * MAX_AB * MAX_C)) + 1)

MASKS_BY_ROW = {}


def get_masks_by_row(size):
    cached = MASKS_BY_ROW.get(size)
    if cached is not None:
        return cached
    layers = [[] for _ in range(size + 1)]
    for mask in range(1 << size):
        layers[mask.bit_count()].append(mask)
    MASKS_BY_ROW[size] = layers
    return layers


def bitmask_dp_max_assignment(size, profit):
    if size == 1:
        return profit[0][0]
    layers = get_masks_by_row(size)
    full_mask = (1 << size) - 1
    dp = [0] * (1 << size)
    for row in range(size):
        row_profit = profit[row]
        for mask in layers[row]:
            base = dp[mask]
            free = full_mask ^ mask
            while free:
                lsb = free & -free
                col = lsb.bit_length() - 1
                next_mask = mask | lsb
                cand = base + row_profit[col]
                if cand > dp[next_mask]:
                    dp[next_mask] = cand
                free ^= lsb
    return dp[full_mask]


def brute_max_assignment(size, profit):
    best = 0
    for perm in itertools.permutations(range(size)):
        total = 0
        for row in range(size):
            total += profit[row][perm[row]]
        if total > best:
            best = total
    return best


def greedy_global_max(size, profit):
    entries = []
    for row in range(size):
        for col in range(size):
            entries.append((profit[row][col], row, col))
    entries.sort(reverse=True)
    used_rows = [False] * size
    used_cols = [False] * size
    total = 0
    for val, row, col in entries:
        if not used_rows[row] and not used_cols[col]:
            used_rows[row] = True
            used_cols[col] = True
            total += val
    return total


def oracle(text):
    tokens = list(map(int, text.split()))
    pos = 0
    test_count = tokens[pos]
    pos += 1
    answers = []
    memo = {}
    for _ in range(test_count):
        size = tokens[pos]
        pos += 1
        cell_count = size * size
        waiters = tokens[pos : pos + cell_count]
        pos += cell_count
        customers = tokens[pos : pos + cell_count]
        pos += cell_count
        prices = tokens[pos : pos + cell_count]
        pos += cell_count
        profit_flat = tuple(
            (waiters[idx] if waiters[idx] < customers[idx] else customers[idx])
            * prices[idx]
            for idx in range(cell_count)
        )
        key = (size, profit_flat)
        ans = memo.get(key)
        if ans is None:
            profit_grid = [
                profit_flat[row * size : (row + 1) * size] for row in range(size)
            ]
            ans = bitmask_dp_max_assignment(size, profit_grid)
            memo[key] = ans
        answers.append(str(ans))
    return "\n".join(answers) + "\n"


def format_case(waiters, customers, prices):
    size = len(waiters)
    lines = [str(size)]
    for matrix in (waiters, customers, prices):
        for row in matrix:
            lines.append(" ".join(str(val) for val in row))
    return "\n".join(lines)


def format_suite(cases):
    return "\n".join([str(len(cases))] + [format_case(a, b, c) for a, b, c in cases]) + "\n"


def verify_oracle():
    assert brute_max_assignment(2, [[4, 10], [3, 2]]) == 13
    assert bitmask_dp_max_assignment(2, [[4, 10], [3, 2]]) == 13
    assert (
        bitmask_dp_max_assignment(
            3, [[1000, 33, 10], [75, 1000, 1000], [100, 50, 39]]
        )
        == 2050
    )
    rng = random.Random(12345)
    for size in range(1, 7):
        for _ in range(5):
            grid = [
                [rng.randint(0, 100) for _ in range(size)] for _ in range(size)
            ]
            assert bitmask_dp_max_assignment(size, grid) == brute_max_assignment(
                size, grid
            )
    assert greedy_global_max(2, [[10, 9], [9, 1]]) == 11
    assert bitmask_dp_max_assignment(2, [[10, 9], [9, 1]]) == 18


def ones(size, value=1):
    return [[value] * size for _ in range(size)]


def perm_price_matrix(size, perm, high_val, low_val=0):
    grid = [[low_val] * size for _ in range(size)]
    for row, col in enumerate(perm):
        grid[row][col] = high_val
    return grid


def build_random_block(rng, per_seed):
    cases = []
    count = min(MAX_T, per_seed)
    for idx in range(count):
        if idx < 2:
            size = MAX_M
        elif idx < 6:
            size = rng.randint(12, 14)
        elif idx < 20:
            size = rng.randint(6, 11)
        else:
            size = rng.randint(1, 8)
        mode = rng.randrange(4)
        if mode == 0:
            waiters = [[rng.randint(1, MAX_AB) for _ in range(size)] for _ in range(size)]
            customers = [[rng.randint(1, MAX_AB) for _ in range(size)] for _ in range(size)]
            prices = [[rng.randint(0, MAX_C) for _ in range(size)] for _ in range(size)]
        elif mode == 1:
            waiters = [[rng.randint(1, 10) for _ in range(size)] for _ in range(size)]
            customers = [[rng.randint(1, 10) for _ in range(size)] for _ in range(size)]
            prices = [[rng.randint(0, 20) for _ in range(size)] for _ in range(size)]
        elif mode == 2:
            waiters = [[rng.randint(4990, MAX_AB) for _ in range(size)] for _ in range(size)]
            customers = [[rng.randint(4990, MAX_AB) for _ in range(size)] for _ in range(size)]
            prices = [[rng.randint(MAX_C - 20, MAX_C) for _ in range(size)] for _ in range(size)]
        else:
            waiters = [[rng.choice((1, 2, 100, MAX_AB)) for _ in range(size)] for _ in range(size)]
            customers = [[rng.choice((1, 2, 100, MAX_AB)) for _ in range(size)] for _ in range(size)]
            prices = [[rng.choice((0, 1, 1000, MAX_C // 2, MAX_C)) for _ in range(size)] for _ in range(size)]
        cases.append((waiters, customers, prices))
    return format_suite(cases)


def build_exhaustive():
    out = []
    binary_2x2 = []
    for mask in range(16):
        prices = [
            [(mask >> 0) & 1, (mask >> 1) & 1],
            [(mask >> 2) & 1, (mask >> 3) & 1],
        ]
        binary_2x2.append((ones(2, 1), ones(2, 1), prices))
    out.append(("bin2x2", format_suite(binary_2x2)))

    asym_2x2 = []
    for mask in range(16):
        waiters = [
            [1 + ((mask >> 0) & 1), 1 + ((mask >> 1) & 1)],
            [1 + ((mask >> 2) & 1), 1 + ((mask >> 3) & 1)],
        ]
        customers = [
            [2 - ((mask >> 0) & 1), 1 + ((mask >> 2) & 1)],
            [1 + ((mask >> 1) & 1), 2 - ((mask >> 3) & 1)],
        ]
        prices = [[3, 5], [7, 2]]
        asym_2x2.append((waiters, customers, prices))
    out.append(("asym2x2", format_suite(asym_2x2)))

    perm_3x3 = []
    for perm in itertools.permutations((0, 1, 2)):
        prices = perm_price_matrix(3, perm, 100, 1)
        perm_3x3.append((ones(3, 2), ones(3, 3), prices))
    out.append(("perm3x3", format_suite(perm_3x3)))

    ternary_2x2_a = []
    ternary_2x2_b = []
    all_2x2_3 = list(itertools.product((0, 1, 2), repeat=4))
    for idx, vals in enumerate(all_2x2_3):
        prices = [[vals[0], vals[1]], [vals[2], vals[3]]]
        entry = ([[1, 2], [2, 1]], [[2, 1], [1, 2]], prices)
        if idx < 41:
            ternary_2x2_a.append(entry)
        else:
            ternary_2x2_b.append(entry)
    out.append(("tern2x2_a", format_suite(ternary_2x2_a)))
    out.append(("tern2x2_b", format_suite(ternary_2x2_b)))
    return out


def main():
    verify_oracle()
    suite = Suite(
        "ITRIX_C",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = (
        "2\n"
        "2\n"
        "1 2\n"
        "3 2\n"
        "3 2\n"
        "1 2\n"
        "4 5\n"
        "3 1\n"
        "3\n"
        "1 1 1\n"
        "1 1 1\n"
        "1 1 1\n"
        "1 1 1\n"
        "1 1 1\n"
        "1 1 1\n"
        "1000 33 10\n"
        "75 1000 1000\n"
        "100 50 39\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "m1_zero", format_suite([(ones(1, 1), ones(1, 1), ones(1, 0))]))
    suite.add("02_tiny", "m1_unit", format_suite([(ones(1, 1), ones(1, 1), ones(1, 1))]))
    suite.add("02_tiny", "m1_asym", format_suite([(ones(1, MAX_AB), ones(1, 1), ones(1, MAX_C))]))
    suite.add("02_tiny", "m2_zeros", format_suite([(ones(2, MAX_AB), ones(2, MAX_AB), ones(2, 0))]))

    suite.add("03_boundary", "m1_max", format_suite([(ones(1, MAX_AB), ones(1, MAX_AB), ones(1, MAX_C))]))
    suite.add("03_boundary", "m15_all_zero_c", format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), ones(MAX_M, 0))]))
    suite.add("03_boundary", "m15_min_a_max_b", format_suite([(ones(MAX_M, 1), ones(MAX_M, MAX_AB), ones(MAX_M, MAX_C))]))
    suite.add("03_boundary", "m15_max_a_min_b", format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, 1), ones(MAX_M, MAX_C))]))
    single_cell = ones(MAX_M, 0)
    single_cell[MAX_M - 1][MAX_M - 1] = MAX_C
    suite.add("03_boundary", "m15_single_nonzero", format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), single_cell)]))
    suite.add(
        "03_boundary",
        "m15_single_diagonal",
        format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), perm_price_matrix(MAX_M, list(range(MAX_M)), MAX_C, 0))]),
    )

    inc_grid = [[row * MAX_M + col for col in range(MAX_M)] for row in range(MAX_M)]
    dec_grid = [[(MAX_M - row) * MAX_M + (MAX_M - col) for col in range(MAX_M)] for row in range(MAX_M)]
    alt_grid = [[MAX_C if (row + col) % 2 == 0 else 0 for col in range(MAX_M)] for row in range(MAX_M)]
    anti_diag = perm_price_matrix(MAX_M, list(reversed(range(MAX_M))), MAX_C, 1)
    block_grid = [[MAX_C if (row < 7 and col < 7) or (row >= 7 and col >= 7) else 1 for col in range(MAX_M)] for row in range(MAX_M)]
    prod_grid = [[(row + 1) * (col + 1) for col in range(MAX_M)] for row in range(MAX_M)]
    suite.add("04_structured", "increasing", format_suite([(ones(MAX_M, 300), ones(MAX_M, 250), inc_grid)]))
    suite.add("04_structured", "decreasing", format_suite([(ones(MAX_M, 300), ones(MAX_M, 250), dec_grid)]))
    suite.add("04_structured", "checkerboard", format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), alt_grid)]))
    suite.add("04_structured", "antidiag", format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), anti_diag)]))
    suite.add("04_structured", "blocks", format_suite([(ones(MAX_M, 1000), ones(MAX_M, 1000), block_grid)]))
    suite.add("04_structured", "multiplication", format_suite([(ones(MAX_M, 100), ones(MAX_M, 100), prod_grid)]))

    col_compete = [[(MAX_C - col * 1000 - row) if col < 3 else (MAX_C // 2 - row * 10 - col) for col in range(MAX_M)] for row in range(MAX_M)]
    near_tie = [[MAX_C - ((row * 7 + col * 11) % 5) for col in range(MAX_M)] for row in range(MAX_M)]
    stair_tie = [[(row * col) % 13 + MAX_C - 20 for col in range(MAX_M)] for row in range(MAX_M)]
    rank_one_a = [[row + 1 for _ in range(MAX_M)] for row in range(MAX_M)]
    rank_one_b = [[col + 1 for col in range(MAX_M)] for _ in range(MAX_M)]
    rank_one_c = [[(row + 1) * (col + 1) * 100000 for col in range(MAX_M)] for row in range(MAX_M)]
    suite.add("05_adversarial", "column_competition", format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), col_compete)]))
    suite.add("05_adversarial", "near_tie_max", format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), near_tie)]))
    suite.add("05_adversarial", "stair_tie", format_suite([(ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), stair_tie)]))
    suite.add("05_adversarial", "rank_one", format_suite([(rank_one_a, rank_one_b, rank_one_c)]))

    suite.random_cases(build_random_block, seeds=32, per_seed=50)

    suite.exhaustive_cases(build_exhaustive)

    max_in_cases = [
        (ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), ones(MAX_M, MAX_C))
        for _ in range(MAX_T)
    ]
    suite.add("08_max_input", "all_max", format_suite(max_in_cases))

    max_out_cases = []
    for idx in range(MAX_T):
        perm = [(col + idx) % MAX_M for col in range(MAX_M)]
        prices = perm_price_matrix(MAX_M, perm, MAX_C, 100_000_000 + idx)
        waiters = [[MAX_AB if col == perm[row] else (MAX_AB - 1 - (row + col) % 3) for col in range(MAX_M)] for row in range(MAX_M)]
        customers = [[MAX_AB if col == perm[row] else (MAX_AB - 1 - (row * 2 + col) % 3) for col in range(MAX_M)] for row in range(MAX_M)]
        max_out_cases.append((waiters, customers, prices))
    suite.add("09_max_output", "max_profit_per_case", format_suite(max_out_cases))

    format_text = (
        "\n\n  2  \n\n"
        "  2 \n"
        "1   2  \n"
        "  3   2\n\n"
        "3  2\n"
        "1  2\n"
        "  4  5 \n"
        "3  1  \n\n\n"
        "3\r\n"
        "1 1 1\r\n1 1 1\r\n1 1 1\r\n"
        "1 1 1\r\n1 1 1\r\n1 1 1\r\n"
        "1000 33 10\r\n75 1000 1000\r\n100 50 39\r\n\n"
    )
    suite.add("10_format", "blank_spaces_crlf", format_text, expected=oracle(format_text), raw=True)

    state_cases = [
        (ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), ones(MAX_M, MAX_C)),
        (ones(1, 1), ones(1, 1), ones(1, 0)),
        (ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), anti_diag),
        (ones(2, 5), ones(2, 4), [[10, 1], [1, 10]]),
        (ones(MAX_M, 1), ones(MAX_M, 1), ones(MAX_M, 0)),
        (ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), ones(MAX_M, MAX_C)),
        (ones(1, 5000), ones(1, 5000), ones(1, 1)),
    ]
    suite.add("11_state", "mixed_sizes_repeat", format_suite(state_cases))

    numeric_cases = [
        (ones(MAX_M, MAX_AB), ones(MAX_M, MAX_AB), [[MAX_C - 1 if row == col else MAX_C - 2 for col in range(MAX_M)] for row in range(MAX_M)]),
        (ones(MAX_M, 1), ones(MAX_M, MAX_AB), [[MAX_C if (row + col) % 3 == 0 else MAX_C - 1 for col in range(MAX_M)] for row in range(MAX_M)]),
        ([[4999 + ((row + col) % 2) for col in range(MAX_M)] for row in range(MAX_M)],
         [[4999 + ((row * col) % 2) for col in range(MAX_M)] for row in range(MAX_M)],
         [[MAX_C - ((row + 2 * col) % 7) for col in range(MAX_M)] for row in range(MAX_M)]),
        (ones(1, 4295), ones(1, 4295), ones(1, MAX_C)),
        (ones(1, 4294), ones(1, 4294), ones(1, MAX_C)),
    ]
    suite.add("12_numeric", "overflow_64bit", format_suite(numeric_cases))

    rng_long = random.Random(20269991)
    long_cases = []
    for _ in range(MAX_T):
        waiters = [[rng_long.randint(1, MAX_AB) for _ in range(MAX_M)] for _ in range(MAX_M)]
        customers = [[rng_long.randint(1, MAX_AB) for _ in range(MAX_M)] for _ in range(MAX_M)]
        prices = [[rng_long.randint(0, MAX_C) for _ in range(MAX_M)] for _ in range(MAX_M)]
        long_cases.append((waiters, customers, prices))
    suite.add("13_long_run", "t50_m15_full_random", format_suite(long_cases))

    rng_ext = random.Random(20268887)
    extreme_cases = []
    for _ in range(MAX_T):
        waiters = [[MAX_AB for _ in range(MAX_M)] for _ in range(MAX_M)]
        customers = [[MAX_AB for _ in range(MAX_M)] for _ in range(MAX_M)]
        prices = [[rng_ext.randint(MAX_C - 99, MAX_C) for _ in range(MAX_M)] for _ in range(MAX_M)]
        extreme_cases.append((waiters, customers, prices))
    suite.add("14_extreme", "combined_maxima", format_suite(extreme_cases))

    env_no_nl = "1\n2\n1 2\n3 2\n3 2\n1 2\n4 5\n3 1"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle(env_no_nl), raw=True)

    env_leading_zeros = (
        "002\t \r\n"
        " \t \r\n"
        "02 \t \r\n"
        "0001\t0002 \r\n"
        "0003   0002\r\n"
        "0003\t0002\r\n"
        "0001\t0002\r\n"
        "0000000004\t0000000005\r\n"
        "0000000003\t0000000001\r\n"
        "  \t  \r\n"
        "001\t\r\n"
        "5000\r\n"
        "5000\r\n"
        "1000000000"
    )
    suite.add("15_envelope", "leading_zeros_tabs_crlf", env_leading_zeros, expected=oracle(env_leading_zeros), raw=True)

    suite.skip(
        "16_recursion",
        "ITRIX_C has M <= 15 and the optimal assignment algorithm and parser are fully iterative with no recursion.",
    )

    rng_mem = random.Random(20267773)
    mem_cases = []
    for _ in range(MAX_T):
        waiters = [[rng_mem.randint(1000, MAX_AB) for _ in range(MAX_M)] for _ in range(MAX_M)]
        customers = [[rng_mem.randint(1000, MAX_AB) for _ in range(MAX_M)] for _ in range(MAX_M)]
        prices = [[rng_mem.randint(100000000, MAX_C) for _ in range(MAX_M)] for _ in range(MAX_M)]
        mem_cases.append((waiters, customers, prices))
    suite.add("17_memory", "t50_m15_distinct", format_suite(mem_cases))

    suite.skip(
        "18_precision",
        "ITRIX_C uses strictly integer waiter counts, customer counts, and prices with exact 64-bit arithmetic and no floating point.",
    )
    suite.skip(
        "19_collision",
        "ITRIX_C uses dense M x M indexed matrices and flat fixed-size arrays with no hash table or hash-based container.",
    )

    trap_global = (ones(2, 1), ones(2, 1), [[10, 9], [9, 1]])
    trap_price = ([[1, 100], [100, 1]], [[1, 100], [100, 1]], [[1000, 20], [20, 1000]])
    trap_row = (ones(3, 1), ones(3, 1), [[100, 90, 1], [95, 1, 1], [1, 1, 1]])
    trap_chain = [[0] * MAX_M for _ in range(MAX_M)]
    for row in range(MAX_M):
        if row == 0:
            trap_chain[row][0] = MAX_C
            trap_chain[row][1] = MAX_C - 1
        elif row == MAX_M - 1:
            trap_chain[row][0] = MAX_C - 1
            trap_chain[row][MAX_M - 1] = 1
        else:
            trap_chain[row][row] = MAX_C - 1
            trap_chain[row][row + 1] = MAX_C - 2
    assert greedy_global_max(MAX_M, trap_chain) < bitmask_dp_max_assignment(MAX_M, trap_chain)
    assert greedy_global_max(2, [[10, 9], [9, 1]]) < bitmask_dp_max_assignment(2, [[10, 9], [9, 1]])
    suite.add(
        "20_heuristic_trap",
        "greedy_counterexamples",
        format_suite([trap_global, trap_price, trap_row, (ones(MAX_M, 100), ones(MAX_M, 100), trap_chain)]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}/{MAX_INPUT_BYTES}, "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}"
    )


if __name__ == "__main__":
    main()
