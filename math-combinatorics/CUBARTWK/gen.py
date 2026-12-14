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

SAMPLE = """5 5
1 2 3 4 5
1 2 3 4 5
5 5
2 5 4 1 3
4 1 5 3 2
5 5
1 2 3 4 5
3 3 3 4 5
3 3
7 7 7
7 7 7
3 3
4 4 4
4 3 4
4 3
4 2 2 4
4 2 1
4 4
2 8 8 8
2 3 8 3
10 10
9 9 9 9 9 9 9 9 9 9
9 9 9 9 9 9 9 9 9 9
10 9
20 1 20 20 20 20 20 18 20 20
20 20 20 20 7 20 20 20 20
0 0
"""

SAMPLE_OUTPUT = "15\n15\n21\n21\n15\n13\n32\n90\n186\n"


def formula(front, side):
    total = sum(front) + sum(side)
    for value in range(1, 21):
        total -= value * min(front.count(value), side.count(value))
    return total


def brute(front, side):
    w = len(front)
    d = len(side)
    choices = [range(0, min(front[i], side[j]) + 1) for i in range(w) for j in range(d)]
    best = None
    for flat in itertools.product(*choices):
        grid = [flat[i * d:(i + 1) * d] for i in range(w)]
        if any(max(grid[i]) != front[i] for i in range(w)):
            continue
        if any(max(grid[i][j] for i in range(w)) != side[j] for j in range(d)):
            continue
        total = sum(flat)
        if best is None or total < best:
            best = total
    return best


for trial in range(200):
    generator = random.Random(3100 + trial)
    w = generator.randint(1, 2)
    d = generator.randint(1, 2)
    peak = generator.randint(1, 3)
    front = [generator.randint(1, peak) for _ in range(w)]
    side = [generator.randint(1, peak) for _ in range(d)]
    front[generator.randrange(w)] = peak
    side[generator.randrange(d)] = peak
    assert formula(front, side) == brute(front, side), (front, side)


def oracle(text):
    tokens = list(map(int, text.split()))
    position = 0
    lines = []
    while True:
        w = tokens[position]
        d = tokens[position + 1]
        position += 2
        if w == 0 and d == 0:
            break
        front = tokens[position:position + w]
        position += w
        side = tokens[position:position + d]
        position += d
        lines.append(str(formula(front, side)))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def dataset(front, side):
    return (f"{len(front)} {len(side)}\n"
            + " ".join(map(str, front)) + "\n"
            + " ".join(map(str, side)) + "\n")


def document(cases):
    return "".join(dataset(front, side) for front, side in cases) + "0 0\n"


MAX_DATASETS = 256
MAX_CASES = [([20] * 10, [20] * 10) for _ in range(MAX_DATASETS)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [([20] * 10, [20] * 9 + [19]) for _ in range(MAX_DATASETS)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CUBARTWK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], [1])]),
    document([([20], [20])]),
    document([([1, 1], [1])]),
    document([([1], [1, 1])]),
    document([([1, 2], [2])]),
    document([([5], [1, 2, 3, 4, 5, 4, 3, 2, 1, 5])]),
])
suite.add_many("03_boundary", [
    document([([20] * 10, [20] * 10)]),
    document([([1] * 10, [1] * 10)]),
    document([([1, 20], [20, 1])]),
    document([([20], [20] * 10)]),
    document([([20] * 10, [20])]),
])
suite.add_many("04_structured", [
    document([(sorted([3, 20, 7, 1, 15, 2, 9, 18, 4, 11]),
               sorted([20, 1, 9, 4, 18, 2, 15, 7, 11, 3]))]),
    document([(sorted([3, 20, 7, 1, 15, 2, 9, 18, 4, 11], reverse=True),
               sorted([20, 1, 9, 4, 18, 2, 15, 7, 11, 3], reverse=True))]),
    document([([7] * 10, [7] * 10)]),
    document([([5, 5, 5, 1, 1], [5, 1, 1, 1])]),
    document([([1, 20, 1, 20, 1, 20, 1, 20, 1, 20],
               [20, 1, 20, 1, 20, 1, 20, 1, 20, 1])]),
])
suite.add_many("05_adversarial", [
    document([([20, 1], [19, 1])]),
    document([([5, 4], [4, 5])]),
    document([([10, 9, 1], [9, 10, 1])]),
    document([([20, 19, 18], [18, 20, 19])]),
])
suite.add("20_heuristic_trap", "pairing_trap", document([([15, 2], [14, 2])]))


def random_block(rng, count):
    cases = []
    for _ in range(count):
        w = rng.randint(1, 10)
        d = rng.randint(1, 10)
        peak = rng.randint(1, 20)
        front = [rng.randint(1, peak) for _ in range(w)]
        side = [rng.randint(1, peak) for _ in range(d)]
        front[rng.randrange(w)] = peak
        side[rng.randrange(d)] = peak
        cases.append((front, side))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = []
    for w in (1, 2):
        for d in (1, 2):
            for front in itertools.product(range(1, 4), repeat=w):
                for side in itertools.product(range(1, 4), repeat=d):
                    if max(front) != max(side):
                        continue
                    cases.append((list(front), list(side)))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_datasets", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_output_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5  5 \n1 2 3 4 5\n1 2 3 4 5\n 0 0 \n",
    "\t5\t5\t\n1\t2\t3\t4\t5\n1\t2\t3\t4\t5\n0\t0\n",
    "5 5\r\n1 2 3 4 5\r\n1 2 3 4 5\r\n0 0\r\n",
    "\n\n5 5\n1 2 3 4 5\n1 2 3 4 5\n\n\n0 0\n\n",
    "05 05\n01 02 03 04 05\n01 02 03 04 05\n00 00\n",
])
suite.add_many("11_state", [
    document([([3, 1], [1, 3]), ([3, 1], [1, 3])]),
    document([([20] * 10, [20] * 10), ([1], [1])]),
    document([([1], [1]), ([20] * 10, [20] * 10), ([1], [1])]),
])
suite.add_many("12_numeric", [
    document([([20] * 10, [19] * 9 + [20])]),
    document([([1] * 10, [20] + [1] * 9)]),
    document([([20, 19] * 5, [20, 19] * 5)]),
    document([([20] * 10, [2] * 9 + [20])]),
])
suite.add("13_long_run", "many_small", document([([1], [1]) for _ in range(500)]))
suite.add_many("14_extreme", [
    document([([20] * 10, [20] * 10), ([20] * 10, [1] * 9 + [20]), ([20], [20] * 10)]),
])
suite.add("15_envelope", "no_final_newline", document([([4, 4], [4, 3])])[:-1], raw=True)
suite.add("15_envelope", "crlf", "4 4\r\n4 2 4 4\r\n4 2 1 4\r\n0 0\r\n")
suite.add("15_envelope", "trailing_spaces", "4 3 \n4 2 2 4 \n4 2 1 \n0 0 \n")
suite.add("15_envelope", "leading_zeros", "004 003\n004 002 002 004\n004 002 001\n000 000\n")
suite.skip("16_recursion", "no recursion exists: heights are counted in fixed arrays")
suite.skip("17_memory", "the whole state is two 21-entry counters, well under any limit")
suite.skip("18_precision", "the answer never exceeds 400, so 32-bit arithmetic is exact")
suite.skip("19_collision", "heights index plain count arrays, so no hashing is involved")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
