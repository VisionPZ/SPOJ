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

SAMPLE = "2 5\n2 6\n0 10\n-1 -1\n"


def solve_pair(m, n):
    best_k = 0
    best = abs(20 * m)
    for k in range(1, 21):
        diff = abs(k * n - 20 * m)
        if diff <= best:
            best = diff
            best_k = k
    best_p = 0
    best = abs(100 * m)
    for p in range(1, 101):
        diff = abs(p * n - 100 * m)
        if diff <= best:
            best = diff
            best_p = p
    bar = "*" * best_k + "-" * (20 - best_k)
    pct = f"{best_p}%"
    left = (20 - len(pct) + 1) // 2
    return bar[:left] + pct + bar[left + len(pct):]


def oracle(text):
    tokens = text.split()
    lines = []
    index = 0
    while index + 1 < len(tokens):
        m = int(tokens[index])
        n = int(tokens[index + 1])
        index += 2
        if m == -1 and n == -1:
            break
        lines.append(solve_pair(m, n))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == (
    "********-40%--------\n"
    "*******--33%--------\n"
    "---------0%---------\n"
)


def document(cases):
    return "".join(f"{m} {n}\n" for m, n in cases) + "-1 -1\n"


MAX_INPUT = document([(1000000000, 1000000000)] * 25000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(index % 10, 1) for index in range(30000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("INDIPROG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 1)]),
    document([(1, 1)]),
    document([(0, 5)]),
    document([(1, 2)]),
    document([(3, 4)]),
])
suite.add_many("03_boundary", [
    document([(0, 1000000000)]),
    document([(1000000000, 1000000000)]),
    document([(999999999, 1000000000)]),
    document([(1, 1000000000)]),
    document([(0, 2)]),
    document([(1, 20)]),
])
suite.add_many("04_structured", [
    document([(index, 1000000) for index in range(100)]),
    document([(1000000 - index, 1000000) for index in range(100)]),
    document([(500000, 1000000)] * 50),
    document([(index % 7, 7 + index % 5) for index in range(100)]),
    document([(index % 2, 2) for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([(999999937, 999999983)]),
    document([(123456789, 987654321)]),
    document([(0, 999999999)]),
    document([(500000000, 999999999)]),
    document([(999999999, 999999999)]),
])


def random_pair(rng):
    n = rng.randint(1, 1000000000)
    return (rng.randint(0, n), n)


suite.random_cases(lambda rng, count: document(
    [random_pair(rng) for _ in range(20)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(m, n) for n in range(1, 9) for m in range(0, n + 1)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "long_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2   5 \n\t0\t10\r\n-1 -1\n",
    "\n\n2 5\n   2 6   \n-1 -1\n",
    "007 010\n-1 -1\n",
])
suite.add_many("11_state", [
    document([(5, 7), (5, 7), (5, 7)]),
    document([(5, 7), (1, 3), (5, 7), (1, 3)]),
    document([(1000000000, 1000000000), (0, 1), (1000000000, 1000000000)]),
])
suite.add_many("12_numeric", [
    document([(1000000000, 1000000000)] * 3),
    document([(0, 1000000000), (1000000000, 1000000000), (1, 1000000000)]),
    document([(999999999, 1000000000)] * 2),
])
suite.add("13_long_run", "varied",
          document([(index * 7919 % 1000000000, 1000000000) for index in range(5000)]))
suite.add("14_extreme", "combined", document(
    [(1000000000, 1000000000), (0, 1000000000), (999999999, 1000000000),
     (1, 1000000000)] * 100))
suite.add("15_envelope", "no_final_newline", "2 5\n1 3", raw=True)
suite.add("15_envelope", "tabs", "2\t5\n1\t3\n-1 -1\n")
suite.add("15_envelope", "trailing_spaces", "2 5   \n1 3  \n-1 -1  \n")
suite.add_many("18_precision", [
    document([(1, 200)]),
    document([(1, 40)]),
    document([(3, 40)]),
    document([(1, 8)]),
    document([(3, 8)]),
    document([(7, 8)]),
])
suite.add_many("20_heuristic_trap", [
    document([(5, 6)]),
    document([(3, 7)]),
    document([(1, 7)]),
    document([(25000000, 1000000000)]),
])
suite.skip("16_recursion", "the solution is a flat loop over test cases, with no recursion at all")
suite.skip("17_memory", "only two fixed 20-character stack buffers are ever allocated")
suite.skip("19_collision", "no hashing or keyed containers: comparisons are exact integer products")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
