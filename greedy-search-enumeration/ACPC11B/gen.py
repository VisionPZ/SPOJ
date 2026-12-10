#!/usr/bin/env python3
import bisect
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

SAMPLE = "2\n8 1 3 5 7 9 7 3 1\n8 2 4 6 8 10 8 6 2\n8 2 3 5 10 9 3 2 1\n7 1 2 6 12 13 3 2\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        firstCount = int(tokens[position])
        position += 1
        first = [int(tokens[position + offset]) for offset in range(firstCount)]
        position += firstCount
        secondCount = int(tokens[position])
        position += 1
        second = [int(tokens[position + offset]) for offset in range(secondCount)]
        position += secondCount
        cases.append((first, second))
    return cases


def oracle(text):
    lines = []
    for first, second in parse(text):
        ordered = sorted(second)
        best = 10 ** 9
        for value in first:
            position = bisect.bisect_left(ordered, value)
            if position < len(ordered):
                best = min(best, ordered[position] - value)
            if position > 0:
                best = min(best, value - ordered[position - 1])
        lines.append(str(best))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n0\n"

for trial in range(80):
    generator = random.Random(3100 + trial)
    first = [generator.randint(1, 30) for _ in range(generator.randint(1, 8))]
    second = [generator.randint(1, 30) for _ in range(generator.randint(1, 8))]
    naive = min(abs(a - b) for a in first for b in second)
    text = f"1\n{len(first)} " + " ".join(map(str, first)) + f"\n{len(second)} " + " ".join(map(str, second)) + "\n"
    assert int(oracle(text)) == naive


def document(cases):
    text = f"{len(cases)}\n"
    for first, second in cases:
        text += f"{len(first)} " + " ".join(map(str, first)) + "\n"
        text += f"{len(second)} " + " ".join(map(str, second)) + "\n"
    return text


def random_case(generator):
    return ([generator.randint(1, 1000000) for _ in range(generator.randint(1, 1000))],
            [generator.randint(1, 1000000) for _ in range(generator.randint(1, 1000))])


generator = random.Random(20261210)
MAX_CASES = [random_case(generator) for _ in range(10)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([index + 1], [1000000 - index]) for index in range(500)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ACPC11B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], [1])]),
    document([([1], [2])]),
    document([([5, 3], [4])]),
    document([([1, 1], [1])]),
    document([([2, 3], [2])]),
    document([([1, 1000000], [500000])]),
    document([([7], [7])]),
])
suite.add_many("03_boundary", [
    document([([1], [1000000])]),
    document([([1000000], [1])]),
    document([(list(range(1, 1001)), list(range(1000, 0, -1)))]),
])
suite.add_many("04_structured", [
    document([(list(range(1, 101)), list(range(1, 101)))]),
    document([([index * 2 for index in range(100)], [index * 2 for index in range(100)])]),
    document([([1] * 100, [1000000] * 100)]),
])
suite.add_many("05_adversarial", [
    document([([index * 10 for index in range(100)], [index * 10 + 5 for index in range(100)])]),
    document([([1000000 - index for index in range(100)], [index for index in range(100)])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng) for _ in range(2)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in ([1, 5], [5, 9], [1, 2, 3]):
        for second in ([3], [3, 4], [1, 10]):
            cases.append((first, second))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_hundred_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  1 5 \n 2  8 3 \n",
    "1\r\n2 1 5\r\n2 8 3\r\n",
    "1\n2 1 5\n2 8 3",
])
suite.add("12_numeric", "extreme_values",
          document([([1], [1000000]), ([1000000], [1]), ([1, 1000000], [1000000, 1])]))
suite.add("13_long_run", "many_cases", document(MAX_CASES * 5))
suite.add("14_extreme", "combined_maxima",
          document([(list(range(1, 1001)), list(range(1000000, 999000, -1)))] * 5))
suite.add("15_envelope", "no_final_newline", "1\n1 5\n1 6", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t1\t5\n1\t6\n")
suite.skip("11_state", "the input is a sequence of independent cases with fresh local arrays")
suite.skip("16_recursion", "sorting and merging are iterative")
suite.skip("17_memory", "two arrays of at most a thousand integers")
suite.skip("18_precision", "differences are computed in plain integers")
suite.skip("19_collision", "the merge compares values directly, never a hash")
suite.skip("20_heuristic_trap", "the merged scan is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
