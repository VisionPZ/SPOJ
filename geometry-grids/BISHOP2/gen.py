#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_SIDE = 1_000_000
MAX_INPUT_BYTES = 2_000_000
MAX_OUTPUT_BYTES = 1_000_000


def build_smallest_prime_factor(limit):
    spf = list(range(limit + 1))
    upper = int(limit ** 0.5)
    for factor in range(2, upper + 1):
        if spf[factor] == factor:
            step = factor
            start = factor * factor
            spf[start:limit + 1:step] = [
                factor if spf[idx] == idx else spf[idx]
                for idx in range(start, limit + 1, step)
            ]
    return spf


SPF = build_smallest_prime_factor(MAX_SIDE)
PAIR_CACHE = {}


def factor_counts(value):
    counts = {}
    current = value
    while current > 1:
        prime = SPF[current]
        exp = 0
        while current % prime == 0:
            current //= prime
            exp += 1
        counts[prime] = exp
    return counts


def factored_gcd(first_span, second_span):
    if first_span > second_span:
        first_span, second_span = second_span, first_span
    key = (first_span, second_span)
    cached = PAIR_CACHE.get(key)
    if cached is not None:
        return cached
    if first_span == 0:
        PAIR_CACHE[key] = second_span
        return second_span
    left_factors = factor_counts(first_span)
    right_factors = factor_counts(second_span)
    common = 1
    for prime, left_exp in left_factors.items():
        right_exp = right_factors.get(prime, 0)
        if right_exp > 0:
            common *= prime ** (left_exp if left_exp < right_exp else right_exp)
    PAIR_CACHE[key] = common
    return common


def solve_pair_oracle(rows, cols):
    return factored_gcd(rows - 1, cols - 1) + 1


def simulate_max_independent_balls(rows, cols):
    row_limit = rows - 1
    col_limit = cols - 1

    def step_ball(row, col, d_row, d_col):
        next_row = row + d_row
        next_col = col + d_col
        if next_row < 0 or next_row > row_limit:
            d_row = -d_row
            next_row = row + d_row
        if next_col < 0 or next_col > col_limit:
            d_col = -d_col
            next_col = col + d_col
        return next_row, next_col, d_row, d_col

    total_cells = rows * cols
    conflicts = [0] * total_cells
    for row in range(rows):
        for col in range(cols):
            start_id = row * cols + col
            for d_row in (-1, 1):
                for d_col in (-1, 1):
                    cur_r, cur_c, cur_dr, cur_dc = row, col, d_row, d_col
                    visited_states = set()
                    while (cur_r, cur_c, cur_dr, cur_dc) not in visited_states:
                        visited_states.add((cur_r, cur_c, cur_dr, cur_dc))
                        other_id = cur_r * cols + cur_c
                        if other_id != start_id:
                            conflicts[start_id] |= 1 << other_id
                            conflicts[other_id] |= 1 << start_id
                        cur_r, cur_c, cur_dr, cur_dc = step_ball(cur_r, cur_c, cur_dr, cur_dc)

    memo = {}

    def search(remaining_mask):
        if remaining_mask == 0:
            return 0
        cached = memo.get(remaining_mask)
        if cached is not None:
            return cached
        scan_mask = remaining_mask
        chosen_cell = -1
        highest_degree = -1
        while scan_mask:
            low_bit = scan_mask & -scan_mask
            cell_id = low_bit.bit_length() - 1
            degree = (conflicts[cell_id] & remaining_mask).bit_count()
            if degree == 0:
                value = 1 + search(remaining_mask ^ low_bit)
                memo[remaining_mask] = value
                return value
            if degree > highest_degree:
                highest_degree = degree
                chosen_cell = cell_id
            scan_mask ^= low_bit
        cell_bit = 1 << chosen_cell
        skip_ans = search(remaining_mask ^ cell_bit)
        take_ans = 1 + search(remaining_mask & ~conflicts[chosen_cell] & ~cell_bit)
        best = take_ans if take_ans > skip_ans else skip_ans
        memo[remaining_mask] = best
        return best

    total_ans = 0
    for parity in (0, 1):
        parity_mask = 0
        for row in range(rows):
            for col in range(cols):
                if (row + col) % 2 == parity:
                    parity_mask |= 1 << (row * cols + col)
        total_ans += search(parity_mask)
    return total_ans


