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

SAMPLE = """8
1798 1832
862 700
1075 1089
1568 1557
2575 1984
1033 950
1656 1649
1014 1473
"""


def parse(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    pairs = []
    for _ in range(count):
        pairs.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return pairs


def brute(pairs):
    answers = []
    for open_rating, high_rating in pairs:
        count = 0
        for other_open, other_high in pairs:
            if (other_open <= open_rating and other_high <= high_rating and
                    (other_open < open_rating or other_high < high_rating)):
                count += 1
        answers.append(count)
    return answers


def oracle(text):
    return "\n".join(str(value) for value in brute(parse(text))) + "\n"


def document(pairs):
    return str(len(pairs)) + "\n" + "".join(f"{a} {h}\n" for a, h in pairs)


def layered(sizes):
    pairs = []
    answers = []
    for depth, size in enumerate(sizes):
        pairs.extend([(depth + 1, depth + 1)] * size)
        answers.extend([sum(sizes[:depth])] * size)
    return document(pairs), "\n".join(str(a) for a in answers) + "\n"


def repeated_chain(limit, copies):
    pairs = []
    answers = []
    for _ in range(copies):
        for value in range(1, limit + 1):
            pairs.append((value, value))
            answers.append(copies * (value - 1))
    return document(pairs), "\n".join(str(a) for a in answers) + "\n"


def crossed_extreme(size):
    pairs = [(100000, 100000)] * size + [(1, 100000)] * size + [(100000, 1)] * size
    answers = [2 * size] * size + [0] * size + [0] * size
    return document(pairs), "\n".join(str(a) for a in answers) + "\n"


assert oracle(SAMPLE) == "6\n0\n2\n4\n7\n1\n5\n1\n"
for sizes in ([1], [2, 3], [1, 2, 3], [10, 5, 20]):
    text, expected = layered(sizes)
    assert oracle(text) == expected, sizes
for limit, copies in ((1, 1), (3, 2), (5, 3)):
    text, expected = repeated_chain(limit, copies)
    assert oracle(text) == expected, (limit, copies)
for size in (1, 4):
    text, expected = crossed_extreme(size)
    assert oracle(text) == expected, size

MAX_INPUT = document([(100000, 100000)] * 300000)
MAX_INPUT_EXPECTED = "0\n" * 300000
MAX_OUTPUT, MAX_OUTPUT_EXPECTED = layered([10, 90, 900, 9000, 90000, 200000])
LONG_RUN, LONG_RUN_EXPECTED = repeated_chain(100000, 3)
EXTREME, EXTREME_EXPECTED = crossed_extreme(100000)

suite = Suite("RATING", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 100000)]),
    document([(100000, 1)]),
    document([(5, 5), (5, 5)]),
    document([(100000, 100000), (1, 1)]),
])
suite.add_many("03_boundary", [
    document([(1, 1)] * 300),
    document([(100000, 100000)] * 300),
    document([(1, 100000)] * 300),
    document([(100000, 1)] * 300),
    document([(99999, 100000), (100000, 99999), (100000, 100000), (99999, 99999)]),
])
suite.add_many("04_structured", [
    document([(index + 1, index + 1) for index in range(200)]),
    document([(200 - index, 200 - index) for index in range(200)]),
    document([(7, 7)] * 200),
    document([(index % 5 + 1, index % 7 + 1) for index in range(200)]),
    document([(1, 100000) if index % 2 == 0 else (100000, 1) for index in range(200)]),
    document([(index % 10 + 1, 10 - index % 10) for index in range(200)]),
])
suite.add_many("05_adversarial", [
    document([(100000, 100000 - index) for index in range(300)]),
    document([(index + 1, 50000) for index in range(300)]),
    document([(index + 1, 300 - index) for index in range(300)]),
    document([(index + 1, index + 1) for index in range(300)]),
    document([(index % 3 + 1, index % 3 + 1) for index in range(300)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, rng.choice([5, 100, 100000])),
      rng.randint(1, rng.choice([5, 100, 100000])))
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    grid = [(a, h) for a in range(1, 4) for h in range(1, 4)]
    index = 0
    for first in grid:
        for second in grid:
            yield f"p{index:03d}", document([first, second])
            index += 1
    corner = [(1, 1), (1, 2), (2, 1), (2, 2)]
    index = 0
    for first in corner:
        for second in corner:
            for third in corner:
                yield f"t{index:03d}", document([first, second, third])
                index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_grid", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "layered", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  2 \n 2 3 \n 3 1 \n",
    "1\n1 1\n\n",
    "2\n1 2\n\n3 4\n",
    "1\r\n1 2\r\n",
    "2\t\n1\t2\n3\t4\n",
])
suite.add_many("11_state", [
    document([(5, 7)] * 100),
    document([(5, 7), (5, 7), (9, 11), (9, 11)] * 50),
    document([(index % 97 + 1, index % 89 + 1) for index in range(200)]),
])
suite.add_many("12_numeric", [
    document([(100000, 100000), (99999, 99999)]),
    document([(1, 100000), (100000, 1), (1, 1)]),
    document([(100000, 99999), (99999, 100000)]),
])
suite.add("13_long_run", "triple_chain", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "crossed_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n1 2", raw=True)
suite.add("15_envelope", "tabs", "1\t\n1\t2\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0001 0002\n", raw=True)
suite.add("15_envelope", "crlf", "2\r\n1 2\r\n3 4\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n1 2   \n", raw=True)
suite.skip("16_recursion", "The solution is an iterative sort plus a Fenwick tree; the statement has no recursive structure.")
suite.skip("17_memory", "The state is one 100001-entry Fenwick array and 300000 pairs, far below the 1536 MB limit.")
suite.skip("18_precision", "Every rating and every answer is an exact integer; the statement has no floating point.")
suite.skip("19_collision", "The Fenwick tree is indexed by rating value; no hash container is used anywhere.")
suite.skip("20_heuristic_trap", "The algorithm counts every dominated pair exactly; no greedy or approximate choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
