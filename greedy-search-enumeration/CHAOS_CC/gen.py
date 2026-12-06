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


BRUTE_RESULTS = {cells: brute_outcome(cells) for cells in range(1, BRUTE_LIMIT + 1)}


def first_player_outcome(cells):
    if cells <= BRUTE_LIMIT:
        return BRUTE_RESULTS[cells]
    return 1 if grundy(cells) != 0 else -1


def winner(cells):
    return "Bane" if first_player_outcome(cells) == -1 else "Joker"


def oracle(text):
    tokens = [int(token) for token in text.split()]
    if not tokens:
        return ""
    case_count = tokens[0]
    answers = []
    for case_index in range(case_count):
        answers.append(winner(tokens[1 + case_index]))
    return "\n".join(answers) + "\n"


assert oracle("3\n3\n5\n6\n") == "Joker\nJoker\nBane\n"
assert oracle("1\n2\n") == "Joker\n"
assert oracle("1\n6\n") == "Bane\n"
assert oracle("1\n12\n") == "Bane\n"
assert oracle("1\n22\n") == "Bane\n"
assert oracle("1\n3333\n") == "Joker\n"
assert all((BRUTE_RESULTS[cells] != -1) == (grundy(cells) != 0) for cells in range(1, BRUTE_LIMIT + 1))


def block(values):
    return str(len(values)) + "\n" + "".join(str(value) + "\n" for value in values)


def exhaustive_singles():
    for cells in range(3, 41):
        yield f"n{cells:02d}", block([cells])


def random_block(rng, count):
    values = []
    for _ in range(count):
        roll = rng.random()
        if roll < 0.1:
            values.append(2)
        elif roll < 0.5:
            values.append(rng.randint(3, 60))
        else:
            values.append(rng.randint(3, 3333))
    return block(values)


suite = Suite("CHAOS_CC", oracle, ROOT)
suite.sample("3\n3\n5\n6\n")
suite.add_many("02_tiny", [
    block([2, 3]),
    block([2, 2, 2]),
    block([3, 4, 5]),
    block([4, 3, 2, 6]),
    block([2, 3, 4, 5, 6, 2]),
    block([2, 3, 2]),
])
suite.add_many("03_boundary", [
    block([3333]),
    block([3332]),
    block([3, 3333]),
    block([3332, 3333]),
    block([2, 3333, 2]),
    block([3333, 3332, 3331]),
    block([3333, 3333]),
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
    "1\n2\n",
    block([3, 2, 5, 2, 6, 2]),
    block([3333] * 3332 + [2]),
    block([2] + [3333] * 3332),
    block([2] * 100 + [6] * 100),
])
suite.random_cases(random_block, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_singles)
suite.add("08_max_input", "all_max_cells", block([3333] * 3333))
suite.add("09_max_output", "all_joker", block([3331] * 3333))
suite.add_many("10_format", [
    "3\r\n3\r\n5\r\n6\r\n",
    "2\n3\n5",
    "3 \n3 \n5 \n6 \n",
    "3\n\n3\n5\n6\n",
    "1\n2\n\n",
])
suite.add_many("11_state", [
    block([3, 5, 6, 2] * 100),
    block([3333, 2] * 50),
    block([2] * 10 + [6] * 10 + [12] * 10 + [3333] * 10 + [2] * 10),
    block([3333] * 100 + [2] * 100 + [3333] * 100),
    block([6] * 200),
])
suite.add_many("12_numeric", [
    block([3331, 3332, 3333]),
    block([2, 3333, 2, 3332]),
    block([3333] * 10 + [2] * 10),
    block([3332, 3333] * 10),
    block([3333, 3333, 3333, 2, 3333, 3333, 3333]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
