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

SAMPLE_ONE = "5\n1 2 3 4 5\n"
SAMPLE_TWO = "8\n1 4 2 10 1 9 7 8\n"
LIMIT = 1000000000000000000
MAX_N = 1000000


def formula(values):
    up = down = 1
    for previous, current in zip(values, values[1:]):
        if current > previous:
            up = down + 1
        elif current < previous:
            down = up + 1
    return max(up, down)


def brute(values):
    count = len(values)
    if count == 1:
        return 1
    best = 1
    for mask in range(1 << (count - 2)):
        indices = [0] + [i + 1 for i in range(count - 2) if mask >> i & 1] + [count - 1]
        chosen = [values[i] for i in indices]
        diffs = [chosen[i + 1] - chosen[i] for i in range(len(chosen) - 1)]
        if any(d == 0 for d in diffs):
            continue
        if all(diffs[i] * diffs[i + 1] < 0 for i in range(len(diffs) - 1)):
            best = max(best, len(chosen))
    return best


for trial in range(300):
    generator = random.Random(6800 + trial)
    count = generator.randint(1, 9)
    values = [generator.randint(-4, 4) for _ in range(count)]
    assert formula(values) == brute(values), values


def document(values):
    return f"{len(values)}\n" + " ".join(map(str, values)) + "\n"


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:count + 1]]
    return f"{formula(values)}\n"


assert oracle(SAMPLE_ONE) == "2\n"
assert oracle(SAMPLE_TWO) == "8\n"

MAX_INPUT_VALUES = [LIMIT if index % 2 == 0 else -LIMIT for index in range(MAX_N)]
MAX_INPUT = document(MAX_INPUT_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_VALUES = [index % 2 for index in range(MAX_N)]
MAX_OUTPUT = document(MAX_OUTPUT_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_INPUT_EXPECTED == "1000000\n"
assert MAX_OUTPUT_EXPECTED == "1000000\n"

suite = Suite("MORENA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add_many("01_sample", [SAMPLE_ONE, SAMPLE_TWO])
suite.add_many("02_tiny", [
    "1\n5\n",
    "2\n7 7\n",
    "2\n7 9\n",
    "2\n9 7\n",
    "3\n5 5 5\n",
])
suite.add_many("03_boundary", [
    "1\n1000000000000000000\n",
    "1\n-1000000000000000000\n",
    "2\n-1000000000000000000 1000000000000000000\n",
    "3\n-1000000000000000000 1000000000000000000 -1000000000000000000\n",
    "5\n-1000000000000000000 -1000000000000000000 1000000000000000000 1000000000000000000 0\n",
])
suite.add_many("04_structured", [
    document(list(range(1000))),
    document(list(range(999, -1, -1))),
    document([42] * 1000),
    document([index % 2 for index in range(1000)]),
    document([index if index % 2 == 0 else 1000 - index for index in range(1000)]),
    document([index // 2 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([index // 2 % 2 for index in range(MAX_N)]),
    document([0] * 50000 + [1] + [0] * 49999),
    document(list(range(99999)) + [-1]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(-LIMIT, LIMIT) for _ in range(rng.randint(1, 60))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    blocks = []
    for a in (-1, 0, 1):
        blocks.append(document([a]))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            blocks.append(document([a, b]))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                blocks.append(document([a, b, c]))
    return blocks


suite.add_many("07_exhaustive", exhaustive_blocks())
suite.add("08_max_input", "alternating_extremes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_alternation", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 1  2  3  4  5 \n",
    "3\n\n1 2 3\n",
    "6\n1 2   3    4 5 6\n",
])
suite.add_many("11_state", [
    document([5, 1, 5, 1, 5]),
    document([1, 5, 1, 5, 1]),
    document([0, 1, 0, 1, 0, 1, 0, 1]),
])
suite.add_many("12_numeric", [
    "3\n-1000000000000000000 0 1000000000000000000\n",
    "4\n1000000000000000000 -1000000000000000000 1000000000000000000 -1000000000000000000\n",
    "2\n999999999999999999 1000000000000000000\n",
])
suite.add("13_long_run", "four_cycle", document([(0, 1, 2, 1)[index % 4] for index in range(MAX_N)]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * (MAX_N - 1) + [-LIMIT]))
suite.add("15_envelope", "no_final_newline", "3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "5\n1\t2\t3\t4\t5\n")
suite.add("15_envelope", "trailing_spaces", "4\n9 1 9 1   \n")
suite.add("15_envelope", "leading_zeros", "3\n-007 008 -009\n")
suite.add("15_envelope", "crlf", "3\r\n5 4 3\r\n")
suite.skip("16_recursion", "the scan is iterative, with no recursion anywhere")
suite.skip("17_memory", "the program keeps two counters and one previous height")
suite.skip("18_precision", "heights are compared as exact 64-bit integers, with no arithmetic")
suite.skip("19_collision", "no hashing or keyed containers are used")
suite.add_many("20_heuristic_trap", [
    document([3, 1, 4, 1, 5, 9, 2, 6]),
    document([5, 4, 3, 2, 1, 2, 3, 4, 5]),
    document([1, 2, 1, 2, 3, 4]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
