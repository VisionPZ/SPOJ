#!/usr/bin/env python3
import random
import sys
from itertools import combinations
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "GRIDCOIN"
MOD = 1000000007
MAX_SIDE = 200
MAX_CELLS = MAX_SIDE * MAX_SIDE
MAX_CASES = 100
SAMPLE = "3\n1 1 1\n2 1 1\n2 3 3\n"

FACT = [1] * (MAX_CELLS + 1)
for value in range(1, MAX_CELLS + 1):
    FACT[value] = FACT[value - 1] * value % MOD
INV_FACT = [1] * (MAX_CELLS + 1)
INV_FACT[MAX_CELLS] = pow(FACT[MAX_CELLS], MOD - 2, MOD)
for value in range(MAX_CELLS, 0, -1):
    INV_FACT[value - 1] = INV_FACT[value] * value % MOD


def choose(total, picked):
    if picked < 0 or picked > total:
        return 0
    return FACT[total] * INV_FACT[picked] % MOD * INV_FACT[total - picked] % MOD


def count_placements(rows, columns, coins):
    total = 0
    for empty_rows in range(rows + 1):
        kept_rows = rows - empty_rows
        if kept_rows * columns < coins:
            break
        row_choice = comb(rows, empty_rows)
        for empty_columns in range(columns + 1):
            kept_columns = columns - empty_columns
            cells = kept_rows * kept_columns
            if cells < coins:
                break
            term = row_choice * comb(columns, empty_columns) % MOD * choose(cells, coins) % MOD
            if (empty_rows + empty_columns) & 1:
                total -= term
            else:
                total += term
    return total % MOD


def brute_placements(rows, columns, coins):
    cells = [(row, column) for row in range(rows) for column in range(columns)]
    count = 0
    for chosen in combinations(cells, coins):
        if len({row for row, _ in chosen}) < rows:
            continue
        if len({column for _, column in chosen}) < columns:
            continue
        count += 1
    return count % MOD


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    answers = []
    cursor = 1
    for _ in range(case_count):
        rows = int(tokens[cursor])
        columns = int(tokens[cursor + 1])
        coins = int(tokens[cursor + 2])
        cursor += 3
        answers.append(str(count_placements(rows, columns, coins)))
    return "\n".join(answers) + "\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{rows} {columns} {coins}\n" for rows, columns, coins in cases)


def random_block(rng):
    cases = []
    for _ in range(MAX_CASES):
        rows = rng.randint(1, 30)
        columns = rng.randint(1, 30)
        coins = rng.randint(1, rows * columns)
        cases.append((rows, columns, coins))
    return document(cases)


def exhaustive_documents():
    for rows in range(1, 5):
        cases = []
        for columns in range(1, 5):
            for coins in range(1, rows * columns + 1):
                cases.append((rows, columns, coins))
        yield f"rows_{rows}", document(cases)


