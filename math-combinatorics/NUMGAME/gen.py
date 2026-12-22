#!/usr/bin/env python3
import math
import random
import sys
from bisect import bisect_left, bisect_right
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "NUMGAME"
MAX_VALUE = 1_000_000

SAMPLE = "3\n5 5 8 8\n11 11 2 2\n1 6 1 6\n"
SAMPLE_OUTPUT = "Case #1: 0\nCase #2: 1\nCase #3: 20\n"


def beatty(index):
    return (index + math.isqrt(5 * index * index)) // 2


FVALUES = [beatty(index) for index in range(MAX_VALUE + 1)]
PREFIX_F = [0] * (MAX_VALUE + 1)
for index in range(1, MAX_VALUE + 1):
    PREFIX_F[index] = PREFIX_F[index - 1] + FVALUES[index]


def count_greater(loop_left, loop_right, bound_left, bound_right):
    if loop_left > loop_right or bound_left > bound_right:
        return 0
    full_end = bisect_right(FVALUES, bound_left - 1) - 1
    zero_start = bisect_left(FVALUES, bound_right)
    total = 0
    finish = min(loop_right, full_end)
    if finish >= loop_left:
        total += (finish - loop_left + 1) * (bound_right - bound_left + 1)
    middle_left = max(loop_left, full_end + 1)
    middle_right = min(loop_right, zero_start - 1)
    if middle_left <= middle_right:
        total += ((middle_right - middle_left + 1) * bound_right
                  - (PREFIX_F[middle_right] - PREFIX_F[middle_left - 1]))
    return total


def winning_count(a1, a2, b1, b2):
    return count_greater(a1, a2, b1, b2) + count_greater(b1, b2, a1, a2)


@lru_cache(maxsize=None)
def first_player_wins(first, second):
    if first > second:
        first, second = second, first
    if first == second:
        return False
    quotient, remainder = divmod(second, first)
    if remainder == 0 or quotient >= 2:
        return True
    return not first_player_wins(remainder, first)


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_total = int(tokens[cursor])
    cursor += 1
    lines = []
    for case_index in range(1, case_total + 1):
        a1 = int(tokens[cursor])
        a2 = int(tokens[cursor + 1])
        b1 = int(tokens[cursor + 2])
        b2 = int(tokens[cursor + 3])
        cursor += 4
        lines.append(f"Case #{case_index}: {winning_count(a1, a2, b1, b2)}")
    return "\n".join(lines) + "\n"


def block(queries):
    return (str(len(queries)) + "\n"
            + "".join(f"{a1} {a2} {b1} {b2}\n" for a1, a2, b1, b2 in queries))


def random_block(rng, per_seed):
    queries = []
    for _ in range(per_seed):
        if rng.random() < 0.5:
            span_a = rng.randint(0, 2000)
            span_b = rng.randint(0, 2000)
            a1 = rng.randint(1, MAX_VALUE - span_a)
            b1 = rng.randint(1, MAX_VALUE - span_b)
            queries.append((a1, a1 + span_a, b1, b1 + span_b))
        else:
            a1 = rng.randint(1, MAX_VALUE)
            a2 = min(MAX_VALUE, a1 + rng.randint(0, 50))
            b1 = rng.randint(1, MAX_VALUE)
            b2 = min(MAX_VALUE, b1 + rng.randint(0, 50))
            queries.append((a1, a2, b1, b2))
    return block(queries)


def exhaustive_rectangles():
    rectangles = []
    for a1 in range(1, 7):
        for a2 in range(a1, 7):
            for b1 in range(1, 7):
                for b2 in range(b1, 7):
                    rectangles.append((a1, a2, b1, b2))
    for start in range(0, len(rectangles), 100):
        chunk = rectangles[start:start + 100]
        yield f"c{start:03d}", block(chunk)


