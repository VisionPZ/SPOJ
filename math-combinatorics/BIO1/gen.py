#!/usr/bin/env python3
import math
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

CODE = "BIO1"
MODULUS = 1000000007
MAX_SIDE = 1000000
MAX_CELLS = MAX_SIDE * MAX_SIDE
SAMPLE = "4 4 4\n"


def oracle(text):
    tokens = text.split()
    rows, columns, rook_count = int(tokens[0]), int(tokens[1]), int(tokens[2])
    if rook_count > min(rows, columns):
        return "0\n"
    exact = (math.comb(rows, rook_count) * math.comb(columns, rook_count)
             * math.factorial(rook_count))
    return f"{exact % MODULUS}\n"


def make_random(rng, regime):
    if regime == 0:
        rows = rng.randint(1, 12)
        columns = rng.randint(1, 12)
        rook_count = rng.randint(1, rows * columns)
    elif regime == 1:
        rows = rng.randint(1, 50)
        columns = rng.randint(100000, MAX_SIDE)
        rook_count = rng.randint(1, min(rows, columns))
    elif regime == 2:
        rows = rng.randint(100000, MAX_SIDE)
        columns = rng.randint(100000, MAX_SIDE)
        rook_count = rng.randint(1, 8)
    elif regime == 3:
        rows = rng.randint(1, 2000)
        columns = rng.randint(1, 2000)
        smaller = min(rows, columns)
        rook_count = rng.randint(max(1, smaller - 5), smaller)
    elif regime == 4:
        rows = rng.randint(2, MAX_SIDE)
        columns = rng.randint(2, MAX_SIDE)
        smaller = min(rows, columns)
        rook_count = min(rows * columns, smaller + rng.randint(1, 1000))
    elif regime == 5:
        rows = rng.randint(1, MAX_SIDE)
        columns = rng.randint(1, MAX_SIDE)
        rook_count = rows * columns
    elif regime == 6:
        rows = rng.randint(1, MAX_SIDE)
        columns = rng.randint(1, MAX_SIDE)
        rook_count = 1
    else:
        rows = rng.randint(1, 60)
        columns = rng.randint(1, 60)
        rook_count = rng.randint(1, rows * columns)
    return f"{rows} {columns} {rook_count}"


def exhaustive_inputs():
    for rows in range(1, 4):
        for columns in range(1, 4):
            for rook_count in range(1, rows * columns + 1):
                yield f"n{rows}_m{columns}_k{rook_count}", f"{rows} {columns} {rook_count}"


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=30, max_output_bytes=11)

    assert oracle(SAMPLE) == "24\n"
    assert oracle("2 2 4\n") == "0\n"
    assert oracle("1 1000000 1\n") == "1000000\n"
    assert oracle("1000000 1000 1\n") == "1000000000\n"
    assert oracle("2 2 2\n") == "2\n"

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        "1 5 1",
        "5 1 1",
        "5 7 1",
        "2 5 4",
        "5 2 4",
    ])

    suite.add_many("03_boundary", [
        "1 1000000 1",
        "1000000 1 1",
        "1000000 1000000 1",
        "1000000 1000000 1000001",
        "999999 1000000 999999000000",
        "2 1000000 2",
        "1000000 2 2",
        "3 1000000 3",
    ])

    suite.add_many("04_structured", [
        "12 13 1",
        "12 13 12",
        "13 12 6",
        "13 12 13",
        "7 7 7",
        "10 10 5",
        "100 1 50",
        "1 100 50",
        "40 40 1",
        "40 40 40",
    ])

    suite.add_many("05_adversarial", [
        "1000000 500000 500000",
        "1000 1000000 1000",
        "1000000 500000 500001",
        "500000 1000000 1",
        "12 3 4",
    ])

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "full_square_full_count",
              f"{MAX_SIDE} {MAX_SIDE} {MAX_CELLS}")
    suite.add("09_max_output", "ten_digit_answer", "1000000 1000 1")

    suite.add_many("10_format", [
        "  4   4   4  ",
        "4\t4\t4",
        "4\r\n4\r\n4",
        "\n\n4 4\n\n4\n",
        "4 4 4\n\n\n",
    ])

    suite.add_many("11_state", [
        "5 5 2",
        "5 5 3",
        "5 5 5",
        "100 100 99",
        "100 100 100",
    ])

    suite.add_many("12_numeric", [
        "1000000 999999 1",
        "1000000 1000000 2",
        "1000000 999999 3",
        "999999 999999 1000000",
        "1000000 1000000 5",
    ])

    suite.add("13_long_run", "max_work", "1000000 1000000 1000000")
    suite.add("14_extreme", "combined_maxima", "999999 1000000 999999")

    suite.add("15_envelope", "no_trailing_newline", "4 4 4", raw=True)
    suite.add("15_envelope", "leading_zeros", "0000004 0000004 0000004")
    suite.add("15_envelope", "trailing_spaces", "4 4 4   ", raw=True)
    suite.add("15_envelope", "crlf", "4 4 4\r\n", raw=True)
    suite.add("15_envelope", "huge_token_no_newline",
              f"{MAX_SIDE} {MAX_SIDE} {MAX_CELLS}", raw=True)
    suite.add("15_envelope", "blank_separators", "\n\n4\n\n4\n\n4\n\n")

    seen = set()
    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        for regime in range(8):
            while True:
                text = make_random(rng, regime)
                if text in seen:
                    continue
                try:
                    suite.add("06_random", f"s{seed:02d}_r{regime}", text, seed=seed)
                except ValueError:
                    continue
                seen.add(text)
                break

    suite.skip("16_recursion",
               "the count is one iterative product; the statement has no recursive structure")
    suite.skip("17_memory",
               "the solution keeps a few scalar variables; the statement needs no table or graph")
    suite.skip("18_precision",
               "all arithmetic is exact integer modular arithmetic; the statement has no floating point")
    suite.skip("19_collision",
               "no hash container is used; every lookup is direct integer arithmetic")
    suite.skip("20_heuristic_trap",
               "the formula is exact combinatorics; there is no greedy or approximate choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