def long_answer_cases(rng, count):
    pool = []
    while len(pool) < count * 2:
        rows = rng.randint(150, 200)
        columns = rng.randint(150, 200)
        coins = rng.randint(max(rows, columns), rows * columns - 1)
        answer = count_placements(rows, columns, coins)
        pool.append((len(str(answer)), rows, columns, coins))
    pool.sort(reverse=True)
    return [(rows, columns, coins) for _, rows, columns, coins in pool[:count]]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=1404, max_output_bytes=1100)

    assert oracle(SAMPLE) == "1\n0\n6\n"
    for rows in range(1, 4):
        for columns in range(1, 4):
            for coins in range(1, rows * columns + 1):
                assert count_placements(rows, columns, coins) == brute_placements(
                    rows, columns, coins), (rows, columns, coins)
    assert count_placements(200, 200, 40000) == 1
    assert count_placements(200, 200, 39999) == 40000
    assert count_placements(1, 200, 200) == 1
    assert count_placements(200, 200, 199) == 0

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        document([(1, 1, 1)]),
        document([(1, 5, 1), (1, 5, 5)]),
        document([(2, 2, 1), (2, 2, 2), (2, 2, 4)]),
        document([(1, 200, 199), (200, 1, 199)]),
        document([(200, 200, 1)]),
    ])

    suite.add_many("03_boundary", [
        document([(1, 200, 200)]),
        document([(200, 1, 200)]),
        document([(200, 200, 40000)]),
        document([(200, 200, 39999)]),
        document([(200, 200, 199)]),
        document([(200, 200, 200)]),
        document([(200, 200, 201)]),
        document([(1, 1, 1), (200, 200, 40000), (200, 200, 39999)]),
    ])

    suite.add_many("04_structured", [
        document([(5, 5, coins) for coins in range(1, 26)]),
        document([(7, 7, 7)] * 40),
        document([(10, 10, coins) for coins in range(1, 101)]),
        document([(index, index, index) for index in range(1, 101)]),
        document([(index, 101 - index, 5000) for index in range(1, 101)]),
    ])

    suite.add("05_adversarial", "full_inner_loop", document([(200, 200, 200)] * MAX_CASES))

    for seed in range(32):
        seed_rng = random.Random(20260000 + seed * 7919)
        for half in range(2):
            suite.add("06_random", f"s{seed:02d}{'ab'[half]}", random_block(seed_rng),
                      seed=seed)

    suite.exhaustive_cases(exhaustive_documents)

    max_input_cases = []
    for index in range(MAX_CASES):
        rows = MAX_SIDE - index % 5
        columns = MAX_SIDE - (index * 3) % 5
        coins = [40000, 20000, 12345, 25000, 39999][index % 5]
        coins = min(coins, rows * columns)
        if coins < 10000:
            coins = 10000 + index
        max_input_cases.append((rows, columns, min(coins, rows * columns)))
    max_input_document = document(max_input_cases)
    assert len(max_input_document.encode()) >= 1404 * 9 // 10, len(max_input_document)
    suite.add("08_max_input", "hundred_large_cases", max_input_document)

    rng = random.Random(90210)
    max_output_document = document(long_answer_cases(rng, MAX_CASES))
    assert len(oracle(max_output_document).encode()) >= 1100 * 9 // 10, len(oracle(max_output_document))
    suite.add("09_max_output", "long_answers", max_output_document)

    suite.add_many("10_format", [
        "3\n  1   1   1 \n2  1  1\n2 3 3\n",
        "3\n1\t1\t1\n2\t1\t1\n2\t3\t3\n",
        "3\r\n1 1 1\r\n2 1 1\r\n2 3 3\r\n",
        "\n3\n\n1 1 1\n\n2 1 1\n\n2 3 3\n\n",
        "2\n2 3 3\n2 3 3\n",
    ])

    suite.add_many("11_state", [
        document([(2, 3, 3)] * 50),
        document([(2, 3, 3), (3, 2, 3)] * 25),
        document([(1, 1, 1)] * 20 + [(200, 200, 200)] * 5 + [(1, 1, 1)] * 20),
    ])

    suite.add_many("12_numeric", [
        document([(200, 200, 40000), (200, 200, 39999), (200, 200, 39998)]),
        document([(200, 200, 200), (1, 200, 200), (200, 1, 200)]),
        document([(199, 200, 39800), (199, 200, 39799), (200, 199, 39800)]),
        document([(200, 200, 10000), (200, 200, 30000)]),
    ])

    suite.add("13_long_run", "hundred_mid_cases",
              document([(200, 200, 1000 + index * 390) for index in range(MAX_CASES)]))

    suite.add("14_extreme", "combined_maxima",
              document([(200, 200, [40000, 39999, 20000, 200, 39800, 10000][index % 6])
                        for index in range(MAX_CASES)]))

    suite.add("15_envelope", "no_trailing_newline",
              "2\n2 3 3\n200 200 200", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "2\n0002 0003 0003\n00000000200 00000000200 00000000200\n", raw=True)
    suite.add("15_envelope", "tabs",
              "2\n2\t3\t3\n200\t200\t200\n", raw=True)
    suite.add("15_envelope", "carriage_returns",
              "2\r\n2 3 3\r\n200 200 200\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "2\n2 3 3   \n200 200 200  \n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n2\n\n2 3 3\n\n\n200 200 200\n\n", raw=True)
    suite.add("15_envelope", "huge_token",
              "1\n" + "0" * 400 + "200 " + "0" * 400 + "200 " + "0" * 400 + "200\n",
              raw=True)

    suite.add("17_memory", "max_table",
              document([(200, 200, 20000), (200, 200, 40000), (200, 200, 1)]))

    suite.skip("16_recursion",
               "The solution runs flat loops over rows and columns; the statement has no recursive structure.")
    suite.skip("18_precision",
               "All values are exact integers reduced modulo 1000000007; the statement has no floating point.")
    suite.skip("19_collision",
               "The solution indexes plain arrays for factorials, not a hash container, so collisions cannot occur.")
    suite.skip("20_heuristic_trap",
               "Inclusion-exclusion is exact and the statement asks only for a count, with no greedy or approximate choice.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
