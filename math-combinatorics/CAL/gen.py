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

CODE = "CAL"
SAMPLE = "1\n3650 295 10\n4\n1 1\n1 2\n2 0\n2 13\n"

MAX_YEAR_LENGTH = 10000000
MAX_MOON_PERIOD = 9999999
MAX_DAY_LENGTH = 10000
MAX_YEAR = 5000
MAX_MONTH = 5000


def solve_one(year_length, moon_period, day_length, queries):
    days_per_year = year_length // day_length
    wanted = set(queries)
    by_year = {}
    for year, month in queries:
        by_year.setdefault(year, set()).add(month)
    answers = {}
    moon_index = 0
    for year in sorted(by_year):
        start_day = (year - 1) * days_per_year
        start_time = start_day * day_length
        moon_index = (start_time + moon_period - 1) // moon_period
        month_index = 0
        month_start = start_day
        end_day = start_day + days_per_year
        months = by_year[year]
        day = start_day
        while day < end_day:
            if moon_index * moon_period < (day + 1) * day_length:
                if month_index in months:
                    answers[(year, month_index)] = day - month_start
                month_index += 1
                month_start = day
                moon_index += 1
            day += 1
        if month_index in months:
            answers[(year, month_index)] = end_day - month_start
    return [answers.get((year, month), 0) for year, month in queries]


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        year_length = int(tokens[position])
        moon_period = int(tokens[position + 1])
        day_length = int(tokens[position + 2])
        position += 3
        query_count = int(tokens[position])
        position += 1
        queries = []
        for _ in range(query_count):
            queries.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        lines.extend(str(value) for value in solve_one(
            year_length, moon_period, day_length, queries))
    return "\n".join(lines) + ("\n" if lines else "")


def case_text(test_cases):
    parts = [str(len(test_cases))]
    for year_length, moon_period, day_length, queries in test_cases:
        parts.append(f"{year_length} {moon_period} {day_length}")
        parts.append(str(len(queries)))
        for year, month in queries:
            parts.append(f"{year} {month}")
    return "\n".join(parts) + "\n"


def max_input_text():
    queries = [(MAX_YEAR, MAX_MONTH)] * 100
    block = (MAX_YEAR_LENGTH, MAX_MOON_PERIOD, MAX_DAY_LENGTH, queries)
    return case_text([block] * 20)


def max_output_text():
    queries = [(MAX_YEAR, 0)] * 100
    block = (1000, 999, 1, queries)
    return case_text([block] * 20)


