#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

sys.setrecursionlimit(20000)

BRUTE_LIMIT = 18
MAX_CELLS = 3333
MAX_INPUT_BYTES = 16670
MAX_OUTPUT_BYTES = 19998


@lru_cache(maxsize=None)
def grundy(length):
    if length <= 0:
        return 0
    options = set()
    for position in range(1, length + 1):
        options.add(grundy(position - 3) ^ grundy(length - position - 2))
    value = 0
    while value in options:
        value += 1
    return value


def brute_outcome(cells):
    @lru_cache(maxsize=None)
    def solve(mask):
        moved = False
        saw_draw = False
        for position in range(cells):
            if (mask >> position) & 1:
                continue
            moved = True
            opened = mask | (1 << position)
            for start in (position - 2, position - 1, position):
                if start >= 0 and start + 2 < cells and ((opened >> start) & 7) == 7:
                    return 1
            child = solve(opened)
            if child == -1:
                return 1
            if child == 0:
                saw_draw = True
        if not moved:
            return 0
        return 0 if saw_draw else -1

    return solve(0)


BRUTE_RESULTS = {cells: brute_outcome(cells) for cells in range(0, BRUTE_LIMIT + 1)}


def first_player_outcome(cells):
    if cells <= BRUTE_LIMIT:
        return BRUTE_RESULTS[cells]
    return 1 if grundy(cells) != 0 else -1


def winner(cells):
    if cells < 3:
        return "Joker"
    return "Bane" if first_player_outcome(cells) == -1 else "Joker"


def oracle(text):
    tokens = [int(token) for token in text.split()]
    if not tokens:
        return ""
    case_count = tokens[0]
    answers = [winner(tokens[1 + index]) for index in range(case_count)]
    return "\n".join(answers) + "\n"


assert oracle("3\n3\n5\n6\n") == "Joker\nJoker\nBane\n"
assert oracle("1\n2\n") == "Joker\n"
assert oracle("1\n6\n") == "Bane\n"
assert oracle("1\n12\n") == "Bane\n"
assert oracle("1\n14\n") == "Joker\n"
assert oracle("1\n3333\n") == "Joker\n"
assert all((BRUTE_RESULTS[cells] != -1) == (grundy(cells) != 0)
           for cells in range(3, BRUTE_LIMIT + 1))


def block(values):
    return str(len(values)) + "\n" + "".join(str(value) + "\n" for value in values)


def exhaustive_singles():
    for cells in range(0, 41):
        yield f"n{cells:02d}", block([cells])


def random_block(rng, count):
    values = []
    for _ in range(count):
        roll = rng.random()
        if roll < 0.08:
            values.append(rng.randint(0, 2))
        elif roll < 0.45:
            values.append(rng.randint(3, 60))
        elif roll < 0.7:
            values.append(rng.randint(3, 500))
        else:
            values.append(rng.randint(3, MAX_CELLS))
    return block(values)


suite = Suite("CHAOS_CC", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample("3\n3\n5\n6\n")
suite.add_many("02_tiny", [
    block([0, 1]),
    block([1, 2]),
    block([0, 2]),
    block([2, 2, 2]),
    block([3, 2]),
    block([2, 3, 0, 1]),
])
suite.add_many("03_boundary", [
    block([3333, 3333]),
    block([3332, 3332]),
    block([3, 3333]),
    block([3332, 3333]),
    block([2, 3333, 2]),
    block([3333, 3332, 3331]),
    block([3333, 2, 3332]),
    block([0, 3333, 1, 3332, 2, 3331]),
])
suite.add_many("04_structured", [
    block(list(range(3, 51))),
    block(list(range(50, 2, -1))),
    block([6] * 20 + [12] * 20 + [22] * 20),
    block([2, 3333] * 50),
    block([3] * 30 + [3333] * 30),
    block([3333] * 100),
    block([6, 6, 6, 12, 12, 22, 22, 2, 2]),
    block([2] * 20),
])
suite.add_many("05_adversarial", [
    block([3333] * 3332 + [2]),
    block([2] + [3333] * 3332),
    block([2] * 100 + [6] * 100),
    block([12] * 100 + [6] * 100),
    block([0] + [3333] * 3332),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_singles)
suite.add("08_max_input", "all_max_cells", block([MAX_CELLS] * MAX_CELLS))
suite.add("09_max_output", "all_joker", block([3333] * 1666 + [3331] * 1667))
suite.add("10_format", "crlf", "3\r\n3\r\n5\r\n6\r\n")
suite.add("10_format", "no_final_newline", "2\n3\n5", raw=True)
suite.add("10_format", "trailing_spaces", "3 \n3 \n5 \n6 \n")
suite.add("10_format", "blank_line", "3\n\n3\n5\n6\n")
suite.add("10_format", "leading_zeros", "3\n0003\n0005\n0006\n")
suite.add_many("11_state", [
    block([3, 5, 6, 2] * 100),
    block([3333, 2] * 50),
    block([2] * 10 + [6] * 10 + [12] * 10 + [3333] * 10 + [2] * 10),
    block([3333] * 100 + [0] * 100 + [3333] * 100),
    block([6] * 200),
])
suite.add_many("12_numeric", [
    block([3331, 3332, 3333]),
    block([0, 1, 2, 3333]),
    block([3333] * 10 + [0] * 10),
    block([3332, 3333] * 10),
    block([3333, 3333, 3333, 2, 3333, 3333, 3333]),
])
suite.add("13_long_run", "all_bane", block([6] * MAX_CELLS))
suite.add("14_extreme", "mixed_maxima", block([3333] * 1666 + [6] * 1667))
suite.add("15_envelope", "no_newline_at_eof", "1\n14", raw=True)
suite.add("15_envelope", "tabs", "2\n\t3\t\n5\n")
suite.add("15_envelope", "long_leading_zeros", "3\n0000000003\n0000000005\n0000000006\n")
suite.add("15_envelope", "spaces_around", "1\n  3333  \n")
suite.add("15_envelope", "carriage_returns", "2\r3\r5\r", raw=True)
suite.add("17_memory", "max_table", block(list(range(0, MAX_CELLS))))
suite.skip("16_recursion", "The program fills a flat Grundy table with two loops; the row has no nested structure to recurse on.")
suite.skip("18_precision", "Every value is a small integer and the answer is a table lookup; the statement has no rounding or floating point.")
suite.skip("19_collision", "Winners come from a dense integer array indexed by length; the statement has no hash keys to collide.")
suite.skip("20_heuristic_trap", "The program computes the exact Grundy value of every length; it makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
