#!/usr/bin/env python3
import heapq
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
MAX_N = 200000

SAMPLE = "2\n1 0 0 3\n3 1 2 6\n"


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        c = int(tokens[position + 2])
        n = int(tokens[position + 3])
        position += 4
        lower = []
        upper = []
        total = 0
        value = 1
        for index in range(1, n + 1):
            if index > 1:
                value = (a * (-lower[0]) + b * index + c) % MOD
            total += value
            if not lower or value <= -lower[0]:
                heapq.heappush(lower, -value)
            else:
                heapq.heappush(upper, value)
            if len(lower) > len(upper) + 1:
                heapq.heappush(upper, -heapq.heappop(lower))
            elif len(upper) > len(lower):
                heapq.heappush(lower, -heapq.heappop(upper))
        lines.append(str(total))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n103\n"


def document(cases):
    text = f"{len(cases)}\n"
    for a, b, c, n in cases:
        text += f"{a} {b} {c} {n}\n"
    return text


generator = random.Random(20261213)
MAX_CASES = [(generator.randrange(MOD), generator.randrange(MOD),
              generator.randrange(MOD), MAX_N) for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [(0, 0, MOD - 1, MAX_N)] * 100
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
EXTREME_CASES = [(MOD - 1, MOD - 1, MOD - 1, MAX_N)] * 20
EXTREME_INPUT = document(EXTREME_CASES)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

suite = Suite("WEIRDFN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0, 0, 1)]),
    document([(0, 0, 0, 2)]),
    document([(1, 1, 1, 2)]),
    document([(0, 0, 0, 1), (0, 0, 0, 2)]),
    document([(MOD - 1, MOD - 1, MOD - 1, 3)]),
])
suite.add_many("03_boundary", [
    document([(0, 0, 0, MAX_N)]),
    document([(MOD - 1, MOD - 1, MOD - 1, MAX_N)]),
    document([(0, 0, MOD - 1, MAX_N)]),
    document([(MOD - 1, 0, 0, MAX_N)]),
    document([(0, MOD - 1, 0, MAX_N)]),
])
suite.add_many("04_structured", [
    document([(0, 1, 0, MAX_N)]),
    document([(0, MOD - 1, 1, MAX_N)]),
    document([(0, 0, 2, MAX_N)]),
    document([(0, 0, 1, MAX_N)]),
    document([(1, 0, 1, MAX_N)]),
    document([(0, 2, 0, MAX_N)]),
])
suite.add_many("05_adversarial", [
    document([(1, 1, 1, MAX_N)]),
    document([(MOD - 2, MOD - 2, MOD - 2, MAX_N)]),
    document([(2, 3, 5, MAX_N)]),
    document([(999999937, 1000000006, 123456789, MAX_N)]),
    document([(1000000000, 1000000000, 1000000000, MAX_N)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randrange(MOD), rng.randrange(MOD), rng.randrange(MOD),
      rng.randint(1, 2000)) for _ in range(count)]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    combinations = [(a, b, c) for a in range(3) for b in range(3)
                    for c in range(3)]
    for n in (2, 3, 4):
        yield f"n{n}", document([(a, b, c, n) for a, b, c in combinations])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_largest", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 0 0 3 \n 3 1 2 6 \n",
    "2\r\n1 0 0 3\r\n3 1 2 6\r\n",
    "2\n\n1 0 0 3\n\n3 1 2 6\n\n",
    "2\n1\t0\t0\t3\n3\t1\t2\t6\n",
])
suite.add_many("11_state", [
    document([(1, 2, 3, 5), (1, 2, 3, 5)]),
    document([(1, 2, 3, 5), (3, 2, 1, 5)]),
    document([(0, 0, MOD - 1, 7), (0, 0, MOD - 1, 7)]),
])
suite.add_many("12_numeric", [
    document([(MOD - 1, MOD - 1, 0, MAX_N)]),
    document([(0, MOD - 1, MOD - 1, MAX_N)]),
    document([(MOD - 1, 1, 0, MAX_N)]),
])
suite.add("13_long_run", "single_max_case", document([(1, 1, 2, MAX_N)]))
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT,
          expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "2\n1 0 0 3\n3 1 2 6", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n01 0000000000 00 03\n3 1 2 6\n")
suite.add("15_envelope", "trailing_spaces", "2\n1 0 0 3   \n3 1 2 6   \n")
suite.skip("16_recursion", "both heaps are iterative arrays, no recursion exists")
suite.skip("17_memory", "two heaps of n ints peak near 1.6 MB, far below the 1536 MB limit")
suite.skip("18_precision", "every value and the sum are exact integers in 64 bits")
suite.skip("19_collision", "no hashing or key clustering anywhere, only integer comparisons")
suite.add_many("20_heuristic_trap", [
    document([(7, 11, 13, 1000)]),
    document([(999999937, 12345, 67890, 5000)]),
    document([(3, 1, 2, 6), (5, 3, 7, 50)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
