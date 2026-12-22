#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "ROOKS"
SAMPLE = "3\n0 1 4\n3 0 2\n1 4 1\n"
MAX_CELL = 999
MAX_INPUT_BYTES = 360000
MAX_OUTPUT_BYTES = 8
BRUTE_LIMIT = 40
NEGATIVE_INFINITY = -10 ** 18


def parse_board(text):
    numbers = list(map(int, text.split()))
    size = numbers[0]
    return size, numbers[1:1 + size * size]


def row_col_sums(size, flat):
    row_sum = [0] * size
    col_sum = [0] * size
    for row in range(size):
        for col in range(size):
            value = flat[row * size + col]
            row_sum[row] += value
            col_sum[col] += value
    return row_sum, col_sum


def brute_answer(size, flat):
    row_sum, col_sum = row_col_sums(size, flat)
    best = -1
    for first in range(size * size):
        r1, c1 = divmod(first, size)
        for second in range(first + 1, size * size):
            r2, c2 = divmod(second, size)
            if r1 == r2:
                total = (row_sum[r1] + col_sum[c1] + col_sum[c2]
                         - 2 * flat[r1 * size + c1] - 2 * flat[r1 * size + c2])
            elif c1 == c2:
                total = (col_sum[c1] + row_sum[r1] + row_sum[r2]
                         - 2 * flat[r1 * size + c1] - 2 * flat[r2 * size + c1])
            else:
                total = (row_sum[r1] + row_sum[r2] + col_sum[c1] + col_sum[c2]
                         - 2 * flat[r1 * size + c1] - 2 * flat[r2 * size + c2]
                         - flat[r1 * size + c2] - flat[r2 * size + c1])
            if total > best:
                best = total
    return best


def top_two(values):
    best = NEGATIVE_INFINITY
    second = NEGATIVE_INFINITY
    index = -1
    for position, value in enumerate(values):
        if value > best:
            second = best
            best = value
            index = position
        elif value > second:
            second = value
    return best, index, second


def fast_answer(size, flat):
    row_sum, col_sum = row_col_sums(size, flat)
    best = -1
    for row in range(size):
        offset = row * size
        weights = [col_sum[col] - 2 * flat[offset + col] for col in range(size)]
        top, _, next_top = top_two(weights)
        best = max(best, row_sum[row] + top + next_top)
    for col in range(size):
        weights = [row_sum[row] - 2 * flat[row * size + col] for row in range(size)]
        top, _, next_top = top_two(weights)
        best = max(best, col_sum[col] + top + next_top)
    for first in range(size - 1):
        first_offset = first * size
        for second in range(first + 1, size):
            second_offset = second * size
            p_values = [col_sum[col] - 2 * flat[first_offset + col]
                        - flat[second_offset + col] for col in range(size)]
            q_values = [col_sum[col] - 2 * flat[second_offset + col]
                        - flat[first_offset + col] for col in range(size)]
            p_best, p_index, p_second = top_two(p_values)
            q_best, q_index, q_second = top_two(q_values)
            if p_index != q_index:
                paired = p_best + q_best
            else:
                paired = max(p_best + q_second, p_second + q_best)
            best = max(best, row_sum[first] + row_sum[second] + paired)
    return best


def oracle(text):
    size, flat = parse_board(text)
    if size <= BRUTE_LIMIT:
        answer = brute_answer(size, flat)
    else:
        answer = fast_answer(size, flat)
    return f"{answer}\n"


def render(size, flat):
    lines = [str(size)]
    for row in range(size):
        lines.append(" ".join(str(flat[row * size + col]) for col in range(size)))
    return "\n".join(lines) + "\n"


def uniform_board(size, value):
    return [value] * (size * size)


def random_block(rng, per_seed):
    size = rng.randint(3, 30)
    ceiling = rng.choice([1, 9, MAX_CELL])
    flat = [rng.randint(0, ceiling) for _ in range(size * size)]
    return render(size, flat)


def exhaustive_boards():
    for mask in range(3 ** 4):
        value = mask
        digits = []
        for _ in range(4):
            digits.append(value % 3)
            value //= 3
        yield f"all_2x2_{mask}", render(2, digits)


