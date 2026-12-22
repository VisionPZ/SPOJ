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

CODE = "HAROWS"
MAX_CASES = 60
MAX_ROWS = 8
MAX_INPUT_BYTES = 4443
MAX_OUTPUT_BYTES = 771
SAMPLE = "3\n2\n10\n11\n3\n001\n100\n010\n4\n1110\n1100\n1100\n1000\n"
SAMPLE_OUTPUT = "Case #1: 0\nCase #2: 2\nCase #3: 4\n"


def rightmost(row):
    last = 0
    for column, symbol in enumerate(row):
        if symbol == '1':
            last = column + 1
    return last


def solvable(rows):
    ordered = sorted(rightmost(row) for row in rows)
    return all(value <= position + 1 for position, value in enumerate(ordered))


def min_swaps(rows):
    row_count = len(rows)
    rightmost_one = [rightmost(row) for row in rows]
    infinity = 10 ** 9
    size = 1 << row_count
    best = [infinity] * size
    best[0] = 0
    for mask in range(size):
        if best[mask] == infinity:
            continue
        position = bin(mask).count('1')
        for row in range(row_count):
            if mask >> row & 1:
                continue
            if rightmost_one[row] > position + 1:
                continue
            placed_after = mask & ~((1 << (row + 1)) - 1)
            cost = bin(placed_after).count('1')
            next_mask = mask | (1 << row)
            candidate = best[mask] + cost
            if candidate < best[next_mask]:
                best[next_mask] = candidate
    return best[size - 1]


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    lines = []
    for case_index in range(1, case_count + 1):
        row_count = int(tokens[cursor])
        cursor += 1
        rows = tokens[cursor:cursor + row_count]
        cursor += row_count
        lines.append(f"Case #{case_index}: {min_swaps(rows)}")
    return "\n".join(lines) + "\n"


def case_text(cases):
    lines = [str(len(cases))]
    for rows in cases:
        lines.append(str(len(rows)))
        lines.extend(rows)
    return "\n".join(lines) + "\n"


def worst_rows():
    return ['1' * (MAX_ROWS - index) + '0' * index for index in range(MAX_ROWS)]


def rows_with_rightmost(values):
    rows = []
    for index, value in enumerate(values):
        if value == 0:
            rows.append('0' * MAX_ROWS)
            continue
        prefix = ''.join('1' if (index + column) % 2 == 0 else '0'
                         for column in range(value - 1))
        rows.append(prefix + '1' + '0' * (MAX_ROWS - value))
    return rows


def random_solvable_rows(rng, row_count):
    while True:
        bias = rng.choice([0.2, 0.5, 0.8, 0.95])
        rows = ["".join('1' if rng.random() < bias else '0' for _ in range(row_count))
                for _ in range(row_count)]
        if solvable(rows):
            return rows


def random_block(rng, per_seed):
    case_count = max(1, min(per_seed, MAX_CASES))
    cases = [random_solvable_rows(rng, rng.randint(1, MAX_ROWS))
             for _ in range(case_count)]
    return case_text(cases)


