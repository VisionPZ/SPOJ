#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "4\n1\n2\n5\n10\n"
LIMIT = 35


def bfs_moves(disks):
    start = (0,) * disks
    goal = (2,) * disks
    seen = {start}
    pending = deque([(start, 0)])
    while pending:
        state, moves = pending.popleft()
        if state == goal:
            return moves
        for peg in range(3):
            top = None
            for disk in range(disks):
                if state[disk] == peg:
                    top = disk
                    break
            if top is None:
                continue
            for destination in range(3):
                if destination == peg:
                    continue
                if (peg, destination) in ((0, 2), (2, 0)):
                    continue
                occupied = any(state[disk] == destination and disk < top
                               for disk in range(disks))
                if occupied:
                    continue
                following = list(state)
                following[top] = destination
                following = tuple(following)
                if following not in seen:
                    seen.add(following)
                    pending.append((following, moves + 1))
    return -1


def recurrence(disks):
    value = 0
    for _ in range(disks):
        value = 3 * value + 2
    return value


for disks in range(0, 5):
    assert bfs_moves(disks) == recurrence(disks), (disks, bfs_moves(disks), recurrence(disks))


def oracle(text):
    return "\n".join(str(recurrence(int(token))) for token in text.split()[1:]) + "\n"


assert oracle(SAMPLE) == "2\n8\n242\n59048\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(2000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RANJAN02", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([35]),
    document([9]),
    document([34]),
])
suite.add_many("04_structured", [
    document(list(range(1, 36))),
    document([2 ** power for power in range(0, 6)]),
    document(list(range(35, 0, -1))),
])
suite.add_many("05_adversarial", [
    document([35] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 36, 10):
        yield f"g{start:03d}", document(list(range(start, min(start + 10, 36))))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "1\r\n5\r\n",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "largest_disks", document([35, 34, 1]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:1000]))
suite.add("14_extreme", "combined_maxima", document([35] * 1000))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "tabs", "1\t5\n")
suite.skip("16_recursion", "the closed form has no recursion")
suite.skip("17_memory", "one 64-bit scalar is the whole state")
suite.skip("18_precision", "3^35 stays below 2^63 and is exact")
suite.skip("19_collision", "no hashing is used anywhere in this formula")
suite.skip("20_heuristic_trap", "the recurrence is forced, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
