#!/usr/bin/env python3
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

INT_MIN = -2147483648
INT_MAX = 2147483647
MAX_CASES = 19
MAX_SIZE = 30


def brute(values, smart):
    @lru_cache(maxsize=None)
    def solve(left, right):
        if left == right:
            return 0
        next_left = solve(left + 1, right)
        next_right = solve(left, right - 1)
        if (right - left + 1) % 2 == 0:
            return max(values[left] + next_left, values[right] + next_right)
        if smart:
            return min(next_left, next_right)
        return max(next_left, next_right)

    return solve(0, len(values) - 1)


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(test_count):
        size = int(tokens[position])
        position += 1
        values = tuple(int(token) for token in tokens[position:position + size])
        position += size
        answers.append(f"{brute(values, False)} {brute(values, True)}")
    return "\n".join(answers) + "\n"


SAMPLE = """2
4
5 8 4 2
4
8 5 4 2
"""
SAMPLE_OUT = """13 10
13 12
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2\n5 8\n") == "8 8\n"
assert oracle("1\n4\n1 2 3 4\n") == "7 6\n"
assert oracle("1\n6\n3 1 4 1 5 9\n") == "18 16\n"
assert oracle("1\n12\n12 34 345 11 34 435 9123 123 123 45 9 8\n") == "10079 9646\n"
assert oracle("1\n2\n-5 -8\n") == "-5 -5\n"


def block(cases):
    lines = [str(len(cases))]
    for values in cases:
        lines.append(str(len(values)))
        lines.append(" ".join(str(value) for value in values))
    return "\n".join(lines) + "\n"


def random_block(rng, item_count):
    cases = []
    remaining = item_count
    while remaining >= 2 and len(cases) < MAX_CASES:
        size = rng.choice([4, 6, 8, 10, 12, 14, 20, 24, 30])
        size = min(size, remaining if remaining % 2 == 0 else remaining - 1)
        if size < 2:
            break
        mode = rng.random()
        if mode < 0.5:
            values = [rng.randint(INT_MIN, INT_MAX) for _ in range(size)]
        elif mode < 0.75:
            values = [rng.randint(-1000, 1000) for _ in range(size)]
        else:
            values = [rng.choice([INT_MIN, INT_MAX, 0, -1, 1,
                                  rng.randint(-100, 100)]) for _ in range(size)]
        cases.append(values)
        remaining -= size
    if not cases:
        cases.append([0, 0])
    return block(cases)


def exhaustive_blocks():
    pairs = [[first, second]
             for first in range(-2, 3) for second in range(-2, 3)]
    yield "pairs", block(pairs)
    quads = []
    for first in range(2):
        for second in range(2):
            for third in range(2):
                for fourth in range(2):
                    quads.append([first, second, third, fourth])
    yield "quads", block(quads)


suite = Suite("CODEM4", oracle, ROOT, level=2,
              max_input_bytes=7000, max_output_bytes=500)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([[0, 0]]),
    block([[1, 1]]),
    block([[5, 8]]),
    block([[-1, -2]]),
    block([[INT_MIN, 0]]),
    block([[7, 7, 7, 7]]),
    block([[1, -1, 2, -2]]),
    block([[0, INT_MAX, 0, INT_MIN]]),
])
suite.add_many("03_boundary", [
    block([[INT_MIN, INT_MAX]]),
    block([[INT_MAX, INT_MIN]]),
    block([[INT_MIN, INT_MIN]]),
    block([[INT_MAX, INT_MAX]]),
    block([[INT_MAX - 1, INT_MIN + 1]]),
    block([[INT_MAX, INT_MAX, INT_MIN, 0]]),
    block([[INT_MAX] * MAX_SIZE]),
    block([[INT_MIN] * MAX_SIZE]),
    block([list(range(INT_MAX - 10, INT_MAX - 10 + MAX_SIZE))]),
])
suite.add_many("04_structured", [
    block([list(range(1, 31))]),
    block([list(range(30, 0, -1))]),
    block([[7] * MAX_SIZE]),
    block([[7, 7, 8, 8, 9, 9, 10, 10]]),
    block([[1, 2] * 15]),
    block([[2, 1] * 15]),
    block([[-1, 1] * 15]),
    block([[-30, 30] * 15]),
    block([[0, 0, 0, 0, 5, 5]]),
])
suite.add_many("05_adversarial", [
    block([[INT_MAX] * MAX_SIZE] * 5),
    block([[INT_MIN] * MAX_SIZE] * 5),
    block([[INT_MAX, INT_MIN] * 15] * 5),
    block([[-1, INT_MAX] * 15] * 5),
    block([[INT_MAX, INT_MIN] * 15, [INT_MIN, INT_MAX] * 15] * 3),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", block(
    [[-(10 ** 9) + index for index in range(MAX_SIZE)] for _ in range(MAX_CASES)]))
suite.add("09_max_output", "full", block([[INT_MIN] * MAX_SIZE] * MAX_CASES))
suite.add_many("10_format", [
    "2\r\n4\r\n5 8 4 2\r\n4\r\n8 5 4 2\r\n",
    "\n\n2\n\n4\n5 8 4 2\n\n4\n8 5 4 2\n\n",
    "2\n4\n 5  8  4  2 \n4\n 8  5  4  2 \n",
    "2\n2\n0005 0008\n2\n-0 -0\n",
    "1\n4\n5 8 4 2",
    "2\n4\n5\t8\t4\t2\n4\n8\t5\t4\t2\n",
])
suite.add_many("11_state", [
    block([[5, 8, 4, 2], [8, 5, 4, 2]] * 9),
    block([[INT_MAX, INT_MIN] * 15] * 19),
    block([[1, 2, 3, 4], [4, 3, 2, 1], [-1, -2, -3, -4]] * 6),
    block([[0, 0], [INT_MAX, INT_MIN]] * 9),
])
suite.add_many("12_numeric", [
    block([[INT_MIN, INT_MAX, INT_MIN, INT_MAX]]),
    block([[INT_MIN, INT_MIN, INT_MAX, INT_MAX]]),
    block([[INT_MAX, INT_MAX, INT_MIN, INT_MIN]]),
    block([[INT_MIN + 1, INT_MAX - 1] * 15]),
    block([[INT_MAX - 1, INT_MIN + 1] * 15]),
    block([[-2147483647, -1] * 15]),
])
suite.add("13_long_run", "many_cases", block(
    [[rng_value for rng_value in random.Random(seed + 900).sample(
        range(-2000000000, 2000000000, 1000003), MAX_SIZE)]
      for seed in range(MAX_CASES)]))
suite.add("14_extreme", "combined", block(
    [[INT_MIN if index % 2 == 0 else INT_MAX for index in range(MAX_SIZE)]
     for _ in range(MAX_CASES)]))
suite.add("15_envelope", "no_newline",
          "1\n2\n5 8", raw=True)
suite.add("15_envelope", "tabs",
          "1\n4\n5\t8\t4\t2\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "1\n4\n0005 0008 0004 0002\n", raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          "1\r\n2\r\n-5 -8", raw=True)
suite.add("16_recursion", "deepest_chain", block(
    [[(-1) ** index * (index * 70000000) for index in range(MAX_SIZE)]]))
suite.add("17_memory", "max_tables", block(
    [[INT_MAX - (index % 7) for index in range(MAX_SIZE)] for _ in range(MAX_CASES)]))
suite.skip("18_precision", "All values are integers and the statement has no fractional or rounded quantities.")
suite.skip("19_collision", "The solution indexes a flat interval table; the statement defines no hash container or keys.")
assert oracle("1\n4\n1 1 3 2\n") == "5 4\n"
suite.add("20_heuristic_trap", "greedy_end_fails",
          block([[1, 1, 3, 2]]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
