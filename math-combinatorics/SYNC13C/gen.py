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

SAMPLE = "2\n3 1\n4 5\n"


def formula(first, second):
    if first % 2 == 1 and second % 2 == 1:
        return "Ramesh"
    return "Suresh"


def brute(first, second):
    known = {}

    def win(left, right):
        if left > right:
            left, right = right, left
        key = (left, right)
        if key in known:
            return known[key]
        result = False
        for other in (left, right):
            for part in range(1, other):
                if not win(part, other - part):
                    result = True
                    break
            if result:
                break
        known[key] = result
        return result

    if win(first, second):
        return "Suresh"
    return "Ramesh"


for first in range(1, 26):
    for second in range(first, 26):
        assert formula(first, second) == brute(first, second), (first, second)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        first = int(tokens[position])
        second = int(tokens[position + 1])
        position += 2
        lines.append(formula(first, second))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Ramesh\nSuresh\n"


def document(pairs):
    text = f"{len(pairs)}\n"
    for first, second in pairs:
        text += f"{first} {second}\n"
    return text


MAX_INPUT = document([[10000, 10000] for _ in range(1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[9999, 9999] for _ in range(1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SYNC13C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 1], [1, 2], [1, 3], [2, 2]]),
    document([[2, 3], [3, 3], [1, 4]]),
])
suite.add_many("03_boundary", [
    document([[1, 10000], [9999, 10000], [10000, 10000], [9998, 9999]]),
    document([[1, 2], [1, 3], [2, 2], [2, 3]]),
])
suite.add_many("04_structured", [
    document([[value, value] for value in range(1, 101)]),
    document([[value, value] for value in range(100, 0, -1)]),
    document([[index % 2 + 1, 10000 - index] for index in range(100)]),
    document([[index + 1, 10001 - (index + 1)] for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([[2, 2], [2, 4], [4, 4], [1, 9999], [3, 3]]),
    document([[1, 1], [9999, 9999], [2, 10000], [9998, 10000]]),
])

suite.random_cases(lambda rng, count: document(
    [sorted((rng.randint(1, 10000), rng.randint(1, 10000)))
     for _ in range(rng.randint(1, 40))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [[first, second] for first in range(1, 13) for second in range(first, 13)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_odd_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3  1 \n4   5\n",
    "2\r\n3 1\r\n4 5\r\n",
])
suite.add_many("11_state", [
    "3\n1 2\n1 2\n2 1\n",
    "2\n2 2\n2 2\n",
])
suite.add("12_numeric", "largest_values",
          document([[10000, 10000], [9999, 10000], [10000, 9999]]))
suite.add("13_long_run", "thousand_smallest", document([[1, 1] for _ in range(1000)]))
suite.add("14_extreme", "combined_maxima", document(
    [[10000, 10000] if index % 2 == 0 else [9999, 10000] for index in range(1000)]))
suite.add("15_envelope", "no_final_newline", "2\n3 1\n4 5", raw=True)
suite.add("15_envelope", "tabs", "2\n3\t1\n4\t5\n")
suite.add("15_envelope", "leading_zeros", "2\n0003 0001\n0004 0005\n")
suite.add("20_heuristic_trap", "even_sum_positions",
          document([[2, 2], [2, 4], [4, 4], [2, 6]]))
suite.skip("16_recursion", "the game analysis is a closed-form parity check, with no recursion")
suite.skip("17_memory", "two integers per test case are the whole state, so memory is constant")
suite.skip("18_precision", "only the parity of two bounded integers is computed, never a magnitude")
suite.skip("19_collision", "no hashing, map or string key is used anywhere in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
