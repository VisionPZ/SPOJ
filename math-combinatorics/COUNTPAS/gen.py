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

CODE = "COUNTPAS"
SAMPLE = "2\n6\n-1\n"


def row_count(limit):
    if limit < 2:
        return 0
    total = 0
    row = [1, 1]
    n = 1
    while n * (n - 1) // 2 <= limit:
        for k in range(1, n):
            if row[k] <= limit:
                total += 1
        n += 1
        row = [1] + [row[i - 1] + row[i] for i in range(1, len(row))] + [1]
    if n <= limit:
        total += 2 * (limit - n + 1)
    return total


def incremental_count(limit):
    total = limit - 1
    column = 2
    while (column + 1) * (column + 2) // 2 <= limit:
        value = column + 1
        row = column + 1
        while value <= limit:
            total += 1
            row += 1
            value = value * row // (row - column)
        column += 1
    if limit - 1 >= column:
        total += limit - column
    return total


def count_for(limit):
    if limit <= 5000:
        return row_count(limit)
    return incremental_count(limit)


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == -1:
            break
        lines.append(str(count_for(value)))
    return "\n".join(lines) + "\n"


def case_text(values):
    return "".join(f"{value}\n" for value in values) + "-1\n"


def random_block(rng, per_seed):
    return case_text([rng.randint(2, 10 ** 9) for _ in range(5)])


def exhaustive_inputs():
    return [("two_to_five_hundred", case_text(list(range(2, 501))))]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=1100, max_output_bytes=1100)

    assert oracle(SAMPLE) == "1\n10\n"
    for limit in range(2, 400):
        assert row_count(limit) == incremental_count(limit), limit

    suite.sample(SAMPLE)

    suite.add("02_tiny", "two", case_text([2]))
    suite.add("02_tiny", "three", case_text([3]))
    suite.add("02_tiny", "ten", case_text([10]))

    suite.add("03_boundary", "maximum", case_text([10 ** 9]))
    suite.add("03_boundary", "maximum_minus_one", case_text([10 ** 9 - 1]))

    suite.add("04_structured", "powers_of_ten",
              case_text([10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9]))
    suite.add("04_structured", "binomial_values",
              case_text([3, 6, 10, 15, 21, 28, 36, 45, 55, 66]))
    suite.add("04_structured", "perfect_squares",
              case_text([k * k for k in range(2, 12)]))

    suite.add("05_adversarial", "around_binomial",
              case_text([499500 - 1, 499500, 499500 + 1,
                         1313400 - 1, 1313400, 1313400 + 1]))
    suite.add("05_adversarial", "just_below_power",
              case_text([2 ** 29, 2 ** 29 + 1, 2 ** 30 - 1]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(2048)
    large_values = [rng.randint(10 ** 8, 10 ** 9) for _ in range(100)]
    suite.add("08_max_input", "hundred_values", case_text(large_values))
    suite.add("09_max_output", "hundred_more_values", case_text(large_values[::-1]))

    suite.add("10_format", "extra_spaces", " 2 \n 6 \n -1 \n")
    suite.add("10_format", "tabs", "2\n6\n-1\n".replace("\n", "\t"))
    suite.add("10_format", "carriage_returns", "2\r\n6\r\n-1\r\n")
    suite.add("10_format", "blank_lines", "\n2\n\n6\n\n-1\n")

    suite.add("11_state", "same_twice", case_text([2, 2, 6, 6]))
    suite.add("11_state", "mixed_blocks", case_text([2, 6, 10, 2, 6, 10]))
    suite.add("11_state", "repeat_many", case_text([100] * 20))

    suite.add("12_numeric", "int64_edge", case_text([10 ** 9 - 5]))
    suite.add("12_numeric", "near_int64", case_text([10 ** 9 - 2, 10 ** 9 - 3]))
    suite.add("12_numeric", "one_below_power", case_text([2 ** 30 - 1, 2 ** 30 - 2]))

    suite.add("13_long_run", "repeated_large",
              case_text([10 ** 9, 999999999, 999999937, 2 ** 30] * 10))

    suite.add("14_extreme", "combined_maxima",
              case_text([10 ** 9] * 5 + [999999937] * 5))

    suite.add("15_envelope", "no_trailing_newline", "2\n6\n-1", raw=True)
    suite.add("15_envelope", "leading_zeros", "0002\n0006\n-1\n")
    suite.add("15_envelope", "one_per_line", "\n".join(["2", "6", "10", "-1"]) + "\n")
    suite.add("15_envelope", "crlf_tabs", "2\t\r\n6\t\r\n-1\r\n")
    suite.add("15_envelope", "many_blank_lines", "\n\n\n2\n\n\n6\n\n-1\n\n")

    suite.skip("16_recursion",
               "the counting is a pair of loops over rows and columns; there is no recursion")
    suite.skip("17_memory",
               "the count needs a few 64-bit integers only, so no large allocation exists")
    suite.skip("18_precision",
               "all arithmetic is exact 64-bit integer arithmetic; there is no floating point")
    suite.skip("19_collision",
               "the solution keeps no table and no hash container; only counters are stored")
    suite.skip("20_heuristic_trap",
               "every binomial entry is counted by an exact recurrence; no heuristic is used")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
