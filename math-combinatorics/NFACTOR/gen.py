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

SAMPLE = "5\n1 3 1\n1 10 2\n1 10 3\n1 100 3\n1 1000 0\n"
LIMIT = 1000000

omega = [0] * (LIMIT + 1)
for value in range(2, LIMIT + 1):
    if omega[value] == 0:
        for multiple in range(value, LIMIT + 1, value):
            omega[multiple] += 1
lists = [[] for _ in range(11)]
for value in range(1, LIMIT + 1):
    if omega[value] <= 10:
        lists[omega[value]].append(value)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        first, second, wanted = (int(tokens[3 * index + offset]) for offset in range(1, 4))
        group = lists[wanted]
        lines.append(str(bisect.bisect_right(group, second)
                         - bisect.bisect_left(group, first)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n2\n0\n8\n1\n"


def distinct_primes(value):
    count = 0
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            count += 1
            while value % divisor == 0:
                value //= divisor
        divisor += 1
    if value > 1:
        count += 1
    return count


for value in range(1, 2000):
    assert omega[value] == distinct_primes(value), value


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{a} {b} {n}\n" for a, b, n in cases)


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(10000):
    first = generator.randint(1, LIMIT)
    second = generator.randint(first, LIMIT)
    MAX_CASES.append((first, second, generator.randint(0, 10)))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT, index % 11) for index in range(10000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NFACTOR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 0)]),
    document([(1, 1, 1)]),
    document([(2, 2, 1)]),
    document([(30, 30, 3)]),
    document([(100, 200, 2)]),
    document([(14, 14, 2)]),
])
suite.add_many("03_boundary", [
    document([(1, LIMIT, 1)]),
    document([(1, LIMIT, 0)]),
    document([(LIMIT, LIMIT, 7)]),
])
suite.add_many("04_structured", [
    document([(1, 100, index) for index in range(0, 5)]),
    document([(index * 100 + 1, index * 100 + 100, 2) for index in range(10)]),
    document([(1, 1000, 3)]),
])
suite.add_many("05_adversarial", [
    document([(1, LIMIT, 8)]),
    document([(1, LIMIT, 10)]),
    document([(2, 2, 0)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(5):
        first = rng.randint(1, LIMIT)
        second = rng.randint(first, LIMIT)
        cases.append((first, second, rng.randint(0, 10)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(1, value, 0) for value in range(1, 21)]
    cases += [(1, value, 1) for value in range(1, 21)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  10  2 \n",
    "1\r\n1 10 2\r\n",
])
suite.add("12_numeric", "maximum_range", document([(1, LIMIT, 1), (1, LIMIT, 2)]))
suite.add("13_long_run", "many_queries", document([(1, LIMIT, 1)] * 5000))
suite.add("14_extreme", "combined_maxima", document([(LIMIT, LIMIT, 7)] * 5000))
suite.add("15_envelope", "no_final_newline", "1\n1 10 2", raw=True)
suite.add("15_envelope", "tabs", "1\t1\t10\t2\n")
suite.skip("11_state", "the sieve is built once and queries never change it")
suite.skip("16_recursion", "the sieve is iterative")
suite.skip("17_memory", "byte arrays of a million entries and grouped lists")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "values are indexed directly, never hashed")
suite.skip("20_heuristic_trap", "the sieve is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
