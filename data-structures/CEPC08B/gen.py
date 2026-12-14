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
    "2\n"
    "3 3\n"
    "1 2 3\n"
    "1 2 3\n"
    "5 3\n"
    "1 3 5 1 3\n"
    "0 2 4\n"
)


def fast(values, days):
    count = len(values)
    order = sorted(range(count), key=values.__getitem__)
    active = [True] * count
    regions = 1
    pointer = 0
    answers = []
    for day in days:
        while pointer < count and values[order[pointer]] <= day:
            position = order[pointer]
            active[position] = False
            left = position > 0 and active[position - 1]
            right = position + 1 < count and active[position + 1]
            if left and right:
                regions += 1
            elif not left and not right:
                regions -= 1
            pointer += 1
        answers.append(regions)
    return answers


def brute(values, days):
    answers = []
    for day in days:
        regions = 0
        previous = False
        for height in values:
            current = height > day
            if current and not previous:
                regions += 1
            previous = current
        answers.append(regions)
    return answers


for trial in range(300):
    generator = random.Random(4100 + trial)
    count = generator.randint(1, 8)
    values = [generator.randint(1, 6) for _ in range(count)]
    query_count = generator.randint(1, 5)
    days = sorted(generator.sample(range(0, 8), query_count))
    assert fast(values, days) == brute(values, days), (values, days)


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        count = int(tokens[position])
        query_count = int(tokens[position + 1])
        position += 2
        values = [int(token) for token in tokens[position:position + count]]
        position += count
        days = [int(token) for token in tokens[position:position + query_count]]
        position += query_count
        lines.append(" ".join(str(answer) for answer in fast(values, days)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1 1 0\n1 2 1\n"


def document(cases):
    parts = [str(len(cases))]
    for values, days in cases:
        parts.append(f"{len(values)} {len(days)}")
        parts.append(" ".join(map(str, values)))
        parts.append(" ".join(map(str, days)))
    return "\n".join(parts) + "\n"


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(15):
    values = [generator.randint(1, 1000000000) for _ in range(50000)]
    days = sorted(generator.sample(range(0, 1000000001), 50000))
    MAX_CASES.append((values, days))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([
    ([1 if index % 2 == 0 else 1000000000 for index in range(100000)], list(range(1, 1000001))),
])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CEPC08B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], [0])]),
    document([([1], [0, 1])]),
    document([([2, 1], [0, 1])]),
    document([([1, 2], [1, 2])]),
])
suite.add_many("03_boundary", [
    document([([1000000000], [0, 999999999, 1000000000])]),
    document([([1], [1000000000])]),
    document([([1, 1000000000], [0, 1, 999999999, 1000000000])]),
    document([([1000000000, 1], [1])]),
])
suite.add_many("04_structured", [
    document([(list(range(1, 1001)), [0, 500, 999, 1000, 1001])]),
    document([(list(range(1000, 0, -1)), [0, 500, 999, 1000])]),
    document([([7] * 1000, [0, 6, 7, 8])]),
    document([([1, 1000000000] * 500, [0, 1, 500000000])]),
    document([([3, 3, 1, 1, 2, 2, 3], [0, 1, 2, 3])]),
])
suite.add_many("05_adversarial", [
    document([(list(range(1, 2001)), [1, 1000, 1999, 2000])]),
    document([([1] * 999 + [1000000000] + [1] * 999, [1, 1000000000])]),
    document([([index % 100 + 1 for index in range(2000)], [1, 50, 100])]),
    document([(list(range(2000, 0, -1)), [1, 2, 3, 1000, 2000])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 4)):
        size = rng.randint(1, count)
        query_count = rng.randint(1, 8)
        values = [rng.randint(1, count) for _ in range(size)]
        days = sorted(rng.sample(range(0, count + 5), query_count))
        cases.append((values, days))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in range(1, 4):
        for values in itertools.product((1, 2, 3), repeat=size):
            for days in ([0], [1], [2], [3], [0, 3], [1, 2]):
                cases.append((list(values), list(days)))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifteen_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  1 \n 5 \n 0 \n 1  1 \n 5 \n 1 \n",
    "1\r\n2 2\r\n4 9\r\n1 5\r\n",
    "1\n3\t2\n1\t2\t3\n0\t2\n",
    "1\n1 1\n007\n000\n",
])
suite.add_many("11_state", [
    document([([5, 1, 5], [1, 5]), ([5, 1, 5], [1, 5])]),
    document([([5, 1, 5], [1, 5]), ([5, 5, 1], [1, 5])]),
    document([([3], [3]), ([2, 2], [2]), ([1], [0])]),
])
suite.add_many("12_numeric", [
    document([([1000000000] * 3, [999999999, 1000000000])]),
    document([([1, 1000000000], [0, 1, 1000000000])]),
    document([([999999999, 1000000000, 999999999], [999999999])]),
])
suite.add("13_long_run", "half_million_equal", document([([5] * 500000, [0, 4, 5, 6])]))
extreme_days = sorted(random.Random(77).sample(range(0, 1000000001), 100000))
extreme_values = [1 if index % 3 == 0 else (1000000000 if index % 3 == 1 else 500000000)
                  for index in range(100000)]
suite.add("14_extreme", "combined_maxima", document([(extreme_values, extreme_days)]))
suite.add("15_envelope", "no_final_newline", "1\n3 2\n1 2 3\n0 2", raw=True)
suite.add("15_envelope", "tabs", "1\n3 2\n1\t2\t3\n0\t2\n")
suite.add("15_envelope", "crlf", "1\r\n3 2\r\n1 2 3\r\n0 2\r\n")
suite.add("15_envelope", "trailing_spaces", "1 \n3 2 \n1 2 3 \n0 2 \n")
suite.skip("16_recursion", "the solution is an iterative sweep with no recursion at all")
suite.add("17_memory", "million_heights", document([([9] * 1000000, [0, 9])]))
suite.add("18_precision", "height_day_boundary",
          document([([1000000000, 1, 1000000000], [1, 999999999, 1000000000])]))
suite.skip("19_collision", "no hashing is used; heights are ordered by exact integer comparison")
suite.add("20_heuristic_trap", "plateaus",
          document([([2, 2, 2, 2], [1, 2]), ([2, 1, 2, 1, 2], [1, 2])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
