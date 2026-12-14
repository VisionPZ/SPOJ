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

SAMPLE = "4\n1 2 10\n2 2 100\n3 2 300\n4 25 900\n"


def min_drops(balls, floors):
    capacity = [0] * (balls + 1)
    drops = 0
    while capacity[balls] < floors:
        drops += 1
        for ball in range(balls, 0, -1):
            capacity[ball] = capacity[ball] + capacity[ball - 1] + 1
    return drops


def brute(balls, floors):
    best = [[0] * (floors + 1) for _ in range(balls + 1)]
    for floor in range(1, floors + 1):
        best[1][floor] = floor
    for ball in range(2, balls + 1):
        for floor in range(1, floors + 1):
            value = 10 ** 9
            for pivot in range(1, floor + 1):
                value = min(value, 1 + max(best[ball - 1][pivot - 1],
                                          best[ball][floor - pivot]))
            best[ball][floor] = value
    return best[balls][floors]


for ball_count in range(1, 7):
    for floor_count in range(1, 41):
        assert min_drops(ball_count, floor_count) == brute(ball_count, floor_count)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        number = int(tokens[position])
        balls = int(tokens[position + 1])
        floors = int(tokens[position + 2])
        position += 3
        lines.append(f"{number} {min_drops(balls, floors)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1 4\n2 14\n3 24\n4 10\n"


def document(cases):
    text = f"{len(cases)}\n"
    for number, balls, floors in cases:
        text += f"{number} {balls} {floors}\n"
    return text


MAX_INPUT = document([(number, 50, 1000) for number in range(1, 1001)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(number, 1, 1000) for number in range(1, 1001)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PRUBALL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 1, 2)]),
    document([(1, 50, 1)]),
    document([(1, 2, 1)]),
    document([(1, 1, 3), (2, 2, 3)]),
])
suite.add_many("03_boundary", [
    document([(1, 1, 1000)]),
    document([(1, 50, 1000)]),
    document([(1, 2, 1000)]),
    document([(1, 49, 1000)]),
    document([(1, 50, 999)]),
])
suite.add_many("04_structured", [
    document([(number, 2, 10) for number in range(1, 21)]),
    document([(number, 2, number) for number in range(1, 31)]),
    document([(number, 2, 31 - number) for number in range(1, 31)]),
    document([(number, 1 + number % 2, 1000) for number in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(1, 2, 999)]),
    document([(1, 3, 1000)]),
    document([(1, 25, 900)]),
    document([(1, 4, 1000)]),
])

suite.random_cases(lambda rng, count: document(
    [(number, rng.randint(1, 50), rng.randint(1, 1000))
     for number in range(1, count + 1)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(balls, floors) for balls in range(1, 5) for floors in range(1, 11)]
    for index in range(0, len(cases), 10):
        block = cases[index:index + 10]
        yield f"g{index:03d}", document(
            [(number, balls, floors)
             for number, (balls, floors) in enumerate(block, start=1)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "one_ball_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  2  10 \n",
    "2\n\n1 2 100\n\n2 25 900\n",
    "3\n1 1 1\n2 50 1000\n3 2 2\n",
    "1\n1 2 10   \n",
])
suite.add_many("11_state", [
    document([(1, 2, 100), (2, 2, 100)]),
    document([(1, 2, 100), (2, 50, 2)]),
    document([(1, 50, 1000), (2, 1, 1000), (3, 50, 1000)]),
])
suite.add("12_numeric", "extremes",
          document([(1, 50, 1000), (2, 1, 1000), (3, 50, 1), (4, 1, 1), (5, 2, 1000)]))
suite.add("13_long_run", "thousand_same", document([(number, 25, 900) for number in range(1, 1001)]))
suite.add("14_extreme", "alternating_maxima",
          document([(number, 50 if number % 2 else 1, 1000) for number in range(1, 1001)]))
suite.add("15_envelope", "no_final_newline", "1\n1 1 1000", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t1\t1000\n2\t50\t1\n")
suite.add("15_envelope", "crlf", "1\r\n1 2 1000\r\n")
suite.add("15_envelope", "leading_zeros", "2\n0001 0001 0010\n0002 0002 0100\n")
suite.add("16_recursion", "linear_chain", document([(1, 1, 999)]))
suite.skip("17_memory", "the whole state is a fixed 51 by 1001 capacity table")
suite.skip("18_precision", "all arithmetic is exact small-integer addition, with no rounding")
suite.skip("19_collision", "no hashing or keyed container is used anywhere in the algorithm")
suite.add("20_heuristic_trap", "more_than_two_balls",
          document([(1, 3, 1000), (2, 4, 1000), (3, 5, 1000)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
