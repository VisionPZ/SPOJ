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

SAMPLE = (
    "4\n1 0\n3 1\n2 -1\n4 0\n"
    "4\n22 1\n9 1\n13 0\n21 -2\n"
    "3\n19 1\n9 -345\n17 0\n"
    "7\n2 2\n8 0\n5 -2\n7 1\n1 1\n9 1\n3 -3\n"
    "0\n"
)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        car_count = int(tokens[position])
        position += 1
        if car_count == 0:
            break
        placed = [0] * (car_count + 1)
        valid = True
        for current in range(1, car_count + 1):
            car = int(tokens[position])
            delta = int(tokens[position + 1])
            position += 2
            start = current + delta
            if start < 1 or start > car_count or placed[start] != 0:
                valid = False
            else:
                placed[start] = car
        lines.append(" ".join(map(str, placed[1:])) if valid else "-1")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1 2 3 4\n-1\n-1\n5 8 2 3 7 1 9\n"


def case(pairs):
    return f"{len(pairs)}\n" + "".join(f"{car} {delta}\n" for car, delta in pairs)


def document(cases):
    return "".join(case(pairs) for pairs in cases) + "0\n"


MAX_CARS = list(range(9001, 10001))
MAX_CASE_COUNT = 20
MAX_INPUT = document([[(car, -1000000) for car in MAX_CARS]] * MAX_CASE_COUNT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[(car, 0) for car in MAX_CARS]] * MAX_CASE_COUNT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SAMER08G", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([[(1, 0), (2, 0)]]),
    document([[(2, -1), (1, 1)]]),
    document([[(7, 0), (3, 0)]]),
    document([[(5, 1), (6, -1)]]),
])

suite.add_many("03_boundary", [
    document([[(1, 1), (2, -1)]]),
    document([[(10000, -1), (1, 1)]]),
    document([[(car, 0) for car in range(1, 1001)]]),
    document([[(car, 1) for car in range(1, 1001)]]),
    document([[(1, 2), (2, 0), (3, -2)]]),
    document([[(10000, 0), (1, 0)]]),
])

suite.add_many("04_structured", [
    document([[(car, 0) for car in range(101, 201)]]),
    document([[(101 - position, 101 - 2 * position) for position in range(1, 101)]]),
    document([[(car, 5) for car in range(1, 101)]]),
    document([[(car, 1 if car == 50 else 0) for car in range(1, 101)]]),
    document([[(car, 1 if position % 2 else -1)
               for position, car in enumerate(range(1, 101), 1)]]),
])

suite.add_many("05_adversarial", [
    document([[(car, 1000000) for car in range(1, 1001)]]),
    document([[(car, -1000000) for car in range(1, 1001)]]),
    document([[(car, 2 * (car % 2) - 1) for car in range(1, 1001)]]),
    document([[(car, 0) for car in range(1, 1000)] + [(1000, 1)]]),
    document([[(car, -1) for car in range(1, 1001)]]),
    document([[(car, 1 - car) for car in range(1, 1001)]]),
])


def random_case(rng):
    size = rng.choice([rng.randint(3, 5), rng.randint(3, 50), rng.randint(2, 1000)])
    cars = rng.sample(range(1, 10001), size)
    if rng.random() < 0.5:
        start_order = cars[:]
        rng.shuffle(start_order)
        current_order = cars[:]
        rng.shuffle(current_order)
        start_position = {car: index + 1 for index, car in enumerate(start_order)}
        return [(car, start_position[car] - current)
                for current, car in enumerate(current_order, 1)]
    return [(car, rng.choice([rng.randint(-size, size),
                              rng.randint(-1000000, 1000000), 0]))
            for car in cars]


def random_block(rng, count):
    return document([random_case(rng) for _ in range(rng.randint(1, 3))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[(1, first), (2, second)]
             for first in range(-2, 3) for second in range(-2, 3)]
    cases += [[(car, delta) for car, delta in zip((1, 2, 3), values)]
              for values in itertools.product(range(-2, 3), repeat=3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_max_grids", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 1  0 \n3 1\n 2 -1 \n4 0 \n 0 \n",
    "4\r\n1 0\r\n3 1\r\n2 -1\r\n4 0\r\n0\r\n",
    "\n\n4\n1 0\n\n3 1\n2 -1\n4 0\n\n0\n\n",
    "04\n01 00\n03 01\n02 -1\n04 00\n00\n",
])
suite.add_many("11_state", [
    document([[(9, 2), (4, 0), (6, -2)], [(9, 2), (4, 0), (6, -2)]]),
    document([[(9, 2), (4, 0), (6, -2)], [(6, -1), (4, 1), (9, 0)]]),
    document([[(2, 0), (1, 0)], [(1, 0), (2, 0)], [(2, 0), (1, 0)]]),
])
suite.add_many("12_numeric", [
    document([[(10000, 1000000), (1, -1000000)]]),
    document([[(1, -1), (10000, 1)]]),
    document([[(9999, 999999), (10000, -999999)]]),
])
suite.add("13_long_run", "ten_max_cases",
          document([[(car, 0) for car in range(1, 1001)] for _ in range(10)]))
suite.add("14_extreme", "combined_maxima",
          document([[(car, -1000000 if index % 2 else 1000000)
                     for index, car in enumerate(MAX_CARS)]]))
suite.add("15_envelope", "eof_without_terminator",
          document([[(3, 0), (4, 0)]])[:-2], raw=True)
suite.add("15_envelope", "tabs", "4\n1\t0\n3\t1\n2\t-1\n4\t0\n0\n")
suite.add("15_envelope", "trailing_spaces", "4 \n1 0 \n3 1 \n2 -1 \n4 0 \n0 \n")
suite.skip("16_recursion", "the placement loop is iterative, with no recursion at all")
suite.skip("17_memory", "one slot array of at most 1001 integers is the whole state")
suite.skip("18_precision", "positions are small integers, far inside exact 64-bit arithmetic")
suite.skip("19_collision", "slots are indexed directly by position, with no hashing anywhere")
suite.add_many("20_heuristic_trap", [
    document([[(10, 1), (20, 0), (30, -1)]]),
    document([[(5, 0), (6, 0), (7, 1)]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