FIBONACCI = [1, 1]
while FIBONACCI[-1] + FIBONACCI[-2] <= MAX_VALUE:
    FIBONACCI.append(FIBONACCI[-1] + FIBONACCI[-2])

KNOWN = [
    ((1, 999, 333, 666), 168757),
    ((1, 333, 666, 999), 111222),
    ((1, 777, 333, 999), 291936),
    ((333, 5555, 77777, 999999), 4816770729),
    ((555, 3333, 99999, 777777), 1883547841),
    ((333, 999999, 7777, 99999), 87222576717),
    ((7, 777777, 9, 999999), 495939647292),
]

assert oracle(SAMPLE) == SAMPLE_OUTPUT
for (a1, a2, b1, b2), expected in KNOWN:
    assert winning_count(a1, a2, b1, b2) == expected, (a1, a2, b1, b2)
for first in range(1, 25):
    for second in range(1, 25):
        assert (winning_count(first, first, second, second) == 1) == first_player_wins(first, second), (first, second)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=8000, max_output_bytes=6000)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_low", block([(1, 1, 1, 1)]))
    suite.add("02_tiny", "single_pair", block([(1, 1, 1, 2)]))
    suite.add("02_tiny", "swapped_pair", block([(1, 2, 1, 1)]))
    suite.add("02_tiny", "two_by_two", block([(1, 1, 2, 2)]))
    suite.add("02_tiny", "diagonal_only", block([(3, 3, 3, 3), (4, 4, 4, 4)]))

    suite.add("03_boundary", "min_against_max", block([(1, 1, MAX_VALUE, MAX_VALUE)]))
    suite.add("03_boundary", "max_against_min", block([(MAX_VALUE, MAX_VALUE, 1, 1)]))
    suite.add("03_boundary", "top_corner", block([(MAX_VALUE, MAX_VALUE, MAX_VALUE, MAX_VALUE)]))
    suite.add("03_boundary", "top_minus_one", block([(MAX_VALUE - 1, MAX_VALUE, MAX_VALUE - 1, MAX_VALUE)]))
    suite.add("03_boundary", "thin_column", block([(1, 1, 1, MAX_VALUE)]))
    suite.add("03_boundary", "thin_row", block([(1, MAX_VALUE, 1, 1)]))

    suite.add("04_structured", "all_equal", block([(7, 7, 7, 7)] * 64))
    suite.add("04_structured", "increasing", block([(index, index + 3, index, index + 3) for index in range(1, 65)]))
    suite.add("04_structured", "decreasing", block([(200 - index, 203 - index, 200 - index, 203 - index) for index in range(1, 65)]))
    suite.add("04_structured", "diagonal_pairs", block([(index, index, index, index) for index in range(1, 65)]))
    suite.add("04_structured", "consecutive_pairs", block([(index, index, index + 1, index + 1) for index in range(1, 65)]))
    suite.add("04_structured", "fibonacci_pairs", block([(FIBONACCI[i], FIBONACCI[i], FIBONACCI[i + 1], FIBONACCI[i + 1]) for i in range(1, 16)]))

    suite.add("05_adversarial", "around_beatty_line",
              block([(index, index, beatty(index), beatty(index)) for index in range(1, 80)]))
    suite.add("05_adversarial", "just_above_beatty",
              block([(index, index, beatty(index) + 1, beatty(index) + 1) for index in range(50, 130)]))
    suite.add("05_adversarial", "just_below_beatty",
              block([(index, index, beatty(index) - 1, beatty(index) - 1) for index in range(130, 210)]))
    suite.add("05_adversarial", "golden_band",
              block([(index, index + 1, beatty(index), beatty(index) + 2) for index in range(200, 280)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_rectangles)

    big_lines = []
    for index in range(250):
        if index % 2 == 0:
            big_lines.append((MAX_VALUE, MAX_VALUE, MAX_VALUE, MAX_VALUE))
        else:
            big_lines.append((MAX_VALUE - 1, MAX_VALUE, MAX_VALUE - 1, MAX_VALUE))
    suite.add("08_max_input", "widest_lines", block(big_lines))

    suite.add("09_max_output", "wide_square",
              block([(1, MAX_VALUE - index, 1, MAX_VALUE - index) for index in range(250)]))

    suite.add("10_format", "extra_spaces",
              " 3 \n 5  5  8  8 \n 11  11  2  2 \n 1  6  1  6 \n")
    suite.add("10_format", "blank_lines",
              "\n3\n\n5 5 8 8\n\n11 11 2 2\n\n1 6 1 6\n\n")
    suite.add("10_format", "carriage_returns",
              "3\r\n5 5 8 8\r\n11 11 2 2\r\n1 6 1 6\r\n")
    suite.add("10_format", "tabs",
              "3\n5\t5\t8\t8\n11\t11\t2\t2\n1\t6\t1\t6\n")
    suite.add("10_format", "mixed_separators",
              "2\n 5 5 8 8 \n\t11 11 2 2\t\n")

    suite.add("11_state", "same_repeated", block([(5, 8, 5, 8)] * 100))
    suite.add("11_state", "alternating", block([(5, 8, 5, 8), (8, 13, 8, 13)] * 60))
    suite.add("11_state", "long_repeat", block([(123456, 123460, 654321, 654325)] * 120))
    suite.add("11_state", "mixed_blocks",
              block([(1, 100, 1, 100), (100, 200, 200, 300), (1, 100, 1, 100), (200, 300, 100, 200)] * 30))

    suite.add("12_numeric", "full_square", block([(1, MAX_VALUE, 1, MAX_VALUE)]))
    suite.add("12_numeric", "full_square_twice", block([(1, MAX_VALUE, 1, MAX_VALUE)] * 2))
    suite.add("12_numeric", "max_corners",
              block([(MAX_VALUE, MAX_VALUE, MAX_VALUE, MAX_VALUE), (1, MAX_VALUE, MAX_VALUE, MAX_VALUE), (MAX_VALUE, MAX_VALUE, 1, MAX_VALUE)]))
    suite.add("12_numeric", "wide_answers",
              block([(1, MAX_VALUE, 1, MAX_VALUE // 2), (MAX_VALUE // 2, MAX_VALUE, 1, MAX_VALUE)]))

    suite.add("13_long_run", "max_ranges_repeated",
              block([(1, MAX_VALUE, MAX_VALUE // 2, MAX_VALUE)] * 250))
    suite.add("14_extreme", "combined_maxima",
              block([(1, MAX_VALUE, 1, MAX_VALUE)] * 250))

    suite.add("15_envelope", "no_trailing_newline",
              "1\n0001 0002 0003 0004", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "2\n000001 000001 000001 000002\n000010 000010 000010 000010\n", raw=True)
    suite.add("15_envelope", "crlf_tabs",
              "1\r\n\t1 1000000\t1 1000000\t\r\n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "2\n1 1 1 1\n\n\n\n2 2 2 2\n", raw=True)
    suite.add("15_envelope", "spaces_at_eof",
              "1\n3 5 4 7   \n   ", raw=True)

    suite.add("17_memory", "many_wide_queries",
              block([(1 + index, MAX_VALUE - index, 1 + index, MAX_VALUE - index) for index in range(200)]))

    suite.skip("16_recursion",
               "The solution walks stored queries in flat loops; the statement defines no recursive structure to nest.")
    suite.skip("18_precision",
               "All arithmetic is exact integer arithmetic, and the golden ratio is handled with an integer square root, so no rounding boundary exists.")
    suite.skip("19_collision",
               "The solution indexes one flat prefix array and uses no hash container, so key collisions cannot occur.")
    suite.add("20_heuristic_trap", "one_step_but_winning",
              block([(3, 3, 5, 5), (4, 4, 7, 7), (7, 7, 12, 12), (11, 11, 19, 19)]))

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
