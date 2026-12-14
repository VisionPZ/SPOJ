#!/usr/bin/env python3
import itertools
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_N = 1000
MAX_SCORE = 1000

SAMPLE_1 = "6\n7 8 2 10 1 4\n"
SAMPLE_2 = "6\n7 8 2 10 1 3\n"
SAMPLE_3 = "4\n60 95 100 65\n"
SAMPLE_4 = "10\n10 10 10 10 10 10 10 10 10 10\n"


def answer(values):
    scores = sorted(values, reverse=True)
    gaps = sorted((scores[index] - scores[index + 1]
                   for index in range(0, len(scores), 2)), reverse=True)
    total = sum(gaps)
    if total == 0:
        return -1
    prefix = 0
    kept = 0
    while 2 * prefix <= total:
        prefix += gaps[kept]
        kept += 1
    return len(gaps) - kept


def game_value(values, yields):
    sequence = []
    for turn in range(len(values) // 2):
        sequence += ["H", "G"] if turn in yields else ["G", "H"]

    @lru_cache(maxsize=None)
    def difference(state, position):
        if not state:
            return 0
        sign = 1 if sequence[position] == "G" else -1
        results = []
        previous = None
        for index, value in enumerate(state):
            if value == previous:
                continue
            previous = value
            rest = state[:index] + state[index + 1:]
            results.append(sign * value + difference(rest, position + 1))
        return max(results) if sequence[position] == "G" else min(results)

    return difference(tuple(sorted(values, reverse=True)), 0)


def brute_answer(values):
    turns = len(values) // 2
    best = -1
    for mask in range(1 << turns):
        yields = frozenset(index for index in range(turns) if mask >> index & 1)
        if game_value(values, yields) > 0:
            best = max(best, len(yields))
    return best


for trial in range(120):
    generator = random.Random(7300 + trial)
    size = 2 * generator.randint(1, 3)
    values = [generator.randint(1, 6) for _ in range(size)]
    assert answer(values) == brute_answer(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(answer(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE_1) == "1\n"
assert oracle(SAMPLE_2) == "2\n"
assert oracle(SAMPLE_3) == "0\n"
assert oracle(SAMPLE_4) == "-1\n"


def document(values):
    return f"{len(values)}\n" + " ".join(map(str, values)) + "\n"


MAX_INPUT = document([MAX_SCORE] * MAX_N)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_SCORE] + [1] * (MAX_N - 1))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "499\n"

suite = Suite("TAP2014G", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_1)
suite.add("01_sample", "second", SAMPLE_2)
suite.add("01_sample", "third", SAMPLE_3)
suite.add("01_sample", "fourth", SAMPLE_4)
suite.add_many("02_tiny", [
    document([MAX_SCORE, MAX_SCORE]),
    document([MAX_SCORE, MAX_SCORE - 1]),
    document([MAX_SCORE - 1, MAX_SCORE]),
    document([1, MAX_SCORE]),
    document([MAX_SCORE, 1]),
    document([500, 500]),
])
suite.add_many("03_boundary", [
    document([1] * MAX_N),
    document([MAX_SCORE - 1] * MAX_N),
    document([MAX_SCORE] * (MAX_N - 1) + [1]),
    document([1] * (MAX_N - 1) + [MAX_SCORE]),
    document([1, MAX_SCORE] * (MAX_N // 2)),
    document([MAX_SCORE, 1] * (MAX_N // 2)),
])
suite.add_many("04_structured", [
    document(list(range(1, MAX_N + 1))),
    document(list(range(MAX_N, 0, -1))),
    document([500] * MAX_N),
    document([7, 7, 8, 8] * (MAX_N // 4)),
    document([index % 3 + 1 for index in range(MAX_N)]),
    document([index % 10 + 1 for index in range(MAX_N)]),
])
suite.add_many("05_adversarial", [
    document([4, 3, 2, 1]),
    document([MAX_SCORE, MAX_SCORE - 1, MAX_SCORE - 2, MAX_SCORE - 3]),
    document([MAX_SCORE, 500, 500, 1]),
    document([5, 5, 4, 4, 3, 3]),
    document([10, 1] + [1] * (MAX_N - 2)),
])


def random_document(rng, count):
    size = 2 * rng.randint(1, MAX_N // 2)
    return document([rng.randint(1, MAX_SCORE) for _ in range(size)])


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(1, 5):
        for second in range(1, 5):
            cases.append(document([first, second]))
    for values in itertools.product(range(1, 4), repeat=4):
        cases.append(document(list(values)))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "one_huge_gap", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2 \n",
    "2\r\n1 2\r\n",
    "2\n1 2\n\n",
])
suite.skip("11_state",
           "the statement defines a single test case, so no state survives between cases")
suite.add_many("12_numeric", [
    document([MAX_SCORE, MAX_SCORE - 1] * (MAX_N // 2)),
    document([MAX_SCORE, 500] * (MAX_N // 2)),
    document([MAX_SCORE] * (MAX_N // 2) + [1] * (MAX_N // 2)),
    document([1] * (MAX_N // 2) + [MAX_SCORE] * (MAX_N // 2)),
])
suite.add_many("13_long_run", [
    document([index % 7 + 1 for index in range(MAX_N)]),
    document([1 + index // 4 for index in range(MAX_N)]),
])
suite.add("14_extreme", "two_halves", document([MAX_SCORE] * (MAX_N // 2) + [MAX_SCORE - 1] * (MAX_N // 2)))
suite.add("15_envelope", "no_final_newline", "2\n1 2", raw=True)
suite.add_many("15_envelope", [
    "2\n1\t2\n",
    "2 \n1 2 \n",
    "02\n1 02\n",
])
suite.skip("16_recursion", "the solution sorts once and scans, with no recursion at all")
suite.add("17_memory", "max_allocation", document([2] * MAX_N))
suite.skip("18_precision",
           "all arithmetic is exact integers below 2^20, so no rounding can occur")
suite.skip("19_collision", "the solution sorts and scans and never hashes a key")
suite.add_many("20_heuristic_trap", [
    document([10, 9, 8, 4, 3, 2]),
    document([MAX_SCORE, 1, MAX_SCORE - 1, 2, MAX_SCORE - 2, 3]),
    document([MAX_SCORE, 500, 500, 500, 500, 1]),
    document([5, 4, 5, 4, 5, 4, 5, 4]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
