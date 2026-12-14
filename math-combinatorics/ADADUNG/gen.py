#!/usr/bin/env python3
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 1000000007
LIMIT = 10000000
SAMPLE = "5\n2\n3\n10\n100\n666\n"
DERANGEMENTS = array("I", [1, 0])


def derangement(n):
    while len(DERANGEMENTS) <= n:
        k = len(DERANGEMENTS)
        DERANGEMENTS.append(((k - 1) * (DERANGEMENTS[k - 1] + DERANGEMENTS[k - 2])) % MOD)
    return DERANGEMENTS[n]


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    return "".join(f"{derangement(int(tokens[1 + index]))}\n" for index in range(count))


assert oracle(SAMPLE) == "1\n2\n1334961\n944828409\n769756093\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([LIMIT] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 99999 + [LIMIT - 1])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADADUNG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
    document([2, 1]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([1] * 100000),
    document([2] * 100000),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([index % 3 + 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([LIMIT, 1]),
    document([1, LIMIT]),
    document([LIMIT - 1, LIMIT]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a, b] for a in range(1, 6) for b in range(1, 6)]
    cases += [[a, b, c] for a in range(1, 4) for b in range(1, 4) for c in range(1, 4)]
    for index in range(0, len(cases), 10):
        block = [value for case in cases[index:index + 10] for value in case]
        yield f"g{index:03d}", document(block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "one_below_maximum", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n",
    "1\r\n2\r\n",
])
suite.add_many("11_state", [
    document([5, 5]),
    document([5, 3, 5]),
])
suite.add("12_numeric", "largest_values", document([LIMIT, LIMIT, LIMIT]))
suite.add("13_long_run", "maximum_repeated", document([LIMIT] * 10000))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 99998 + [1, LIMIT]))
suite.add("15_envelope", "no_final_newline", "2\n5\n10000000", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t3\n")
suite.add("17_memory", "half_maximum", document([LIMIT] * 50000))
suite.skip("16_recursion", "the solution is a flat loop over n, with no recursion or chained structure")
suite.skip("18_precision", "every product is an exact 64-bit integer below 2^54, reduced modulo a constant")
suite.skip("19_collision", "no hashing or keyed container is used, only one dense index array")
suite.skip("20_heuristic_trap", "the derangement recurrence is exact for every n, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