def exhaustive_inputs():
    matrices = []
    for row_count in (1, 2, 3):
        for bits in range(1 << (row_count * row_count)):
            rows = [format((bits >> (index * row_count)) & ((1 << row_count) - 1),
                           f"0{row_count}b") for index in range(row_count)]
            if solvable(rows):
                matrices.append(rows)
    for start in range(0, len(matrices), MAX_CASES):
        yield f"n{start:04d}", case_text(matrices[start:start + MAX_CASES])


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == SAMPLE_OUTPUT
    assert min_swaps(worst_rows()) == 28
    assert min_swaps(['0' * MAX_ROWS] * MAX_ROWS) == 0
    assert not solvable(['1' * MAX_ROWS] * MAX_ROWS)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "two_single_rows", "2\n1\n0\n1\n1\n")
    suite.add("02_tiny", "two_by_two_zero", "1\n2\n00\n00\n")
    suite.add("02_tiny", "two_by_two_diagonal", "1\n2\n10\n01\n")
    suite.add("02_tiny", "two_by_two_reversed", "1\n2\n01\n10\n")
    suite.add("02_tiny", "three_by_three_zero", "1\n3\n000\n000\n000\n")

    suite.add("03_boundary", "one_by_one_one", "1\n1\n1\n")
    suite.add("03_boundary", "one_by_one_zero", "1\n1\n0\n")
    suite.add("03_boundary", "full_zero", case_text([['0' * MAX_ROWS] * MAX_ROWS]))
    suite.add("03_boundary", "full_diagonal",
              case_text([["".join('1' if column == row else '0' for column in range(MAX_ROWS))
                          for row in range(MAX_ROWS)]]))
    suite.add("03_boundary", "full_anti_diagonal",
              case_text([["".join('1' if column + row == MAX_ROWS - 1 else '0'
                                 for column in range(MAX_ROWS))
                          for row in range(MAX_ROWS)]]))

    ascending = rows_with_rightmost([1, 2, 3, 4, 5, 6, 7, 8])
    descending = rows_with_rightmost([8, 7, 6, 5, 4, 3, 2, 1])
    suite.add("04_structured", "ascending", case_text([ascending]))
    suite.add("04_structured", "descending", case_text([descending]))
    suite.add("04_structured", "all_equal_low", case_text([['1' + '0' * (MAX_ROWS - 1)] * MAX_ROWS]))
    suite.add("04_structured", "duplicate_pairs",
              case_text([['10000000', '10000000', '11000000', '11000000',
                          '11100000', '11100000', '11110000', '11110000']]))
    suite.add("04_structured", "alternating",
              case_text([['10000000', '11000000'] * 4]))
    suite.add("04_structured", "clustered",
              case_text([['10000000'] * 4 + ['11000000'] * 4]))

    worst = worst_rows()
    suite.add("05_adversarial", "worst_repeated", case_text([worst, worst]))
    suite.add("05_adversarial", "late_good_row",
              case_text([rows_with_rightmost([1, 8, 7, 6, 5, 4, 3, 2])]))
    suite.add("05_adversarial", "offset_worst",
              case_text([rows_with_rightmost([2, 1, 8, 7, 6, 5, 4, 3])]))
    suite.add("05_adversarial", "shifted_staircase",
              case_text([rows_with_rightmost([1, 2, 8, 7, 6, 5, 4, 3])]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng_max_input = random.Random(8128)
    suite.add("08_max_input", "full",
              case_text([random_solvable_rows(rng_max_input, MAX_ROWS)
                         for _ in range(MAX_CASES)]))

    suite.add("09_max_output", "full", case_text([worst_rows()] * MAX_CASES))

    suite.add("10_format", "spaced",
              " 3 \n 2 \n 10 \n 11 \n 3 \n 001 \n 100 \n 010 \n 4 \n 1110 \n 1100 \n 1100 \n 1000 \n")
    suite.add("10_format", "tabs", SAMPLE.replace("\n", "\t"))
    suite.add("10_format", "carriage_returns", SAMPLE.replace("\n", "\r\n"))
    suite.add("10_format", "blank_lines", "\n\n" + SAMPLE.replace("\n", "\n\n"))
    suite.add("10_format", "repeated_case", "2\n2\n10\n11\n2\n10\n11\n")

    suite.add("11_state", "same_three", case_text([['10', '11']] * 3))
    suite.add("11_state", "mixed_blocks",
              case_text([['10', '11'], ['00', '00'], ['10', '11'], ['00', '00']]))
    suite.add("11_state", "repeat_many", case_text([['001', '100', '010']] * 20))

    suite.add("12_numeric", "max_and_zero",
              case_text([worst_rows(), ['0' * MAX_ROWS] * MAX_ROWS]))
    suite.add("12_numeric", "max_repeated_triple",
              case_text([worst, worst, worst]))

    rng_long = random.Random(1313)
    suite.add("13_long_run", "many_full",
              case_text([random_solvable_rows(rng_long, MAX_ROWS)
                         for _ in range(MAX_CASES)]))

    rng_extreme = random.Random(1414)
    suite.add("14_extreme", "combined",
              case_text([worst_rows() if index % 2 == 0
                         else random_solvable_rows(rng_extreme, MAX_ROWS)
                         for index in range(MAX_CASES)]))

    suite.add("15_envelope", "no_trailing_newline", "1\n2\n10\n11", raw=True)
    suite.add("15_envelope", "crlf",
              "2\r\n2\r\n10\r\n11\r\n3\r\n001\r\n100\r\n010\r\n", raw=True)
    suite.add("15_envelope", "tabs_between_lines",
              "1\t3\t001\t100\t010\t", raw=True)
    suite.add("15_envelope", "many_blank_lines",
              "\n\n2\n\n2\n10\n11\n\n1\n1\n0\n\n", raw=True)

    rng_memory = random.Random(1717)
    suite.add("17_memory", "max_table",
              case_text([random_solvable_rows(rng_memory, MAX_ROWS)
                         for _ in range(MAX_CASES)]))

    suite.skip("16_recursion",
               "the solution scans rows with flat loops and swaps array entries; there is no recursive call")
    suite.skip("18_precision",
               "every value is a small integer swap count; the statement has no floating point")
    suite.skip("19_collision",
               "rightmost column indices live in a fixed seq indexed by position; no hash container is used")
    suite.skip("20_heuristic_trap",
               "the greedy choice is provably optimal for adjacent row swaps, so no trap input exists")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
