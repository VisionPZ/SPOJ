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

SAMPLE = "2\n8\n12\n-1\n"
LIMIT = 30


def profile_tilings(columns):
    rows = 3

    def fill(mask, row, next_mask):
        if row == rows:
            return {next_mask: 1}
        if mask & (1 << row):
            return fill(mask, row + 1, next_mask)
        result = {}
        for key, value in fill(mask | (1 << row), row + 1, next_mask | (1 << row)).items():
            result[key] = result.get(key, 0) + value
        if row + 1 < rows and not (mask & (1 << (row + 1))):
            for key, value in fill(mask | (1 << row) | (1 << (row + 1)), row + 1,
                                   next_mask).items():
                result[key] = result.get(key, 0) + value
        return result

    totals = [0] * (columns + 1)
    counts = [0] * (1 << rows)
    counts[0] = 1
    for column in range(columns):
        following = [0] * (1 << rows)
        for mask in range(1 << rows):
            if not counts[mask]:
                continue
            for next_mask, ways in fill(mask, 0, 0).items():
                following[next_mask] += counts[mask] * ways
        counts = following
        totals[column + 1] = counts[0]
    return counts[0]


recurrence = [0] * (LIMIT + 1)
recurrence[0] = 1
recurrence[2] = 3
for length in range(4, LIMIT + 1, 2):
    recurrence[length] = 4 * recurrence[length - 2] - recurrence[length - 4]

for length in range(0, LIMIT + 1):
    assert profile_tilings(length) == recurrence[length], length


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == -1:
            break
        lines.append(str(recurrence[value]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n153\n2131\n"


def document(values):
    return "".join(f"{value}\n" for value in values) + "-1\n"


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(0, LIMIT) for _ in range(2000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT - index for index in range(0, LIMIT + 1)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("M3TILE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([6]),
    document([7]),
])
suite.add_many("03_boundary", [
    document([30]),
    document([29]),
    document([0, 30]),
])
suite.add_many("04_structured", [
    document([length for length in range(0, LIMIT + 1, 2)]),
    document([length for length in range(1, LIMIT + 1, 2)]),
    document([length for length in range(1, LIMIT + 1)]),
])
suite.add_many("05_adversarial", [
    document([30] * 20),
    document([0] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, LIMIT) for _ in range(5)]),
    seeds=32
    , per_seed=20)


def exhaustive_blocks():
    yield "g000", document(list(range(0, LIMIT + 1)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "every_length", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 8 \n -1 \n",
    "2\r\n8\r\n-1\r\n",
])
suite.add("12_numeric", "largest_length", document([30, 28]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:1000]))
suite.add("14_extreme", "combined_maxima", document([30] * 500))
suite.add("15_envelope", "no_final_newline", "2\n8\n-1", raw=True)
suite.add("15_envelope", "tabs", "2\t8\t-1\n")
suite.skip("11_state", "each run starts with a fresh table")
suite.skip("16_recursion", "the table is filled iteratively")
suite.skip("17_memory", "thirty-one 64-bit entries")
suite.skip("18_precision", "the counts are exact integers below 2^63")
suite.skip("19_collision", "lengths are indexed directly")
suite.skip("20_heuristic_trap", "the recurrence is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