def oracle(text):
    tokens = text.split()
    out_lines = []
    for idx in range(0, len(tokens) - 1, 2):
        rows = int(tokens[idx])
        cols = int(tokens[idx + 1])
        out_lines.append(str(solve_pair_oracle(rows, cols)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_pairs(pairs):
    return "\n".join(f"{rows} {cols}" for rows, cols in pairs) + "\n"


def self_check():
    assert solve_pair_oracle(3, 4) == 2
    assert solve_pair_oracle(2, 2) == 2
    assert solve_pair_oracle(5, 5) == 5
    assert solve_pair_oracle(1_000_000, 1_000_000) == 1_000_000
    assert solve_pair_oracle(999_999, 1_000_000) == 2
    for rows in range(2, 7):
        for cols in range(2, 7):
            assert solve_pair_oracle(rows, cols) == simulate_max_independent_balls(rows, cols)


def make_random_block(rng, count):
    pairs = []
    for idx in range(count):
        bucket = idx % 4
        if bucket == 0:
            rows = rng.randint(2, 40)
            cols = rng.randint(2, 40)
        elif bucket == 1:
            rows = rng.randint(2, 10_000)
            cols = rng.randint(2, 10_000)
        elif bucket == 2:
            step = rng.randint(1, 5_000)
            max_mult = (MAX_SIDE - 1) // step
            rows = step * rng.randint(1, max_mult) + 1
            cols = step * rng.randint(1, max_mult) + 1
        else:
            rows = rng.randint(2, MAX_SIDE)
            cols = rng.randint(2, MAX_SIDE)
        pairs.append((rows, cols))
    return format_pairs(pairs)


def main():
    self_check()
    suite = Suite(
        "BISHOP2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3 4\n2 2\n5 5\n")

    suite.add("02_tiny", "min_boards", format_pairs([
        (2, 2), (2, 3), (3, 2), (3, 3),
        (2, 4), (4, 2), (3, 4), (4, 3),
    ]))
    suite.add("02_tiny", "single_min", "2 2\n")
    suite.add("02_tiny", "small_squares", format_pairs([(k, k) for k in range(2, 10)]))

    suite.add("03_boundary", "extremes", format_pairs([
        (2, 2),
        (2, MAX_SIDE),
        (MAX_SIDE, 2),
        (3, MAX_SIDE),
        (MAX_SIDE, 3),
        (MAX_SIDE, MAX_SIDE),
        (MAX_SIDE - 1, MAX_SIDE),
        (MAX_SIDE, MAX_SIDE - 1),
        (MAX_SIDE - 1, MAX_SIDE - 1),
        (MAX_SIDE - 2, MAX_SIDE),
    ]))
    suite.add("03_boundary", "half_bounds", format_pairs([
        (500_000, 999_999),
        (500_001, 1_000_000),
        (333_334, 1_000_000),
        (333_334, 666_667),
        (2, 999_999),
        (999_999, 2),
    ]))
    suite.add("03_boundary", "single_max", f"{MAX_SIDE} {MAX_SIDE}\n")

    suite.add("04_structured", "equal_and_multiples", format_pairs(
        [(k, k) for k in range(2, 80)] +
        [(k + 1, k * 3 + 1) for k in range(1, 60)] +
        [(k * 5 + 1, k + 1) for k in range(1, 60)]
    ))
    suite.add("04_structured", "powers_of_two_plus_one", format_pairs([
        ((1 << p) + 1, (1 << q) + 1)
        for p in range(0, 20)
        for q in range(0, 20)
        if (1 << p) + 1 <= MAX_SIDE and (1 << q) + 1 <= MAX_SIDE
    ]))
    primes = [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
        997, 9973, 99991, 999983,
    ]
    suite.add("04_structured", "primes_plus_one", format_pairs([
        (p1 + 1, p2 + 1) for p1 in primes for p2 in primes
    ]))
    suite.add("04_structured", "sorted_and_reversed", format_pairs(
        [(k, MAX_SIDE - k + 2) for k in range(2, 120)] +
        [(MAX_SIDE - k + 2, k) for k in range(2, 120)]
    ))

    fibs = [1, 2]
    while fibs[-1] + fibs[-2] < MAX_SIDE:
        fibs.append(fibs[-1] + fibs[-2])
    fib_pairs = [(fibs[idx] + 1, fibs[idx + 1] + 1) for idx in range(len(fibs) - 1)]
    suite.add("05_adversarial", "fibonacci_gcd_chain", format_pairs(
        fib_pairs + [(b, a) for a, b in fib_pairs]
    ))
    suite.add("05_adversarial", "coprime_large_primes", format_pairs([
        (999_984, 999_980),
        (999_962, 999_984),
        (999_954, 999_960),
        (999_932, 999_954),
        (999_918, 999_908),
        (999_980, 999_984),
    ]))
    suite.add("05_adversarial", "trailing_zero_spans", format_pairs([
        ((1 << 19) + 1, (1 << 18) + 1),
        (786_433, 524_289),
        (983_041, 655_361),
        (999_937, 999_425),
        (512_001, 256_001),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("grid_2_to_12", format_pairs([
            (rows, cols) for rows in range(2, 13) for cols in range(2, 13)
        ]))
    ])

    max_input_lines = []
    for idx in range(132_000):
        mode = idx % 3
        if mode == 0:
            max_input_lines.append("1000000 999999\n")
        elif mode == 1:
            max_input_lines.append("999999 1000000\n")
        else:
            max_input_lines.append("832041 514230\n")
    suite.add("08_max_input", "max_bytes_mixed", "".join(max_input_lines), raw=True)

    max_output_lines = [f"{MAX_SIDE - (idx % 2)} {MAX_SIDE - (idx % 2)}\n" for idx in range(140_000)]
    suite.add("09_max_output", "max_output_bytes", "".join(max_output_lines), raw=True)

    suite.add("10_format", "blank_lines_and_spaces", "\n  3   4  \n\n\n   2\t2\n\n  5   5\n\n")
    suite.add("10_format", "crlf_lines", "3 4\r\n2 2\r\n5 5\r\n10 13\r\n", raw=True, expected="2\n2\n5\n4\n")
    suite.add("10_format", "multiple_pairs_per_line", "3 4 2 2 5 5\n10 16 100 199\n")

    repeated_block = [(12, 18), (13, 19), (25, 37), (101, 201), (1000, 1000), (2, 1000000)]
    suite.add("11_state", "repeated_identical", format_pairs(repeated_block * 50))
    suite.add("11_state", "interleaved_reset", format_pairs([
        (1_000_000, 1_000_000), (2, 2),
        (514_230, 832_041), (3, 4),
        (999_999, 999_999), (2, 3),
        (720_721, 360_361), (5, 5),
    ] * 40))

    suite.add("12_numeric", "largest_and_powers", format_pairs([
        (1_000_000, 1_000_000),
        (1_000_000, 999_999),
        (999_999, 999_999),
        (999_998, 999_998),
        (720_721, 960_961),
        (510_511, 510_511),
        (514_230, 832_041),
        (832_041, 514_230),
        (100_001, 1_000_000),
        (100_001, 900_001),
    ]))
    suite.add("12_numeric", "highly_composite_spans", format_pairs([
        (720_721, 720_721),
        (720_721, 360_361),
        (924_001, 720_721),
        (982_801, 997_921),
        (831_601, 665_281),
    ]))

    suite.add("13_long_run", "worst_euclid_repeated", "514230 832041\n" * 125_000, raw=True)

    suite.add("14_extreme", "all_max_combined", "1000000 1000000\n" * 130_000, raw=True)

    suite.add("15_envelope", "no_trailing_newline", "3 4\n2 2\n5 5", raw=True, expected="2\n2\n5\n")
    suite.add("15_envelope", "leading_zeros", "0003 0004\n00002 00002\n0001000000 0001000000\n", raw=True, expected="2\n2\n1000000\n")
    suite.add("15_envelope", "tabs_crlf_trailing_spaces", "  \t 3\t\t4  \r\n\t\r\n  5  5\t\r\n  10   13  ", raw=True, expected="2\n5\n4\n")
    suite.add("15_envelope", "blank_separators_only", "\n \t \n4 7\n \n \t\n10 13\n\t \n", raw=True, expected="4\n4\n")

    suite.skip(
        "16_recursion",
        "The problem computes gcd(n-1, m-1) + 1 iteratively on two independent integers with no tree, graph, or recursive structure in the input.",
    )
    suite.skip(
        "17_memory",
        "The statement specifies only two integers n and m per line with no board matrix or array to store in memory, so auxiliary space is constant plus I/O buffers.",
    )
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers in [2, 10^6] computed by integer division and remainders, with no floating-point numbers or rounding rules.",
    )
    suite.skip(
        "19_collision",
        "The algorithm uses no hash table, map, or set container; each input pair maps directly to gcd(n-1, m-1) + 1 in constant auxiliary space.",
    )

    suite.add("20_heuristic_trap", "wrong_formula_killers", format_pairs([
        (4, 7),
        (7, 10),
        (5, 9),
        (6, 11),
        (10, 16),
        (10, 15),
        (100, 199),
        (101, 201),
        (9, 13),
        (12, 18),
        (15, 22),
        (1000, 1999),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
