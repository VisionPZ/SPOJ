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

MAX_VALUE = 10 ** 18


def oracle(text):
    tokens = [int(value) for value in text.split()]
    count = tokens[0]
    numbers = tokens[1:1 + count]
    answer = 0
    for bit in range(61):
        has_zero = False
        has_one = False
        for value in numbers:
            if (value >> bit) & 1:
                has_one = True
            else:
                has_zero = True
        if has_zero and has_one:
            answer |= 1 << bit
    return str(answer) + "\n"


def brute_force(numbers):
    answer = 0
    for left in range(len(numbers)):
        for right in range(left + 1, len(numbers)):
            answer |= numbers[left] ^ numbers[right]
    return str(answer) + "\n"


def block(numbers):
    return str(len(numbers)) + "\n" + "".join(str(value) + "\n" for value in numbers)


def random_block(rng, count):
    return block([rng.randrange(MAX_VALUE + 1) for _ in range(max(2, count // 4))])


def exhaustive_blocks():
    values = list(range(16))
    cases = []
    for first in values:
        for second in values:
            cases.append(block([first, second]))
    for start in range(0, len(cases), 20):
        yield f"g{start:03d}", "".join(cases[start:start + 20])


assert oracle("3\n10\n15\n17\n") == "31\n"
assert brute_force([10, 15, 17]) == "31\n"
assert oracle("2\n0\n0\n") == "0\n"
assert oracle("3\n5\n5\n7\n") == brute_force([5, 5, 7]) == "2\n"
assert brute_force([1, 2, 4, 8]) == "15\n"

suite = Suite("NR2", oracle, ROOT)
suite.sample("3\n10\n15\n17\n")
suite.add_many("02_tiny", [
    block([0, 0, 0]),
    block([0, 1, 2]),
    block([5, 5, 7]),
    block([1, 2, 4]),
    block([MAX_VALUE, MAX_VALUE, 0]),
])
suite.add_many("03_boundary", [
    block([0, MAX_VALUE]),
    block([MAX_VALUE, MAX_VALUE - 1]),
    block([0, 1, 2, 3]),
    block([MAX_VALUE] * 100 + [0]),
])
suite.add_many("04_structured", [
    block([0] * 1000),
    block([MAX_VALUE] * 1000),
    block([MAX_VALUE if index % 2 else 0 for index in range(1000)]),
    block([1 << bit for bit in range(60)]),
    block(list(range(1000))),
])
suite.add("05_adversarial", "million", block([MAX_VALUE if index % 2 else 0 for index in range(1000000)]))
suite.random_cases(random_block, seeds=16, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million", block([random.Random(9).randrange(MAX_VALUE + 1) for _ in range(1000000)]))
suite.add("09_max_output", "one", block([MAX_VALUE]))
suite.add_many("10_format", [
    "3\n10\n15\n17\n".replace("\n", "\r\n"),
    " 3  10  15  17 \n",
    "3\n\n10\n\n15\n17\n",
])
suite.add_many("11_state", [
    block([0, 1] * 500),
    block([MAX_VALUE, 0] * 500),
    block(list(range(999, -1, -1))),
])
suite.add_many("12_numeric", [
    block([0, MAX_VALUE, (1 << 59), (1 << 59) - 1]),
    block([MAX_VALUE, MAX_VALUE - 1, MAX_VALUE - 2]),
    block([1, MAX_VALUE]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
