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

SAMPLE = "3 5\n0 1\n1 3\n1 4\n0 0\n"


def count_ways(people, gifts):
    ways = [0] * (gifts + 1)
    ways[0] = 1
    for low, high in people:
        prefix = [0] * (gifts + 1)
        for value in range(gifts + 1):
            prefix[value] = ways[value] + (prefix[value - 1] if value else 0)
        following = [0] * (gifts + 1)
        for value in range(gifts + 1):
            right = value - low
            left = value - high - 1
            total = 0
            if right >= 0:
                total += prefix[right]
            if left >= 0:
                total -= prefix[left]
            following[value] = total
        ways = following
    return ways[gifts]


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    lines = []
    while True:
        girlfriend_count = tokens[position]
        gift_count = tokens[position + 1]
        position += 2
        if girlfriend_count == 0 and gift_count == 0:
            break
        people = []
        for _ in range(girlfriend_count):
            people.append((tokens[position], tokens[position + 1]))
            position += 2
        lines.append(str(count_ways(people, gift_count)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n"
assert count_ways([(0, 10)], 3) == 1
assert count_ways([(2, 3)], 1) == 0


def document(cases):
    text = ""
    for people, gifts in cases:
        text += f"{len(people)} {gifts}\n"
        for low, high in people:
            text += f"{low} {high}\n"
    return text + "0 0\n"


def random_case(rng):
    people_count = rng.randint(1, 20)
    gifts = rng.randint(1, 100)
    people = []
    for _ in range(people_count):
        low = rng.randint(0, 100)
        people.append((low, rng.randint(low, 100)))
    return people, gifts


generator = random.Random(20261212)
MAX_CASES = [random_case(generator) for _ in range(200)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
WIDE_CASES = [([(0, 100)] * 20, 100) for _ in range(199)]
WIDE_INPUT = document(WIDE_CASES)
WIDE_EXPECTED = oracle(WIDE_INPUT)

suite = Suite("BEHAPPY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([(0, 0)], 1)]),
    document([([(1, 1)], 1)]),
    document([([(2, 3)], 1)]),
    document([([(0, 1)], 2)]),
])
suite.add_many("03_boundary", [
    document([([(0, 100)], 100)]),
    document([([(100, 100)], 100)]),
    document([([(0, 100)] * 20, 1)]),
    document([([(0, 0)] * 20, 100)]),
])
suite.add_many("04_structured", [
    document([([(0, 5)] * 20, 100)]),
    document([([(5, 5)] * 20, 100)]),
    document([([(person, person) for person in range(20)], 190)]),
    document([([(person, 100 - person) for person in range(20)], 500)]),
])
suite.add_many("05_adversarial", [
    document([([(5, 5)] * 20, 99)]),
    document([([(0, 100)] * 20, 100)]),
    document([([(0, 0)] * 19 + [(100, 100)], 100)]),
])
suite.random_cases(lambda rng, count: document([random_case(rng) for _ in range(rng.randint(1, 3))]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for gifts in range(1, 6):
        for low in range(0, 3):
            for high in range(low, 4):
                cases.append(([(low, high)], gifts))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_bounds", WIDE_INPUT, expected=WIDE_EXPECTED)
suite.add_many("10_format", [
    " 3  5 \n 0  1 \n 1  3 \n 1  4 \n 0  0 \n",
    "3 5\r\n0 1\r\n1 3\r\n1 4\r\n0 0\r\n",
])
suite.add_many("11_state", [
    document([([(0, 2)], 3), ([(0, 2)], 3)]),
    document([([(0, 2)], 3), ([(1, 2)], 3)]),
])
suite.add("12_numeric", "largest_single_answer", document([([(0, 100)] * 20, 99)]))
suite.add("13_long_run", "hundred_cases", document([([(0, 50)] * 20, 100) for _ in range(100)]))
suite.add("14_extreme", "combined_maxima", document(
    [([(0, 100)] * 20, 100), ([(0, 0)] * 20, 100), ([(1, 5)] * 20, 100)]))
suite.add("15_envelope", "no_final_newline", "1 3\n0 3\n0 0", raw=True)
suite.add("15_envelope", "tabs", "1\t3\n0\t3\n0 0\n")
suite.add("15_envelope", "leading_zeros", "01 003\n000 003\n0 0\n")
suite.skip("16_recursion", "the distribution count is a bottom-up table over people")
suite.skip("17_memory", "each table row holds at most 101 big integers")
suite.add("18_precision", "beyond_64_bit", document([([(0, 100)] * 19, 100)]))
suite.skip("19_collision", "the solution uses dense arrays and no hashing")
suite.add("20_heuristic_trap", "greedy_trap", document(
    [([(0, 10), (0, 10), (10, 10)], 10)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
