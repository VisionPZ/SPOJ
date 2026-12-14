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

MOD = 1000000007
LIMIT = 1000000

WAYS = [0] * (LIMIT + 1)
WAYS[0] = 1
for value in range(2, LIMIT + 1):
    WAYS[value] = (value - 1) * (WAYS[value - 1] + WAYS[value - 2]) % MOD


def brute(n):
    return sum(1 for perm in itertools.permutations(range(n))
               if all(perm[index] != index for index in range(n)))


for n in range(0, 8):
    assert WAYS[n] == brute(n), n

SAMPLE = "3\n1\n2\n7\n"


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = [str(WAYS[int(tokens[1 + index])]) for index in range(count)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n1\n1854\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([LIMIT] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document([LIMIT - 1] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("NOVICE62", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([1, LIMIT]),
    document([LIMIT]),
    document([LIMIT - 1]),
    document([2, LIMIT - 2]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([500000] * 100),
    document([1] * 100 + [2] * 100),
])
suite.add_many("05_adversarial", [
    document([LIMIT] + [1] * 999),
    document([LIMIT - 1, LIMIT, LIMIT - 2]),
    document([7] * 1000),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(0, 20, 10):
        yield f"n{start:03d}", document(list(range(start + 1, start + 11)))
    yield "pairs", document([a * 1000 + b
                             for a in range(1, 5) for b in range(1, 5)])
    yield "mixed", document(list(range(21, 41)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_near_max", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 7 \n",
    "3\r\n1\r\n2\r\n7\r\n",
])
suite.add_many("11_state", [
    document([7, 7]),
    document([LIMIT, 1, LIMIT]),
    document([2, 1, 7, 2, 7]),
])
suite.add("12_numeric", "largest_values", document([LIMIT, LIMIT - 1, 999983]))
suite.add("13_long_run", "repeated", document([123456] * 1000))
suite.add("14_extreme", "combined_maxima",
          document([LIMIT, LIMIT - 1, 1, 2] * 250))
suite.add("15_envelope", "no_final_newline", "3\n1\n2\n7", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t7\n")
suite.add("16_recursion", "deepest_chain",
          document([LIMIT - index for index in range(1000)]))
suite.skip("17_memory",
           "the largest allocation is one 1000001-entry int array, about 4 MB")
suite.skip("18_precision",
           "all arithmetic is exact integer arithmetic modulo 1000000007")
suite.skip("19_collision",
           "no hashing is used: values are indexed directly by n in an array")
suite.skip("20_heuristic_trap",
           "the derangement recurrence is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
