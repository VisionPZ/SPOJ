#!/usr/bin/env python3
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for ancestor in ROOT.parents:
    tools_dir = ancestor / "skills" / "spoj" / "tools"
    if (tools_dir / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(tools_dir))
        break
from spoj_hardcases import Suite

MAX_NUMBER = 1000000
MAX_CASES = 100000
LARGEST_LOSING = 999960
MAX_INPUT_BYTES = 800007
MAX_OUTPUT_BYTES = 500000
SAMPLE_INPUT = "3\n1\n2\n3\n"
SAMPLE_OUTPUT = "Win\nLose\nWin\n"


class LosingPredecessorTable:
    def __init__(self):
        self.square_values = tuple(
            root * root for root in range(1, 1001) if root * root <= MAX_NUMBER)
        self.predecessor_counts = array("H", [0]) * (MAX_NUMBER + 1)
        self.ready = False

    def build(self):
        if self.ready:
            return
        predecessor_counts = self.predecessor_counts
        square_values = self.square_values
        for value in range(MAX_NUMBER + 1):
            if predecessor_counts[value]:
                continue
            for square in square_values:
                target = value + square
                if target > MAX_NUMBER:
                    break
                predecessor_counts[target] += 1
        self.ready = True

    def answer(self, numbers):
        self.build()
        return "".join(
            "Win\n" if self.predecessor_counts[value] else "Lose\n"
            for value in numbers)


TABLE = LosingPredecessorTable()


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    numbers = [int(token) for token in tokens[1:1 + case_count]]
    return TABLE.answer(numbers)


def make_input(numbers):
    return str(len(numbers)) + "\n" + "".join(str(value) + "\n" for value in numbers)


def table_losing_values(limit):
    TABLE.build()
    return [value for value in range(limit + 1) if not TABLE.predecessor_counts[value]]


def reference_losing_values(limit):
    square_values = []
    root = 1
    while root * root <= limit:
        square_values.append(root * root)
        root += 1
    winning = bytearray(limit + 1)
    losing = []
    for value in range(limit + 1):
        is_winning = False
        for square in square_values:
            if square > value:
                break
            if not winning[value - square]:
                is_winning = True
                break
        winning[value] = 1 if is_winning else 0
        if not is_winning:
            losing.append(value)
    return losing


def random_block(rng, count):
    numbers = []
    for _ in range(count):
        if rng.random() < 0.6:
            numbers.append(rng.randint(0, MAX_NUMBER))
        else:
            numbers.append(rng.randint(0, 1000))
    return make_input(numbers)


def exhaustive_blocks():
    for start in range(0, 1000, 100):
        yield f"n{start:04d}", make_input(list(range(start, start + 100)))


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("6\n0\n1\n2\n3\n4\n5\n") == "Lose\nWin\nLose\nWin\nWin\nLose\n"
assert oracle("1\n1000000\n") == "Win\n"
assert oracle("1\n999960\n") == "Lose\n"
assert table_losing_values(20000) == reference_losing_values(20000)
assert not TABLE.predecessor_counts[LARGEST_LOSING]
assert TABLE.predecessor_counts[MAX_NUMBER]

suite = Suite(
    "VECTAR11", oracle, ROOT, level=2,
    max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE_INPUT)
suite.add_many("02_tiny", [
    make_input([0]),
    make_input([1]),
    make_input([2]),
    make_input([3]),
    make_input([0, 1]),
    make_input([1, 2, 3, 4, 5]),
    make_input([2, 5, 7, 10]),
])
suite.add_many("03_boundary", [
    make_input([MAX_NUMBER]),
    make_input([MAX_NUMBER - 1]),
    make_input([MAX_NUMBER - 1, MAX_NUMBER]),
    make_input([0, MAX_NUMBER]),
    make_input([998001, 998002]),
    make_input([996004, 998001, MAX_NUMBER]),
    make_input([9, 10, 16, 17]),
])
suite.add_many("04_structured", [
    make_input(list(range(1, 401))),
    make_input(list(range(400, 0, -1))),
    make_input([MAX_NUMBER] * 300),
    make_input([LARGEST_LOSING] * 300),
    make_input([1, 2] * 100),
    make_input([value for value in table_losing_values(200) for _ in range(5)]),
    make_input([root * root for root in range(1, 301)]),
    make_input([root * root - 1 for root in range(2, 302)]),
    make_input(list(range(500000, 500150))),
])
suite.add("05_adversarial", "max", make_input([MAX_NUMBER] * (MAX_CASES - 1) + [LARGEST_LOSING]))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max", make_input([MAX_NUMBER] * MAX_CASES))
suite.add("09_max_output", "max", make_input([LARGEST_LOSING] * MAX_CASES))
suite.add_many("10_format", [
    "3\r\n1\r\n2\r\n3\r\n",
    "\n\n3\n\n1\n2\n3\n\n\n",
    "3\n 1 \n 2 \n 3 \n",
    "2\n8\n9",
    "5\n1\n\n4\n\n9\n\n16\n\n25\n",
    "4\r\n10\r\n11\r\n12\r\n13\r\n",
])
suite.add_many("11_state", [
    make_input([MAX_NUMBER, 0] * 100),
    make_input(list(range(1, 51)) * 4),
    make_input([LARGEST_LOSING, LARGEST_LOSING, MAX_NUMBER, MAX_NUMBER - 1] * 50),
    make_input([0] * 100),
])
suite.add_many("12_numeric", [
    make_input([root * root for root in range(1, 1001)]),
    make_input([MAX_NUMBER, MAX_NUMBER - 1, MAX_NUMBER - 2, LARGEST_LOSING, LARGEST_LOSING - 1]),
    make_input(list(range(999950, 999961))),
    make_input([1, 4, 9, 15, 16, 24, 25, 26]),
])
suite.add("13_long_run", "sweep", make_input(list(range(1, MAX_CASES + 1))))
suite.add("14_extreme", "alternate",
          make_input([0, MAX_NUMBER, 1, MAX_NUMBER - 1] * (MAX_CASES // 4)))
suite.add("15_envelope", "top",
          make_input([MAX_NUMBER - (index % 5000) for index in range(MAX_CASES)]))
suite.add("16_recursion", "chain", make_input(list(range(1, 2001))))
suite.add("17_memory", "alternate",
          make_input([MAX_NUMBER if index % 2 == 0 else MAX_NUMBER - 1
                      for index in range(MAX_CASES)]))
suite.skip("18_precision",
           "The game uses integer win and lose states only, with no floating point arithmetic.")
suite.skip("19_collision",
           "No hashing or keyed lookup is used; answers come from a dense boolean table indexed by the number.")
trap_numbers = []
for value in table_losing_values(5000):
    trap_numbers.append(value)
    trap_numbers.append(value + 1)
suite.add("20_heuristic_trap", "parity", make_input(trap_numbers))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
