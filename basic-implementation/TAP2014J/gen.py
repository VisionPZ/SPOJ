#!/usr/bin/env python3
import itertools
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

MAX_T = 100000
MAX_R = 100000

SAMPLE_1 = "5\n3\n1\n2\n4\n5\n"
SAMPLE_2 = "10\n1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n"

TINY = [[1], [1, 1], [1, 2], [2, 1], [2, 2], [1, 1, 1], [3, 1, 1]]
TRAPS = [[2, 1, 1], [1, 2, 1], [3, 1, 1, 1], [2, 2, 1, 1]]


def answers(values):
    count = len(values)
    reachable = [False] * (count + 1)
    reachable[count] = True
    for position in range(count - 1, -1, -1):
        following = position + 1 + values[position]
        if following <= count and reachable[following]:
            reachable[position] = True
    return [first for first in range(1, count + 1) if reachable[first]]


def brute(values):
    count = len(values)
    found = []
    for first in range(1, count + 1):
        position = first
        while position < count:
            position += 1 + values[position]
        if position == count:
            found.append(first)
    return found


for trial in range(300):
    generator = random.Random(4200 + trial)
    size = generator.randint(1, 9)
    values = [generator.randint(1, 8) for _ in range(size)]
    assert answers(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    return "".join(f"{first}\n" for first in answers(values))


assert oracle(SAMPLE_1) == "2\n5\n"
assert oracle(SAMPLE_2) == "1\n4\n10\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([MAX_R] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_T - 1 - index for index in range(MAX_T - 1)] + [1])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED.count("\n") == MAX_T - 1

suite = Suite("TAP2014J", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_1)
suite.add("01_sample", "second", SAMPLE_2)
suite.add_many("02_tiny", [document(values) for values in TINY])
suite.add_many("03_boundary", [
    document([MAX_R]),
    document([MAX_R, MAX_R]),
    document([MAX_R, 1]),
    document([MAX_R] + [1] * (MAX_T - 1)),
    document([1] * (MAX_T - 1) + [MAX_R]),
])
suite.add_many("04_structured", [
    document(list(range(1, MAX_T + 1))),
    document(list(range(MAX_T, 0, -1))),
    document([500] * MAX_T),
    document([2, 1] * (MAX_T // 2)),
    document([index % 3 + 1 for index in range(MAX_T)]),
])
suite.add_many("05_adversarial", [
    document([1, 2] * (MAX_T // 2)),
    document([2, 3] * (MAX_T // 2)),
    document([MAX_R] * (MAX_T // 2) + [1] * (MAX_T // 2)),
])


def random_document(rng, count):
    size = rng.choice([rng.randint(1, 10), rng.randint(1, 1000),
                       rng.randint(MAX_T // 2, MAX_T)])
    return document([rng.randint(1, MAX_R) for _ in range(size)])


suite.random_cases(random_document, seeds=32, per_seed=1)


def exhaustive_blocks():
    excluded = {tuple(values) for values in TINY + TRAPS}
    entries = []
    for size in (2, 3, 4):
        entries.extend(values for values in itertools.product(range(1, 4), repeat=size)
                       if values not in excluded)
    for index, values in enumerate(entries):
        yield f"g{index:03d}", document(list(values))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "every_position", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 3 \n 1  2 \n 4 \n 5 \n",
    "5\r\n3\r\n1\r\n2\r\n4\r\n5\r\n",
    "05\n3\n1\n2\n4\n5\n",
    "5\n03\n1\n2\n4\n5\n",
])
suite.add_many("11_state", [
    document([2, 1, 1] * (MAX_T // 3)),
    document([1, 2] * (MAX_T // 4)),
])
suite.add_many("12_numeric", [
    document([MAX_R, 1] * (MAX_T // 2)),
    document([1] * (MAX_T // 2) + [MAX_R] * (MAX_T // 2)),
    document([MAX_T - 1] + [1] * (MAX_T - 1)),
])
suite.add("13_long_run", "all_twos", document([2] * MAX_T))
suite.add("14_extreme", "max_plus_one", document([MAX_R] * (MAX_T - 1) + [1]))
suite.add("15_envelope", "no_final_newline", "5\n3\n1\n2\n4\n5", raw=True)
suite.add_many("15_envelope", [
    "5\n3\t1\t2\t4\t5\n",
    "5 \n3 \n1 \n2 \n4 \n5 \n",
    "005\n003\n01\n2\n4\n5\n",
])
suite.add("16_recursion", "deepest_chain", document([1] * MAX_T))
suite.add("17_memory", "largest_allocation", document([3] * MAX_T))
suite.add("18_precision", "off_by_one", document([MAX_T - index - (index % 2) for index in range(MAX_T - 1)] + [1]))
suite.skip("19_collision", "the solution indexes a boolean array directly and never hashes a key")
suite.add_many("20_heuristic_trap", [document(values) for values in TRAPS])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
