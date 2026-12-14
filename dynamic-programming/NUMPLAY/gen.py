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

SAMPLE = "3\n2\n1\n4\n"
LIMIT = 10000


def answers_up_to(limit):
    result = [0] * (limit + 1)
    result[0] = 0
    if limit >= 1:
        result[1] = 4
    ending1 = ending3 = ending5 = ending7 = 1
    for length in range(2, limit + 1):
        ending1, ending3, ending5, ending7 = (
            ending3,
            ending1 + ending7,
            ending3 + ending7,
            ending5,
        )
        result[length] = ending1 + ending3 + ending5 + ending7
    return result


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lengths = [int(tokens[1 + index]) for index in range(count)]
    table = answers_up_to(max(lengths, default=0))
    return "".join(f"{table[length]}\n" for length in lengths)


assert oracle(SAMPLE) == "6\n4\n13\n"


def document(lengths):
    text = f"{len(lengths)}\n"
    for length in lengths:
        text += f"{length}\n"
    return text


MAX_INPUT = document([LIMIT] * 40)
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite(
    "NUMPLAY",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=len(MAX_INPUT.encode("ascii")),
    max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")),
)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([]),
    document([0]),
    document([1]),
    document([0, 1]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT, 0, 1]),
])
suite.add_many("04_structured", [
    document(list(range(40))),
    document(list(range(39, -1, -1))),
    document([LIMIT if index % 2 else 0 for index in range(40)]),
])
suite.add_many("05_adversarial", [
    document([LIMIT] * 39 + [0]),
    document([0] * 40),
    document([LIMIT - 1, LIMIT] * 20),
])
suite.random_cases(
    lambda rng, count: document(
        [rng.randint(0, LIMIT) for _ in range(rng.randint(1, min(count, 40)))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(0, 50))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "forty_maximum_lengths", MAX_INPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "near_maximum_output",
          document([LIMIT - 1] + [LIMIT] * 39))
suite.add_many("10_format", [
    " 3 \n 2 \n 1 \n 4 \n",
    "3\r\n2\r\n1\r\n4\r\n",
    "3\n\t2\t\n1 4\n",
])
suite.add_many("11_state", [
    document([5, 5]),
    document([5, 3, 5, 3]),
])
suite.add_many("12_numeric", [
    document([LIMIT, LIMIT - 1]),
    document([1, 0]),
])
suite.add("13_long_run", "maximum_repeated",
          document([LIMIT] * 38 + [LIMIT - 1, LIMIT - 2]))
suite.add("14_extreme", "combined_maxima", document([LIMIT, 0] * 20))
suite.add("15_envelope", "no_final_newline", "3\n2\n1\n4", raw=True)
suite.add("15_envelope", "tabs", "3\n2\n1\t4\n")
suite.skip("16_recursion",
           "the statement caps n at 10000, so the dp loop is flat and bounded")
suite.skip("17_memory",
           "four big integers of at most 1823 digits are alive at once")
suite.skip("18_precision",
           "the answers are exact integer counts computed with arbitrary precision")
suite.skip("19_collision",
           "no hashing is used, only positional base-1e9 digit vectors")
suite.skip("20_heuristic_trap",
           "the digit transition recurrence is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
