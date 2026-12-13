#!/usr/bin/env python3
import math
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

MOD = 761238923
SAMPLE = "1\n2\n0\n"


def brute(n):
    ways = [1]
    for box in range(1, n + 1):
        following = [0] * (box + 1)
        running = 0
        for total in range(box + 1):
            if total < len(ways):
                running += ways[total]
            following[total] = running
        ways = following
    return ways[n]


for n in range(0, 8):
    assert brute(n) == math.comb(2 * n, n) // (n + 1), n

ANSWERS = [math.comb(2 * n, n) // (n + 1) % MOD for n in range(101)]


def oracle(text):
    lines = []
    for token in text.split():
        n = int(token)
        if n == 0:
            break
        lines.append(str(ANSWERS[n]))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "1\n2\n"


def document(cases):
    return "".join(f"{value}\n" for value in cases) + "0\n"


MAX_INPUT = document([100] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
LONGEST = max(range(1, 101), key=lambda n: len(str(ANSWERS[n])))
MAX_OUTPUT = document([LONGEST] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("QCJ2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1, 1]),
    document([2]),
    document([2, 2]),
])
suite.add_many("03_boundary", [
    document([100]),
    document([99, 100]),
    document([1, 100]),
    document([98, 99, 100]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([100] * 100),
    document([1 if index % 2 == 0 else 100 for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([100] * 1000),
    document([100, 1] * 500),
    document([50] * 1000),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=200)


def exhaustive_blocks():
    for start in range(1, 101, 10):
        values = list(range(start, min(start + 10, 101)))
        yield f"g{start:03d}", document(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 0 \n",
    "1\r\n2\r\n0\r\n",
])
suite.add_many("11_state", [
    document([100, 1, 100, 1, 100]),
    document([1, 100, 1, 100, 1]),
])
suite.add("12_numeric", "max_repeated", document([100] * 4))
suite.add("13_long_run", "ten_thousand_max", document([100] * 10000))
suite.add("14_extreme", "fifty_thousand_mixed",
          document([100 - (index % 100) for index in range(50000)]))
suite.add("15_envelope", "no_final_newline", "1\n2\n0", raw=True)
suite.add("15_envelope", "tabs", "1\t2\t0\n")
suite.add("15_envelope", "leading_zeros", "001\n010\n100\n0\n")
suite.add("15_envelope", "trailing_spaces", "1 \n2 \n0 \n")
suite.skip("16_recursion", "the input is a flat list of integers; nothing recurses or chains")
suite.skip("17_memory", "N is at most 100, so the whole state is a 101-entry answer table")
suite.skip("18_precision",
           "the answer is an exact integer reduced modulo a fixed constant; no floating point runs")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere in the computation")
suite.skip("20_heuristic_trap", "the count is a closed formula, so there is no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
