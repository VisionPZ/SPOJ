#!/usr/bin/env python3
import random
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "GARBAGE"
SAMPLE = "4 2\n3 3\n-1 -1\n"
BRUTE_CELLS = 14
ENTER_LEAVE = 52
EMPTY_COST = 13
MOVE_COST = 38


@lru_cache(maxsize=None)
def brute_moves(rows, cols):
    cells = rows * cols
    if cells == 1:
        return 0
    start = 0
    full = (1 << cells) - 1
    neighbors = [[] for _ in range(cells)]
    for row in range(rows):
        for col in range(cols):
            here = row * cols + col
            for drow, dcol in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nrow = row + drow
                ncol = col + dcol
                if 0 <= nrow < rows and 0 <= ncol < cols:
                    neighbors[here].append(nrow * cols + ncol)
    distance = {(start, 1 << start): 0}
    queue = deque([(start, 1 << start)])
    while queue:
        position, mask = queue.popleft()
        steps = distance[(position, mask)]
        if position == start and mask == full:
            return steps
        for nxt in neighbors[position]:
            state = (nxt, mask | (1 << nxt))
            if state not in distance:
                distance[state] = steps + 1
                queue.append(state)
    return None


def formula_moves(rows, cols):
    if rows == 1 or cols == 1:
        return 2 * (max(rows, cols) - 1)
    cells = rows * cols
    return cells if cells % 2 == 0 else cells + 1


def total_seconds(rows, cols, moves):
    return ENTER_LEAVE + EMPTY_COST * rows * cols + MOVE_COST * moves


def oracle(text):
    tokens = text.split()
    answers = []
    index = 0
    while index + 1 < len(tokens):
        rows = int(tokens[index])
        cols = int(tokens[index + 1])
        index += 2
        if rows == -1 and cols == -1:
            break
        if rows * cols <= BRUTE_CELLS:
            moves = brute_moves(rows, cols)
        else:
            moves = formula_moves(rows, cols)
        answers.append(str(total_seconds(rows, cols, moves)))
    return "\n".join(answers) + "\n"


def case_text(pairs):
    return "".join(f"{rows} {cols}\n" for rows, cols in pairs) + "-1 -1\n"


def random_block(rng, per_seed):
    pairs = [(rng.randint(1, 100), rng.randint(1, 100)) for _ in range(per_seed)]
    return case_text(pairs)


def exhaustive_inputs():
    pairs = [(rows, cols) for rows in range(1, 11) for cols in range(1, 11)]
    yield "all_pairs_one_to_ten", case_text(pairs)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=250000, max_output_bytes=250000)

    assert oracle(SAMPLE) == "460\n549\n"
    for rows in range(1, 8):
        for cols in range(1, 8):
            if rows * cols <= BRUTE_CELLS:
                assert brute_moves(rows, cols) == formula_moves(rows, cols)
    assert formula_moves(1, 1) == 0
    assert formula_moves(1, 100) == 198
    assert formula_moves(99, 99) == 9802
    assert formula_moves(100, 100) == 10000
    assert total_seconds(4, 2, formula_moves(4, 2)) == 460
    assert total_seconds(3, 3, formula_moves(3, 3)) == 549

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text([(1, 1)]),
        case_text([(1, 2)]),
        case_text([(2, 1)]),
        case_text([(2, 2)]),
        case_text([(1, 3), (3, 1)]),
        case_text([(2, 3), (3, 2)]),
    ])

    suite.add_many("03_boundary", [
        case_text([(1, 1), (1, 1)]),
        case_text([(1, 2), (2, 1)]),
        case_text([(100, 100)]),
        case_text([(100, 99), (99, 100)]),
        case_text([(99, 99)]),
        case_text([(1, 100), (100, 1)]),
        case_text([(100, 2), (2, 100)]),
    ])

    suite.add_many("04_structured", [
        case_text([(100, 100)] * 50),
        case_text([(index, index) for index in range(1, 51)]),
        case_text([(index, index) for index in range(50, 0, -1)]),
        case_text([(100, 100), (1, 1)] * 30),
        case_text([(5, 5)] * 40 + [(5, 6), (6, 5)]),
        case_text([(3, 4), (4, 3), (7, 7), (7, 7), (2, 9), (9, 2)] * 10),
    ])

    suite.add_many("05_adversarial", [
        case_text([(100, 100)] * 200),
        case_text([(99, 99)] * 200),
        case_text([(1, 100)] * 200),
        case_text([(100, 1)] * 200),
        case_text([(99, 100), (100, 99)] * 100),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "thirty_five_thousand_max", case_text([(100, 100)] * 35000))

    suite.add("09_max_output", "thirty_six_thousand_odd", case_text([(99, 99)] * 36000))

    suite.add_many("10_format", [
        "\n\n4 2\n\n3 3\n\n-1 -1\n\n",
        "  4   2 \n 3 3\n -1  -1 \n",
        "4\t2\n3\t3\n-1\t-1\n",
        "4 2\r\n3 3\r\n-1 -1\r\n",
        "004 02\n0003 0003\n-0001 -0001\n",
        "4 2\n4 2\n4 2\n-1 -1\n",
    ])

    suite.add_many("11_state", [
        case_text([(4, 2)] * 500),
        case_text([(4, 2), (4, 2), (9, 11), (9, 11)] * 250),
        case_text([(rows % 97 + 1, cols % 89 + 1) for rows in range(200) for cols in range(10)]),
    ])

    suite.add_many("12_numeric", [
        case_text([(100, 100), (99, 99), (100, 99), (99, 100)]),
        case_text([(1, 100), (100, 1), (1, 1)]),
        case_text([(100, 100)] * 100),
    ])

    suite.add("13_long_run", "twenty_five_thousand_max", case_text([(100, 100)] * 25000))

    suite.add("14_extreme", "combined_maxima",
              case_text([(100, 99), (99, 100), (100, 100), (1, 100), (100, 1)] * 6000))

    suite.add("15_envelope", "no_final_newline", "4 2\n3 3\n-1 -1", raw=True)
    suite.add("15_envelope", "leading_zeros", "0004 0002\n0003 0003\n-1 -1\n")
    suite.add("15_envelope", "tabs", "7\t3\n2\t9\n-1\t-1\n")
    suite.add("15_envelope", "crlf", "7 3\r\n2 9\r\n-1 -1\r\n")
    suite.add("15_envelope", "trailing_spaces", "4 2  \n3 3\t \n-1 -1   \n")
    suite.add("15_envelope", "blank_separators", "\n \n\t\n4 2\n-1 -1\n")
    suite.add("15_envelope", "huge_token", "0" * 40 + "4 2\n-1 -1\n")

    suite.skip("16_recursion",
               "The robot walk collapses to a closed formula over the grid size; the program has no recursive call or deep chain.")
    suite.skip("17_memory",
               "The solution keeps a flat input buffer and two counters; the 100 by 100 grid is a scalar size, so no large per-case allocation exists.")
    suite.skip("18_precision",
               "Every value is an exact integer count of seconds; the statement has no floating-point quantity to round.")
    suite.skip("19_collision",
               "The program uses no hash container, only a linear character scan, so there are no keys to collide.")
    suite.skip("20_heuristic_trap",
               "The minimum tour length has an exact closed form, so there is no greedy or approximate choice to trap.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
