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

SAMPLE = """6 7 10
0 9
3 5
4 6
4 8
1 8
5 5
1
5
9
4
9
6
7
"""
SAMPLE_OUT = "2\n6\n1\n5\n1\n4\n3\n"

FURROW_LIMIT = 1000000
RAIN_LIMIT = 100000


def document(width, segments, queries):
    lines = [f"{len(segments)} {len(queries)} {width}"]
    lines.extend(f"{left} {right}" for left, right in segments)
    lines.extend(str(plant) for plant in queries)
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    position = 0
    rain_count = int(tokens[position])
    query_count = int(tokens[position + 1])
    width = int(tokens[position + 2])
    position += 3
    difference = [0] * (width + 1)
    for _ in range(rain_count):
        left = int(tokens[position])
        right = int(tokens[position + 1])
        position += 2
        difference[left] += 1
        difference[right + 1] -= 1
    for index in range(1, width):
        difference[index] += difference[index - 1]
    answers = []
    for _ in range(query_count):
        plant = int(tokens[position])
        position += 1
        answers.append(str(difference[plant]))
    return "\n".join(answers) + "\n"


def naive(text):
    tokens = text.split()
    position = 0
    rain_count = int(tokens[position])
    query_count = int(tokens[position + 1])
    position += 2
    position += 1
    segments = []
    for _ in range(rain_count):
        segments.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    answers = []
    for _ in range(query_count):
        plant = int(tokens[position])
        position += 1
        answers.append(str(sum(1 for left, right in segments if left <= plant <= right)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUT
assert naive(SAMPLE) == SAMPLE_OUT

check = random.Random(20261214)
for _ in range(300):
    width = check.randint(1, 12)
    segments = []
    for _ in range(check.randint(1, 8)):
        left = check.randrange(width)
        segments.append((left, check.randint(left, width - 1)))
    queries = [check.randrange(width) for _ in range(check.randint(1, 8))]
    text = document(width, segments, queries)
    assert oracle(text) == naive(text), text

MAX_INPUT = document(FURROW_LIMIT, [(999998, 999999)] * RAIN_LIMIT, [999999] * RAIN_LIMIT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(FURROW_LIMIT, [(0, 999999)] * RAIN_LIMIT, [0] * RAIN_LIMIT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADARAIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(1, [(0, 0)], [0, 0]),
    document(2, [(0, 0)], [1]),
    document(2, [(1, 1)], [0]),
    document(3, [(1, 1)], [1, 1]),
    document(5, [(0, 4)], [0, 4]),
    document(3, [(0, 0), (2, 2)], [0, 1, 2]),
    document(2, [(0, 1)], [1, 0]),
    document(10, [(0, 0)], [9]),
    document(100, [(99, 99)], [0]),
])

suite.add_many("03_boundary", [
    document(FURROW_LIMIT, [(0, 999999)], [0, 999999]),
    document(FURROW_LIMIT, [(999999, 999999)], [999999, 999998]),
    document(FURROW_LIMIT, [(0, 0)], [0, 1]),
    document(FURROW_LIMIT, [(0, 500000), (500000, 999999)], [499999, 500000, 500001]),
    document(100000, [(0, 99999)], [0, 99999]),
    document(1, [(0, 0)] * RAIN_LIMIT, [0]),
])

suite.add_many("04_structured", [
    document(1000, [(index, index + 10) for index in range(990)], list(range(0, 1000, 7))),
    document(1000, [(990 - index, 999 - index) for index in range(990)], list(range(0, 1000, 13))),
    document(500, [(250, 250)] * 1000, list(range(0, 500, 3))),
    document(1000, [(index, 999 - index) for index in range(500)], list(range(0, 1000, 11))),
    document(1000, [(index, index + 1) for index in range(0, 999, 2)], list(range(0, 1000, 5))),
    document(1000, [(index * 2, index * 2 + 1) for index in range(500)], list(range(0, 1000, 9))),
])

suite.add_many("05_adversarial", [
    document(FURROW_LIMIT, [(0, 999999)] * RAIN_LIMIT, [0, 1, 500000, 999998, 999999]),
    document(FURROW_LIMIT, [(500000, 500000)] * RAIN_LIMIT, [499999, 500000, 500001]),
    document(1000, [(index, 999) for index in range(1000)], list(range(0, 1000, 97))),
    document(1000, [(0, 999 - index) for index in range(1000)], [998, 999]),
])


def random_block(rng, per_seed):
    width = rng.choice([1, 2, 3, 5, 10, 100, 1000, FURROW_LIMIT])
    segments = []
    for _ in range(rng.randint(1, per_seed)):
        left = rng.randrange(width)
        segments.append((left, rng.randint(left, width - 1)))
    queries = [rng.randrange(width) for _ in range(rng.randint(1, per_seed))]
    return document(width, segments, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for width in range(1, 4):
        for left in range(width):
            for right in range(left, width):
                yield (f"w{width}_{left}_{right}",
                       document(width, [(left, right)], list(range(width))))
    pairs = [(left, right) for left in range(2) for right in range(left, 2)]
    for first in pairs:
        for second in pairs:
            yield (f"p{first[0]}{first[1]}{second[0]}{second[1]}",
                   document(2, [first, second], [0, 1]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_plants_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "3 3 12\r\n0 11\r\n4 4\r\n7 9\r\n0\r\n5\r\n11\r\n",
    "3\t3\t12\n0\t11\n4\t4\n7\t9\n0\n5\n11\n",
    "  3   3   12  \n 0  11 \n 4  4 \n 7  9 \n 0 \n 5 \n 11 \n",
    "\n3 3 12\n\n0 11\n\n4 4\n\n7 9\n\n0\n\n5\n\n11\n",
    "003 003 012\n000 011\n004 004\n007 009\n000\n005\n011\n",
])

suite.add_many("11_state", [
    document(100, [(0, 50), (50, 99)], [50] * 20),
    document(100, [(0, 50)] * 10 + [(50, 99)] * 10, [50, 49, 51] * 5),
    document(10, [(0, 9)] * 5, [0, 9, 0, 9, 5, 5]),
    document(1000, [(0, 999), (0, 0), (999, 999)], [0, 999, 500, 0, 999]),
])

suite.add_many("12_numeric", [
    document(1, [(0, 0)] * RAIN_LIMIT, [0, 0, 0]),
    document(FURROW_LIMIT, [(999999, 999999)] * RAIN_LIMIT, [999999]),
    document(FURROW_LIMIT, [(0, 999999)] * RAIN_LIMIT, [999999]),
    document(2, [(0, 0)] * RAIN_LIMIT, [0, 1]),
])

suite.add("13_long_run", "max_repeats",
          document(FURROW_LIMIT, [(0, 999999)] * RAIN_LIMIT,
                   [index % FURROW_LIMIT for index in range(RAIN_LIMIT)]))
suite.add("14_extreme", "combined_maxima",
          document(FURROW_LIMIT,
                   [(index % 500000, 999999 - (index % 500000)) for index in range(RAIN_LIMIT)],
                   [(index * 999983) % FURROW_LIMIT for index in range(RAIN_LIMIT)]))

suite.add("15_envelope", "no_final_newline", "2 2 10\n0 9\n5 5\n0\n9", raw=True)
suite.add("15_envelope", "tabs", "2\t2\t10\n0\t9\n5\t5\n0\n9\n", raw=True)
suite.add("15_envelope", "crlf", "2 2 10\r\n0 9\r\n5 5\r\n0\r\n9\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "002 002 010\n000 009\n005 005\n000\n009\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n2 2 10\n\n0 9\n\n5 5\n\n0\n\n9\n\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "2 2 10   \n0 9 \n5 5\t\n0  \n9 \n", raw=True)

suite.add("17_memory", "full_table",
          document(FURROW_LIMIT, [(0, 500000), (500000, 999999)], [0, 500000, 999999]))

suite.skip("16_recursion", "The solution is one iterative sweep; the statement defines no recursion or chain depth.")
suite.skip("18_precision", "Every quantity is an integer count bounded by 100000; there is no floating-point arithmetic.")
suite.skip("19_collision", "Plants are addressed by direct integer index; no hashing or key clustering is involved.")
suite.skip("20_heuristic_trap", "The difference-array sweep is exact; the statement offers no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
