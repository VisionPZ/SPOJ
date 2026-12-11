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

SAMPLE = "10 1 10 2 1\n"


def parse(text):
    values = text.split()
    return tuple(int(values[index]) for index in range(5))


def oracle(text):
    floors, start, goal, up, down = parse(text)
    seen = {start}
    frontier = deque([(start, 0)])
    while frontier:
        floor, presses = frontier.popleft()
        if floor == goal:
            return f"{presses}\n"
        for next_floor in (floor + up, floor - down):
            if 1 <= next_floor <= floors and next_floor not in seen:
                seen.add(next_floor)
                frontier.append((next_floor, presses + 1))
    return "use the stairs\n"


def brute(floors, start, goal, up, down, limit=12):
    frontier = [(start, 0)]
    best = None
    for _ in range(limit + 1):
        following = []
        for floor, presses in frontier:
            if floor == goal:
                best = presses if best is None else min(best, presses)
                continue
            for next_floor in (floor + up, floor - down):
                if 1 <= next_floor <= floors:
                    following.append((next_floor, presses + 1))
        frontier = following
    return best


assert oracle(SAMPLE) == "6\n"
assert oracle("100 2 1 1 0\n") == "use the stairs\n"

for trial in range(200):
    generator = random.Random(7300 + trial)
    floors = generator.randint(1, 8)
    start = generator.randint(1, floors)
    goal = generator.randint(1, floors)
    up = generator.randint(0, 5)
    down = generator.randint(0, 5)
    expected = brute(floors, start, goal, up, down)
    actual = oracle(f"{floors} {start} {goal} {up} {down}\n").strip()
    if expected is None:
        assert actual == "use the stairs", (floors, start, goal, up, down, actual)
    else:
        assert actual == str(expected), (floors, start, goal, up, down, actual, expected)


def document(values):
    return " ".join(map(str, values)) + "\n"


generator = random.Random(20261210)
MAX_INPUT = document([1000000, generator.randint(1, 1000000), generator.randint(1, 1000000),
                      generator.randint(0, 1000), generator.randint(0, 1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([100, 2, 1, 0, 0])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ELEVTRBL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5, 3, 3, 1, 1]),
    document([5, 1, 5, 1, 1]),
    document([5, 1, 5, 4, 2]),
    document([5, 2, 4, 0, 0]),
    document([10, 10, 1, 3, 4]),
])
suite.add_many("03_boundary", [
    document([1000000, 1, 1000000, 1, 1]),
    document([1000000, 1000000, 1, 1, 1]),
    document([1, 1, 1, 1000000, 1000000]),
])
suite.add_many("04_structured", [
    document([100, 1, 100, 1, 0]),
    document([100, 100, 1, 0, 1]),
    document([100, 1, 100, 50, 49]),
])
suite.add_many("05_adversarial", [
    document([10, 1, 10, 0, 0]),
    document([10, 1, 10, 0, 1]),
    document([10, 1, 10, 1, 0]),
    document([10, 5, 5, 0, 0]),
])

random_cases = range(32)


def random_block(generator, count):
    floors = generator.randint(1, 1000000)
    return document([floors, generator.randint(1, floors), generator.randint(1, floors),
                     generator.randint(0, 1000), generator.randint(0, 1000)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for floors in range(1, 5):
        for start in range(1, floors + 1):
            for goal in range(1, floors + 1):
                for up in (0, 1, 2):
                    for down in (0, 1):
                        yield (f"g{floors}{start}{goal}{up}{down}",
                               document([floors, start, goal, up, down]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "maximum_building", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "stairs_message", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10  1  10  2  1 \n",
    "10 1 10 2 1\r\n",
])
suite.add("12_numeric", "huge_moves", document([1000000, 1, 1000000, 1000000, 1000000]))
suite.add("13_long_run", "one_floor_steps", document([1000000, 500001, 499999, 1, 1]))
suite.add("14_extreme", "combined_maxima", document([1000000, 500000, 1, 1, 1]))
suite.add("15_envelope", "no_final_newline", "10 1 10 2 1", raw=True)
suite.add("15_envelope", "tabs", "10\t1\t10\t2\t1\n")
suite.skip("11_state", "each run is one line with a fresh distance array")
suite.skip("16_recursion", "breadth-first search uses an explicit queue")
suite.skip("17_memory", "a distance array of a million integers")
suite.skip("18_precision", "press counts are exact integers")
suite.skip("19_collision", "floors are indexed directly, never hashed")
suite.skip("20_heuristic_trap", "breadth-first search is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