def random_block(rng, item_count):
    test_count = 2
    tests = []
    for _ in range(test_count):
        day_length = rng.choice([1, 2, 3, 4, 5, 10, 100, 1000, 10000])
        days_per_year = rng.randint(5, 1000)
        year_length = day_length * days_per_year
        moon_period = rng.randint(day_length + 1, year_length - 1)
        queries = [(rng.randint(1, MAX_YEAR), rng.randint(0, MAX_MONTH))
                   for _ in range(item_count // test_count)]
        tests.append((year_length, moon_period, day_length, queries))
    return case_text(tests)


def exhaustive_inputs():
    results = []
    for day_length in (1, 2):
        for days_per_year in (5, 6):
            year_length = day_length * days_per_year
            for moon_period in range(day_length + 1, year_length):
                queries = [(year, month) for year in (1, 2) for month in (0, 1, 2)]
                label = f"d{days_per_year}_t{day_length}_m{moon_period}"
                results.append((label, case_text([
                    (year_length, moon_period, day_length, queries)])))
    return results


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=len(max_input_text()),
                  max_output_bytes=len(oracle(max_output_text())))

    assert oracle(SAMPLE) == "29\n30\n18\n0\n"
    assert solve_one(3650, 295, 10, [(1, 1)]) == [29]
    assert solve_one(3650, 295, 10, [(2, 0)]) == [18]
    assert solve_one(5, 2, 1, [(1, 0)]) == [0]
    assert solve_one(5, 2, 1, [(1, 1)]) == [2]

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_query", case_text([(5, 2, 1, [(1, 0)])]))
    suite.add("02_tiny", "missing_month", case_text([(5, 4, 1, [(1, MAX_YEAR)])]))
    suite.add("02_tiny", "whole_year_no_split", case_text([(5, 4, 1, [(3, 0)])]))
    suite.add("02_tiny", "zero_month", case_text([(6, 5, 1, [(2, 0), (2, 1)])]))

    suite.add("03_boundary", "min_year_length",
              case_text([(5, 2, 1, [(1, 0), (1, 1), (MAX_YEAR, 0)])]))
    suite.add("03_boundary", "max_year_length",
              case_text([(MAX_YEAR_LENGTH, MAX_YEAR_LENGTH - 1, MAX_DAY_LENGTH,
                          [(1, 0), (1, 1), (MAX_YEAR, 0), (MAX_YEAR, MAX_MONTH)])]))
    suite.add("03_boundary", "max_day_length",
              case_text([(MAX_YEAR_LENGTH, MAX_DAY_LENGTH + 1, MAX_DAY_LENGTH,
                          [(1, 0), (2, 1)])]))
    suite.add("03_boundary", "min_day_length",
              case_text([(1000, 2, 1, [(1, 0), (MAX_YEAR, 999)])]))

    suite.add("04_structured", "moon_divides_day",
              case_text([(100, 20, 10, [(1, 0), (1, 1), (3, 2)])]))
    suite.add("04_structured", "moon_coprime_day",
              case_text([(100, 21, 10, [(1, 0), (1, 1), (3, 2)])]))
    suite.add("04_structured", "moon_just_above_day",
              case_text([(1000, 11, 10, [(1, 0), (1, 2), (5, 4)])]))
    suite.add("04_structured", "moon_just_below_year",
              case_text([(1000, 999, 10, [(1, 0), (1, 1), (5, 2)])]))
    suite.add("04_structured", "equal_blocks",
              case_text([(120, 30, 10, [(1, 1), (2, 1), (3, 1), (4, 1)])]))

    suite.add("05_adversarial", "moon_every_day",
              case_text([(1000, 2, 1, [(1, month) for month in range(0, 100)])]))
    suite.add("05_adversarial", "rare_moon",
              case_text([(MAX_YEAR_LENGTH, MAX_YEAR_LENGTH - 1, MAX_DAY_LENGTH,
                          [(MAX_YEAR, month) for month in range(0, 30)])]))
    suite.add("05_adversarial", "many_months_small_year",
              case_text([(9990, 10, 10, [(MAX_YEAR, month) for month in range(0, 200)])]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "twenty_max_blocks", max_input_text())
    suite.add("09_max_output", "twenty_wide_blocks", max_output_text())

    suite.add("10_format", "extra_spaces", " 1 \n 1000  999 10 \n 2 \n 1  1 \n 2 0 \n")
    suite.add("10_format", "tabs", "1\n1000\t999\t10\n2\n1\t1\n2\t0\n")
    suite.add("10_format", "carriage_returns", "1\r\n1000 999 10\r\n2\r\n1 1\r\n2 0\r\n")
    suite.add("10_format", "blank_lines", "\n1\n\n1000 999 10\n\n2\n1 1\n\n2 0\n\n")

    suite.add("11_state", "same_twice", case_text([(1000, 999, 10, [(2, 1)])] * 2))
    suite.add("11_state", "mixed_blocks",
              case_text([(1000, 999, 10, [(2, 1)]), (500, 250, 5, [(3, 2)]),
                         (1000, 999, 10, [(2, 1)])]))
    suite.add("11_state", "repeat_many", case_text([(120, 30, 10, [(4, 2)])] * 10))

    suite.add("12_numeric", "all_max",
              case_text([(MAX_YEAR_LENGTH, MAX_MOON_PERIOD, MAX_DAY_LENGTH,
                          [(MAX_YEAR, MAX_MONTH), (MAX_YEAR, 0), (1, 0)])]))
    suite.add("12_numeric", "moon_near_year",
              case_text([(MAX_YEAR_LENGTH, MAX_YEAR_LENGTH - 1, MAX_DAY_LENGTH,
                          [(MAX_YEAR, 0), (MAX_YEAR, 1)])]))
    suite.add("12_numeric", "moon_near_day",
              case_text([(MAX_YEAR_LENGTH, MAX_DAY_LENGTH + 1, MAX_DAY_LENGTH,
                          [(MAX_YEAR, MAX_MONTH), (MAX_YEAR, 1)])]))
    suite.add("12_numeric", "long_chain",
              case_text([(1000, 999, 1, [(year, 0) for year in range(1, 101)])]))

    suite.add("13_long_run", "twenty_repeat_blocks",
              case_text([(MAX_YEAR_LENGTH, MAX_MOON_PERIOD, MAX_DAY_LENGTH,
                          [(4000, 1)] * 100)] * 20))

    suite.add("14_extreme", "combined_maxima",
              case_text([(MAX_YEAR_LENGTH, MAX_MOON_PERIOD, MAX_DAY_LENGTH,
                          [(MAX_YEAR, 0), (MAX_YEAR, 1), (MAX_YEAR, 2),
                           (MAX_YEAR, 3), (MAX_YEAR, 4)] * 20)] * 20))

    suite.add("15_envelope", "no_trailing_newline", "1\n1000 999 10\n1\n1 1", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n0005 0002 0001\n1\n0001 0000\n")
    suite.add("15_envelope", "tabs_and_crlf", "1\r\n1000\t999\t10\r\n2\r\n1\t1\r\n2\t0\r\n")
    suite.add("15_envelope", "trailing_spaces", "1\n1000 999 10\n2\n1 1   \n2 0   \n")
    suite.add("15_envelope", "blank_only_separators", "1\n\n\n1000\n999\n10\n\n1\n\n1\n1\n")

    suite.skip("16_recursion",
               "the solution keeps a few scalars and runs flat loops; there is no recursion")
    suite.skip("17_memory",
               "the solution allocates one input buffer and a small output string; no large table")
    suite.skip("18_precision",
               "all arithmetic is exact 64-bit integer division; there is no floating point")
    suite.skip("19_collision",
               "the solution uses no hash container, only direct index arithmetic")
    suite.skip("20_heuristic_trap",
               "the month length is computed by an exact closed form, with no greedy choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