def main():
    assert oracle(SAMPLE) == "15\n"
    assert brute_answer(2, [1, 2, 1, 2]) == 4
    cross_check = random.Random(99)
    for _ in range(80):
        size = cross_check.randint(2, 7)
        flat = [cross_check.randint(0, MAX_CELL) for _ in range(size * size)]
        assert brute_answer(size, flat) == fast_answer(size, flat), (size, flat)

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "two_by_two_single", render(2, [9, 0, 0, 0]))
    suite.add("02_tiny", "two_by_two_off_diagonal", render(2, [0, 9, 9, 0]))
    suite.add("02_tiny", "two_by_two_same_column", render(2, [5, 0, 7, 0]))
    suite.add("02_tiny", "three_by_three_zero", render(3, uniform_board(3, 0)))
    suite.add("02_tiny", "three_by_three_single", render(3, [0, 0, 0, 0, 999, 0, 0, 0, 0]))

    suite.add("03_boundary", "smallest_with_max_cell", render(2, [MAX_CELL, 0, 0, 0]))
    suite.add("03_boundary", "smallest_all_max", render(2, uniform_board(2, MAX_CELL)))
    suite.add("03_boundary", "largest_all_zero", render(300, uniform_board(300, 0)))
    suite.add("03_boundary", "largest_one_cell", render(300, [1] + [0] * (300 * 300 - 1)))

    suite.add("04_structured", "rows_increasing", render(8, list(range(64))))
    suite.add("04_structured", "rows_decreasing", render(8, list(range(63, -1, -1))))
    suite.add("04_structured", "all_equal", render(8, uniform_board(8, 7)))
    suite.add("04_structured", "alternating", render(9, [MAX_CELL if (row + col) % 2 else 0
                                                       for row in range(9) for col in range(9)]))
    suite.add("04_structured", "clustered", render(10, [0 if index % 10 < 5 else 900
                                                       for index in range(100)]))
    suite.add("04_structured", "duplicate_rows", render(6, [1, 2, 3, 4, 5, 6] * 6))

    spike = [0] * (60 * 60)
    for row in range(60):
        spike[row * 60] = MAX_CELL
    suite.add("05_adversarial", "single_spike_column", render(60, spike))
    ridge = [0] * (80 * 80)
    for row in range(80):
        ridge[row * 80 + (row % 80)] = MAX_CELL
        ridge[row * 80 + ((row + 1) % 80)] = MAX_CELL - 1
    suite.add("05_adversarial", "moving_ridge", render(80, ridge))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_boards)

    max_rng = random.Random(8080)
    max_input_flat = [max_rng.randint(100, MAX_CELL) for _ in range(300 * 300)]
    suite.add("08_max_input", "full_three_digit", render(300, max_input_flat))

    max_output_flat = uniform_board(300, MAX_CELL)
    max_output_flat[0] = 0
    suite.add("09_max_output", "full_max_values", render(300, max_output_flat))

    base = [2, 5, 1, 4, 0, 7, 8, 3, 6]
    plain = render(3, base)
    suite.add("10_format", "extra_spaces",
              " 3 \n 2  5  1 \n 4 0 7 \n 8 3 6 \n")
    suite.add("10_format", "tabs", plain.replace(" ", "\t"))
    suite.add("10_format", "carriage_returns", plain.replace("\n", "\r\n"))
    suite.add("10_format", "blank_lines", "\n" + plain.replace("\n", "\n\n"))
    suite.add("10_format", "trailing_spaces",
              "\n".join(line + "   " for line in plain.splitlines()) + "\n")

    suite.add("11_state", "repeated_row", render(6, [7, 1, 4] * 2 * 6))
    suite.add("11_state", "alternating_rows", render(8, ([9] * 8 + [0] * 8) * 4))
    suite.add("11_state", "repeated_block",
              render(10, ([1, 2, 3, 4, 5] * 2 + [5, 4, 3, 2, 1] * 2) * 10))

    suite.add("12_numeric", "large_checker",
              render(300, [MAX_CELL if (row + col) % 2 else MAX_CELL - 1
                           for row in range(300) for col in range(300)]))
    suite.add("12_numeric", "large_low_corner",
              render(300, [MAX_CELL if row >= 298 and col >= 298 else 0
                           for row in range(300) for col in range(300)]))

    suite.add("13_long_run", "full_product_pattern",
              render(300, [(row * col) % 1000 for row in range(300) for col in range(300)]))

    suite.add("14_extreme", "all_max_cells", render(300, uniform_board(300, MAX_CELL)))

    suite.add("15_envelope", "no_trailing_newline", "2\n1 2\n3 4", raw=True)
    suite.add("15_envelope", "leading_zeros", "002\n001 002\n003 004\n")
    suite.add("15_envelope", "tabs_and_crlf", "2\r\n\t1\t2\r\n\t3\t4\r\n")
    suite.add("15_envelope", "trailing_spaces", "2\n1 2   \n3 4   \n")
    suite.add("15_envelope", "blank_separators", "\n\n2\n\n1 2\n\n3 4\n\n")
    suite.add("15_envelope", "huge_token",
              "2\n" + "0" * 40 + "2 1\n3 4\n")

    suite.add("17_memory", "full_board_allocation",
              render(300, [(row + col) % 1000 for row in range(300) for col in range(300)]))

    suite.add("20_heuristic_trap", "same_column_wins", render(2, [1, 3, 1, 3]))
    suite.add("20_heuristic_trap", "same_row_wins", render(2, [1, 1, 3, 3]))
    suite.add("20_heuristic_trap", "independent_best_lines",
              render(3, [9, 9, 0, 9, 0, 9, 0, 9, 9]))

    suite.skip("16_recursion",
               "The solution scans the board with flat row and column loops, and the statement describes no recursive structure.")
    suite.skip("18_precision",
               "All board values are non-negative integers and the answer is an exact integer sum, so the statement has no floating-point values.")
    suite.skip("19_collision",
               "The arrays are indexed by row and column positions, so the solution uses no hash container that could collide.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
