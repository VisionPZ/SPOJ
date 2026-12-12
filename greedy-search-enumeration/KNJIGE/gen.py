#!/usr/bin/env python3
import itertools
import math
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

SAMPLE = "3\n3\n2\n1\n"
MAX_SIZE = 300000


def document(pile):
    return f"{len(pile)}\n" + "\n".join(str(book) for book in pile) + "\n"


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    pile = [int(token) for token in tokens[1:1 + count]]
    expected = count
    kept = 0
    for book in reversed(pile):
        if book == expected:
            kept += 1
            expected -= 1
    return f"{count - kept}\n"


def brute_distances(size):
    target = tuple(range(1, size + 1))
    distance = {target: 0}
    pending = deque([target])
    while pending:
        state = pending.popleft()
        for index in range(1, size):
            following = state[1:index + 1] + (state[0],) + state[index + 1:]
            if following not in distance:
                distance[following] = distance[state] + 1
                pending.append(following)
    return distance


for size in range(1, 8):
    distances = brute_distances(size)
    assert len(distances) == math.factorial(size), size
    for pile in itertools.permutations(range(1, size + 1)):
        assert oracle(document(list(pile))) == f"{distances[pile]}\n", (size, pile)


assert oracle(SAMPLE) == "2\n"
assert oracle(document([1, 2, 5, 3, 4])) == "4\n"
assert oracle(document([2, 1])) == "1\n"

MAX_INPUT = document(list(range(1, MAX_SIZE + 1)))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(list(range(MAX_SIZE, 0, -1)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == f"{MAX_SIZE - 1}\n"

suite = Suite("KNJIGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1, 2]),
    document([2, 1]),
])
suite.add_many("03_boundary", [
    document([1, 2, 3, 4, 5, 6]),
    document([6, 5, 4, 3, 2, 1]),
    document(list(range(2, MAX_SIZE + 1)) + [1]),
    document([1] + list(range(MAX_SIZE, 1, -1))),
])
suite.add_many("04_structured", [
    document(list(range(1000, 0, -1))),
    document([book for pair in range(1, 1001, 2) for book in (pair + 1, pair)]),
    document(list(range(501, 1001)) + list(range(1, 501))),
    document(list(range(500, 0, -1)) + list(range(1000, 500, -1))),
])
suite.add_many("05_adversarial", [
    document(list(range(100000, 0, -1))),
    document([200000] + list(range(1, 200000))),
])


def random_block(rng, count):
    size = rng.randint(100, 100 * count)
    return document(rng.sample(range(1, size + 1), size))


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for size in range(4, 6):
        for pile in itertools.permutations(range(1, size + 1)):
            yield f"n{size}_{''.join(str(book) for book in pile)}", document(list(pile))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_sorted", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_reversed", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "3 3 2 1\n",
    "3\n\n3\n\n2\n\n1\n\n",
    " 3 \n 3  2  1 \n",
    "3\n003\n002\n001\n",
])
suite.add_many("11_state", [
    document([2, 1, 3, 5, 4, 6]),
    document([2, 1, 3, 5, 4, 6, 8, 7]),
    document([6, 5, 4, 3, 2, 1, 7]),
    document([1, 3, 2, 4, 6, 5, 7]),
])
suite.add_many("12_numeric", [
    document(list(range(1, MAX_SIZE + 1, 2)) + list(range(2, MAX_SIZE + 1, 2))),
    document([MAX_SIZE, MAX_SIZE - 1] + list(range(1, MAX_SIZE - 1))),
    document([2, 1] + list(range(3, MAX_SIZE + 1))),
])
suite.add("13_long_run", "half_run",
          document(random.Random(777).sample(range(1, 150001), 150000)
                   + list(range(150001, MAX_SIZE + 1))))
suite.add("13_long_run", "rotation",
          document(list(range(1000, MAX_SIZE + 1)) + list(range(1, 1000))))
suite.add("14_extreme", "max_answer", document([MAX_SIZE] + list(range(1, MAX_SIZE))))
suite.add("15_envelope", "no_final_newline", "3\n3\n2\n1", raw=True)
suite.add("15_envelope", "tabs", "3\n3\t2\t1\n", raw=True)
suite.add("15_envelope", "crlf", "3\r\n3\r\n2\r\n1\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "3 \n3 \n2 \n1 \n", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n0003\n0002\n0001\n", raw=True)
suite.add("17_memory", "max_table",
          document(random.Random(99).sample(range(1, MAX_SIZE + 1), MAX_SIZE)))
suite.add_many("20_heuristic_trap", [
    document([1, 2, 3, 6, 4, 5]),
    document([1, 2, 3, 7, 4, 5, 6]),
    document([1, 2, 3, 4, 8, 5, 6, 7]),
])
suite.skip("16_recursion", "The suffix scan is iterative over one array; the statement has no recursive structure.")
suite.skip("18_precision", "Every value is an integer book label; the statement has no floating point.")
suite.skip("19_collision", "The solution indexes an array by book number and uses no hash container.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
