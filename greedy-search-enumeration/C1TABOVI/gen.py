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

MAX_LINES = 1000
MAX_TABS = 80

SAMPLE = "3\n3 4 5\n6 7 8\n"


def formula(current, target):
    commands = 0
    added = 0
    removed = 0
    for before, after in zip(current, target):
        delta = after - before
        add = delta if delta > 0 else 0
        remove = -delta if delta < 0 else 0
        if add > added:
            commands += add - added
        if remove > removed:
            commands += remove - removed
        added = add
        removed = remove
    return commands


def brute(current, target):
    start = tuple(current)
    goal = tuple(target)
    cap = max(max(start), max(goal)) + 2
    seen = {start}
    pending = deque([(start, 0)])
    while pending:
        state, distance = pending.popleft()
        if state == goal:
            return distance
        for left in range(len(state)):
            for right in range(left, len(state)):
                for step in (1, -1):
                    following = list(state)
                    legal = True
                    for index in range(left, right + 1):
                        following[index] += step
                        if following[index] < 0 or following[index] > cap:
                            legal = False
                    if not legal:
                        continue
                    following = tuple(following)
                    if following not in seen:
                        seen.add(following)
                        pending.append((following, distance + 1))
    return -1


for trial in range(200):
    generator = random.Random(6800 + trial)
    count = generator.randint(1, 3)
    values = [generator.randint(0, 2) for _ in range(count)]
    wanted = [generator.randint(0, 2) for _ in range(count)]
    assert formula(values, wanted) == brute(values, wanted), (values, wanted)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    current = [int(token) for token in tokens[1:1 + count]]
    target = [int(token) for token in tokens[1 + count:1 + 2 * count]]
    return f"{formula(current, target)}\n"


assert oracle(SAMPLE) == "3\n"


def document(current, target):
    return (f"{len(current)}\n" + " ".join(map(str, current)) + "\n"
            + " ".join(map(str, target)) + "\n")


MAX_INPUT = document([MAX_TABS] * MAX_LINES, [MAX_TABS] * MAX_LINES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([0, MAX_TABS] * (MAX_LINES // 2), [MAX_TABS, 0] * (MAX_LINES // 2))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "80000\n"

suite = Suite("C1TABOVI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0], [0]),
    document([0], [MAX_TABS]),
    document([MAX_TABS], [0]),
    document([5], [3]),
    document([3], [5]),
    document([0, 0, 0], [0, 0, 0]),
    document([1, 2, 3], [3, 2, 1]),
])
suite.add_many("03_boundary", [
    document([0] * MAX_LINES, [0] * MAX_LINES),
    document([0] * MAX_LINES, [MAX_TABS] * MAX_LINES),
    document([MAX_TABS] * MAX_LINES, [1] * MAX_LINES),
    document([1] * MAX_LINES, [MAX_TABS] * MAX_LINES),
])
suite.add_many("04_structured", [
    document([index % (MAX_TABS + 1) for index in range(MAX_LINES)], [0] * MAX_LINES),
    document([0] * MAX_LINES,
             [MAX_TABS - index % (MAX_TABS + 1) for index in range(MAX_LINES)]),
    document([40] * MAX_LINES, [40] * MAX_LINES),
    document([index // 2 % (MAX_TABS + 1) for index in range(MAX_LINES)],
             [MAX_TABS - index // 2 % (MAX_TABS + 1) for index in range(MAX_LINES)]),
    document([MAX_TABS] * 500 + [0] * 500, [0] * 500 + [MAX_TABS] * 500),
    document([index % 3 for index in range(MAX_LINES)], [2, 1, 0] * 333 + [2]),
])
suite.add_many("05_adversarial", [
    document([MAX_TABS, 0] * (MAX_LINES // 2), [0, MAX_TABS] * (MAX_LINES // 2)),
    document([0] * MAX_LINES, list(range(MAX_TABS + 1)) * 12 + list(range(28))),
    document([index % (MAX_TABS + 1) for index in range(MAX_LINES)],
             [(index * 37) % (MAX_TABS + 1) for index in range(MAX_LINES)]),
    document([0] * MAX_LINES, [MAX_TABS, 0] * (MAX_LINES // 2)),
])


def random_document(generator):
    current = [generator.randint(0, MAX_TABS) for _ in range(generator.randint(1, MAX_LINES))]
    target = [generator.randint(0, MAX_TABS) for _ in range(len(current))]
    return document(current, target)


suite.random_cases(lambda generator, count: random_document(generator),
                   seeds=32, per_seed=1)


def exhaustive_blocks():
    index = 0
    for first in range(3):
        for second in range(3):
            for third in range(3):
                for fourth in range(3):
                    yield f"g{index:03d}", document([first, second], [third, fourth])
                    index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n 3 \n",
    "1\r\n5\r\n3\r\n",
    "2\n0\t80\n80\t0\n",
    " 2 \n 1  2 \n 3  4 \n",
])
suite.skip("11_state", "the input holds one case per file, so no repeated cases can leak state")
suite.add_many("12_numeric", [
    document([MAX_TABS] * MAX_LINES, [MAX_TABS - 1] * MAX_LINES),
    document([0] * MAX_LINES, [1] * MAX_LINES),
    document([MAX_TABS] * 999 + [0], [0] + [MAX_TABS] * 999),
    document([MAX_TABS - 1] * MAX_LINES, [0] * MAX_LINES),
])
suite.add("13_long_run", "constant_removal",
          document([MAX_TABS] * MAX_LINES, [0] * MAX_LINES))
suite.add("14_extreme", "combined_maxima",
          document([MAX_TABS] * MAX_LINES, [0, MAX_TABS] * (MAX_LINES // 2)))
suite.add("15_envelope", "no_final_newline", "1\n3\n5", raw=True)
suite.add("15_envelope", "tabs", "2\n0\t1\n2\t1", raw=True)
suite.add("15_envelope", "crlf", "2\r\n3 4\r\n5 6\r\n", raw=True)
suite.add("15_envelope", "leading_zero", "2\n080 0\n0 080\n", raw=True)
suite.add("15_envelope", "trailing_space", "1\n0\n0 ", raw=True)
suite.skip("16_recursion", "the code is a flat loop over the lines, without recursion")
suite.add("17_memory", "max_array", document([MAX_TABS - 1] * MAX_LINES,
                                             [MAX_TABS] * MAX_LINES))
suite.skip("18_precision", "the largest possible answer 80000 fits comfortably in 32 bits")
suite.skip("19_collision", "no hashing, map or keyed lookup is used anywhere")
suite.add_many("20_heuristic_trap", [
    document([0, 0, 0], [2, 1, 2]),
    document([0, 0, 0, 0], [1, 1, 1, 1]),
    document([0, 0, 0, 0], [2, 2, 2, 2]),
    document([5, 5, 5], [0, 1, 0]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
