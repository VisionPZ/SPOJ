#!/usr/bin/env python3
import math
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "5\n2 4 3\n2 5 1\n9 3 6\n3 8 7\n6 1 10\n"


def formula(first, second, target):
    return target <= max(first, second) and target % math.gcd(first, second) == 0


def bfs(first, second, target):
    start = (0, 0)
    seen = {start}
    pending = deque([start])
    while pending:
        a, b = pending.popleft()
        if a == target or b == target:
            return True
        following = [(first, b), (a, second), (0, b), (a, 0)]
        pour = min(a, second - b)
        following.append((a - pour, b + pour))
        pour = min(b, first - a)
        following.append((a + pour, b - pour))
        for state in following:
            if state not in seen:
                seen.add(state)
                pending.append(state)
    return False


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        first, second, target = (int(tokens[3 * index + offset]) for offset in range(1, 4))
        lines.append("YES" if formula(first, second, target) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "NO\nYES\nYES\nYES\nNO\n"

for first in range(1, 11):
    for second in range(1, 11):
        for target in range(1, 11):
            assert bfs(first, second, target) == formula(first, second, target), (first, second, target)


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in cases)


generator = random.Random(20261210)
LIMIT = 10 ** 8
MAX_CASES = [(generator.randint(1, LIMIT), generator.randint(1, LIMIT), generator.randint(1, LIMIT))
             for _ in range(2000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(LIMIT, LIMIT, LIMIT)] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAY99_3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(2, 4, 2)]),
    document([(2, 4, 5)]),
    document([(1, 10, 10)]),
])
suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT, LIMIT)]),
    document([(1, LIMIT, LIMIT)]),
    document([(LIMIT, 1, LIMIT - 1)]),
])
suite.add_many("04_structured", [
    document([(index, index * 2, index) for index in range(1, 51)]),
    document([(index, index * 2, index * 3) for index in range(1, 51)]),
    document([(6, 4, index) for index in range(1, 11)]),
])
suite.add_many("05_adversarial", [
    document([(2, 3, 4)]),
    document([(4, 6, 5)]),
    document([(3, 5, 4)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000), rng.randint(1, 1000), rng.randint(1, 1000)) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b, c) for a in range(1, 6) for b in range(1, 6) for c in range(1, 8)]
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", document(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  3  4 \n",
    "1\r\n2 3 4\r\n",
])
suite.add_many("11_state", [
    document([(2, 3, 4), (2, 3, 1)]),
    document([(2, 3, 4), (2, 5, 4)]),
])
suite.add("12_numeric", "largest_values",
          document([(LIMIT, LIMIT - 1, LIMIT - 1)]))
suite.add("13_long_run", "many_cases", document([(12, 18, 6)] * 1000))
suite.add("14_extreme", "combined_maxima", document([(LIMIT, LIMIT - 1, LIMIT - 1)] * 500))
suite.add("15_envelope", "no_final_newline", "1\n2 3 4", raw=True)
suite.add("15_envelope", "tabs", "1\t2\t3\t4\n")
suite.skip("16_recursion", "a closed criterion with no recursion")
suite.skip("17_memory", "two 64-bit scalars are the whole state")
suite.skip("18_precision", "values below 10^8 are exact in 64-bit integers")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the gcd criterion is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
