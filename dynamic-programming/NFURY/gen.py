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

SAMPLE = "4\n1\n2\n3\n10\n"
LIMIT = 1000

PIECES = [0] * (LIMIT + 1)
for area in range(1, LIMIT + 1):
    best = area
    side = 1
    while side * side <= area:
        best = min(best, PIECES[area - side * side] + 1)
        side += 1
    PIECES[area] = best


def brute(value):
    squares = [side * side for side in range(1, int(value ** 0.5) + 1)]
    distances = {value: 0}
    pending = deque([value])
    while pending:
        current = pending.popleft()
        if current == 0:
            return distances[current]
        for square in squares:
            if square > current:
                break
            following = current - square
            if following not in distances:
                distances[following] = distances[current] + 1
                pending.append(following)
    return distances[0]


for value in range(1, 101):
    assert PIECES[value] == brute(value), value


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    return "\n".join(str(PIECES[int(tokens[1 + index])]) for index in range(count)) + "\n"


assert oracle(SAMPLE) == "1\n2\n3\n2\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


generator = random.Random(20261212)
MAX_INPUT = document([1000] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([7] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NFURY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2, 3]),
    document([4, 5, 6, 7, 8]),
])
suite.add_many("03_boundary", [
    document([1000]),
    document([999, 1000]),
    document([961, 999]),
])
suite.add_many("04_structured", [
    document(list(range(1, 51))),
    document(list(range(100, 0, -1))),
    document([500] * 50),
    document([7, 7, 7, 8, 8, 8, 9, 9, 9]),
])
suite.add_many("05_adversarial", [
    document([23, 31, 43]),
    document([7, 15, 23, 28, 31, 39, 47]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, LIMIT + 1))
    for index in range(0, len(values), 100):
        yield f"g{index:03d}", document(values[index:index + 100])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_max_areas", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_four_squares", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 1 \n 2 \n 3 \n 10 \n",
    "4\r\n1\r\n2\r\n3\r\n10\r\n",
    "4\n\n1\n\n2\n\n3\n\n10\n",
    "4\t\n1\t2\t3\t10\n",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([1000, 1, 1000, 1, 1000]),
    document([12, 12, 18, 18]),
])
suite.add_many("12_numeric", [
    document([1000, 999, 998, 997]),
    document([1] * 1000),
])
suite.add("13_long_run", "hundred_thousand_999", document([999] * 100000))
suite.add("14_extreme", "alternating_min_max", document([1, 1000] * 50000))
suite.add("15_envelope", "no_final_newline", "4\n1\n2\n3\n10", raw=True)
suite.add("15_envelope", "tabs", "4\n1\t2\t3\t10\n")
suite.add("15_envelope", "leading_zeros", "4\n01\n02\n003\n010\n")
suite.skip("16_recursion", "the solution is an iterative table with no recursion")
suite.skip("17_memory", "A is at most 1000, so the whole table fits in a few kilobytes")
suite.skip("18_precision", "all arithmetic is exact integer counting far below 2^31")
suite.skip("19_collision", "no hashing or keyed lookup appears anywhere in the solution")
suite.add_many("20_heuristic_trap", [
    document([12]),
    document([18, 23]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
