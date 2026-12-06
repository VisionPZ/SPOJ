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

MAX_NUMBER = 1000000
MAX_CASES = 100000
LARGEST_LOSING = 999960
SAMPLE = "3\n1\n2\n3\n"
SAMPLE_OUT = "Win\nLose\nWin\n"


class WinningTable:
    def __init__(self):
        self.square_values = []
        self.is_winning = bytearray(1)
        self.covered = 0

    def extend_to(self, limit):
        if limit <= self.covered:
            return
        square_root = len(self.square_values) + 1
        while square_root * square_root <= limit:
            self.square_values.append(square_root * square_root)
            square_root += 1
        self.is_winning.extend(bytes(limit + 1 - len(self.is_winning)))
        square_values = self.square_values
        is_winning = self.is_winning
        for value in range(self.covered + 1, limit + 1):
            for square in square_values:
                if square > value:
                    break
                if not is_winning[value - square]:
                    is_winning[value] = 1
                    break
        self.covered = limit

    def answer(self, numbers):
        if numbers:
            self.extend_to(max(numbers))
        return "".join(
            "Win\n" if self.is_winning[value] else "Lose\n" for value in numbers)


WINNING_TABLE = WinningTable()


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    numbers = [int(token) for token in tokens[1:1 + case_count]]
    return WINNING_TABLE.answer(numbers)


def make_input(numbers):
    return str(len(numbers)) + "\n" + "".join(str(value) + "\n" for value in numbers)


def losing_values(limit):
    WINNING_TABLE.extend_to(limit)
    return [value for value in range(limit + 1) if not WINNING_TABLE.is_winning[value]]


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


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("6\n0\n1\n2\n3\n4\n5\n") == "Lose\nWin\nLose\nWin\nWin\nLose\n"
assert oracle("1\n1000000\n") == "Win\n"
assert oracle("1\n999960\n") == "Lose\n"
assert losing_values(300)[:30] == [
    0, 2, 5, 7, 10, 12, 15, 17, 20, 22, 34, 39, 44, 52, 57, 62, 65, 67, 72, 85,
    95, 109, 119, 124, 127, 130, 132, 137, 142, 147]

suite = Suite("VECTAR11", oracle, ROOT)
suite.sample(SAMPLE)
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
    make_input([value for value in losing_values(200) for _ in range(5)]),
    make_input([root * root for root in range(1, 301)]),
    make_input([root * root - 1 for root in range(2, 302)]),
    make_input(list(range(500000, 500150))),
])
suite.add("05_adversarial", "max", make_input([MAX_NUMBER] * (MAX_CASES - 1) + [LARGEST_LOSING]))
suite.random_cases(random_block, seeds=16, per_seed=120)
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

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
