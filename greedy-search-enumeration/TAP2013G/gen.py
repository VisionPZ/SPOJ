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

SAMPLE = "3\n2 1 1000000000\n1 1 2\n"
MAX_SIZE = 100000
MAX_VALUE = 1000000000


def greedy(quadradonia, nlogonia):
    opponents = sorted(quadradonia)
    mine = sorted(nlogonia)
    wins = 0
    opponent = 0
    for skill in mine:
        if skill > opponents[opponent]:
            wins += 1
            opponent += 1
    return wins


def brute(quadradonia, nlogonia):
    best = 0
    for order in itertools.permutations(nlogonia):
        wins = sum(1 for mine, theirs in zip(order, quadradonia) if mine > theirs)
        best = max(best, wins)
    return best


for trial in range(200):
    generator = random.Random(4200 + trial)
    size = generator.randint(1, 6)
    quadradonia = [generator.randint(1, 5) for _ in range(size)]
    nlogonia = [generator.randint(1, 5) for _ in range(size)]
    assert greedy(quadradonia, nlogonia) == brute(quadradonia, nlogonia), (
        quadradonia, nlogonia)


def oracle(text):
    tokens = text.split()
    position = 0
    size = int(tokens[position])
    position += 1
    quadradonia = [int(tokens[position + offset]) for offset in range(size)]
    position += size
    nlogonia = [int(tokens[position + offset]) for offset in range(size)]
    return f"{greedy(quadradonia, nlogonia)}\n"


assert oracle(SAMPLE) == "1\n"
assert oracle("4\n6 3 1 4\n2 7 4 3\n") == "3\n"


def document(quadradonia, nlogonia):
    return (f"{len(quadradonia)}\n"
            + " ".join(map(str, quadradonia)) + "\n"
            + " ".join(map(str, nlogonia)) + "\n")


MAX_INPUT = document([MAX_VALUE] * MAX_SIZE, [MAX_VALUE] * MAX_SIZE)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1] * MAX_SIZE, [MAX_VALUE] * MAX_SIZE)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TAP2013G", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "second", "4\n6 3 1 4\n2 7 4 3\n")
suite.add_many("02_tiny", [
    document([1], [1]),
    document([1], [2]),
    document([2], [1]),
    document([MAX_VALUE], [MAX_VALUE]),
    document([MAX_VALUE], [1]),
    document([1], [MAX_VALUE]),
])
suite.add_many("03_boundary", [
    document([1, 1], [1, 1]),
    document([1, 1], [MAX_VALUE, MAX_VALUE]),
    document([MAX_VALUE, MAX_VALUE], [1, 1]),
    document([1, MAX_VALUE], [MAX_VALUE, 1]),
    document([1, MAX_VALUE], [1, MAX_VALUE]),
    document([MAX_VALUE - 1, MAX_VALUE], [MAX_VALUE, MAX_VALUE - 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001)), list(range(1, 1001))),
    document(list(range(1, 1001)), list(range(2, 1002))),
    document(list(range(1000, 0, -1)), list(range(1, 1001))),
    document([7] * 1000, [7] * 1000),
    document([7] * 1000, [8] * 1000),
    document([index % 10 + 1 for index in range(1000)],
             [(index * 7) % 10 + 1 for index in range(1000)]),
    document([1 if index % 2 else MAX_VALUE for index in range(1000)],
             [MAX_VALUE if index % 2 else 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([MAX_VALUE] * 1000, [1] * 1000),
    document([1] * 1000, [MAX_VALUE] * 1000),
    document(list(range(1, 1001)), list(range(1000, 0, -1))),
    document([2 * index + 1 for index in range(500)],
             [2 * index + 2 for index in range(500)]),
    document([500000000 + index for index in range(1000)],
             [499999999 + index for index in range(1000)]),
])


def random_document(rng, count):
    size = rng.randint(1, count * 10)
    return document([rng.randint(1, MAX_VALUE) for _ in range(size)],
                    [rng.randint(1, MAX_VALUE) for _ in range(size)])


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in (2, 3):
        for quadradonia in itertools.product((2, 3), repeat=size):
            for nlogonia in itertools.product((2, 3), repeat=size):
                cases.append(document(list(quadradonia), list(nlogonia)))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_wins", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 2  1  1000000000 \n 1 1 2 \n",
    "3\n2 1 1000000000\n1 1 2\n\n",
    "3\r\n2 1 1000000000\r\n1 1 2\r\n",
])
suite.skip("11_state", "the input holds a single test case, so nothing survives between cases")
suite.add_many("12_numeric", [
    document([MAX_VALUE] * 1000, [MAX_VALUE] * 1000),
    document([MAX_VALUE - 1] * 1000, [MAX_VALUE] * 1000),
    document([1] * 1000, [2] * 1000),
    document([MAX_VALUE] * 1000, [MAX_VALUE - 1] * 1000),
])
suite.add("13_long_run", "alternating", document(
    [1 if index % 2 == 0 else MAX_VALUE for index in range(MAX_SIZE)],
    [MAX_VALUE if index % 2 == 0 else 1 for index in range(MAX_SIZE)]))
suite.add("14_extreme", "combined_maxima", document(
    [1 + index * 10000 for index in range(MAX_SIZE)],
    [MAX_VALUE - index * 10000 for index in range(MAX_SIZE)]))
suite.add("15_envelope", "no_final_newline", "3\n2 1 1000000000\n1 1 2", raw=True)
suite.add("15_envelope", "tabs", "3\n2\t1\t1000000000\n1\t1\t2\n")
suite.add("15_envelope", "trailing_spaces", "3 \n2 1 1000000000 \n1 1 2 \n")
suite.skip("16_recursion", "the algorithm is iterative with two pointers, no recursion")
suite.add("17_memory", "two_arrays", document(
    [1 + index for index in range(MAX_SIZE)],
    [MAX_VALUE - index for index in range(MAX_SIZE)]))
suite.skip("18_precision", "all comparisons are exact integers below 2^31, with no floating point")
suite.skip("19_collision", "the solution sorts arrays and never hashes a key")
suite.add_many("20_heuristic_trap", [
    document([3, 5], [2, 4]),
    document([1, MAX_VALUE], [MAX_VALUE - 1, 2]),
    document([3, 5, 7, 9, 11, 13], [2, 4, 6, 8, 10, 12]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
