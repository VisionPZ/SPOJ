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

SAMPLE = ("3 400 500 600 10 9 11\n"
          "8 400 600 600 11 9 10 14 9 9 13 15\n"
          "0\n")

MAX_WORKERS = 10 ** 9
MAX_COST = 10 ** 6
MAX_MONTHS = 24
MAX_CASES = 1000


def solve(hire, salary, severance, needs):
    levels = sorted(set(needs) | {0})
    inf = float("inf")
    dp = [inf] * len(levels)
    dp[0] = 0
    for required in needs:
        nxt = [inf] * len(levels)
        for target, workers in enumerate(levels):
            if workers < required:
                continue
            for source, previous in enumerate(levels):
                if dp[source] == inf:
                    continue
                if workers > previous:
                    change = hire * (workers - previous)
                else:
                    change = severance * (previous - workers)
                cost = dp[source] + salary * workers + change
                if cost < nxt[target]:
                    nxt[target] = cost
        dp = nxt
    return min(dp)


def brute(hire, salary, severance, needs):
    top = max(needs)
    inf = float("inf")
    dp = [inf] * (top + 1)
    dp[0] = 0
    for required in needs:
        nxt = [inf] * (top + 1)
        for workers in range(required, top + 1):
            for previous in range(top + 1):
                if dp[previous] == inf:
                    continue
                if workers > previous:
                    change = hire * (workers - previous)
                else:
                    change = severance * (previous - workers)
                cost = dp[previous] + salary * workers + change
                if cost < nxt[workers]:
                    nxt[workers] = cost
        dp = nxt
    return min(dp)


for trial in range(300):
    generator = random.Random(9900 + trial)
    needs = [generator.randint(0, 5) for _ in range(generator.randint(1, 5))]
    hire = generator.randint(1, 9)
    salary = generator.randint(1, 9)
    severance = generator.randint(1, 9)
    assert solve(hire, salary, severance, needs) == brute(hire, salary, severance, needs), (
        hire, salary, severance, needs)


def oracle(text):
    tokens = text.split()
    position = 0
    number = 0
    lines = []
    while position < len(tokens):
        months = int(tokens[position])
        position += 1
        if months == 0:
            break
        hire = int(tokens[position])
        salary = int(tokens[position + 1])
        severance = int(tokens[position + 2])
        position += 3
        needs = [int(tokens[position + offset]) for offset in range(months)]
        position += months
        number += 1
        lines.append(f"Case {number}, cost = ${solve(hire, salary, severance, needs)}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "Case 1, cost = $19900\nCase 2, cost = $66600\n"


def document(cases):
    lines = []
    for hire, salary, severance, needs in cases:
        lines.append(f"{len(needs)} {hire} {salary} {severance} " + " ".join(map(str, needs)))
    lines.append("0")
    return "\n".join(lines) + "\n"


MAX_INPUT = document([(MAX_COST, MAX_COST, MAX_COST, [MAX_WORKERS] * MAX_MONTHS)
                      for _ in range(MAX_CASES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(MAX_COST, MAX_COST, MAX_COST - 1, [MAX_WORKERS] * MAX_MONTHS)
                       for _ in range(MAX_CASES)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT_EXPECTED) == len(MAX_OUTPUT_EXPECTED)
LONG_RUN = document([(MAX_COST, 1 + index % 997, MAX_COST,
                      [(index * 37 + 11) % MAX_WORKERS] * MAX_MONTHS)
                     for index in range(MAX_CASES)])

suite = Suite("MKBUDGET", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1, [0])]),
    document([(1, 1, 1, [1])]),
    document([(5, 2, 3, [0, 0])]),
    document([(7, 7, 7, [1, 0, 1])]),
])
suite.add_many("03_boundary", [
    document([(1, 1, 1, [MAX_WORKERS])]),
    document([(MAX_COST, MAX_COST, MAX_COST, [0] * MAX_MONTHS)]),
    document([(1, MAX_COST, 1, [1] * MAX_MONTHS)]),
    document([(MAX_COST, 1, MAX_COST, [MAX_WORKERS] * MAX_MONTHS)]),
])
suite.add_many("04_structured", [
    document([(10, 20, 30, list(range(1, 25)))]),
    document([(10, 20, 30, list(range(24, 0, -1)))]),
    document([(10, 20, 30, [7] * MAX_MONTHS)]),
    document([(10, 20, 30, [0, 15] * 12)]),
    document([(10, 20, 30, [5, 5, 5, 5])]),
])
suite.add_many("05_adversarial", [
    document([(400, 500, 600, [10, 9, 11])]),
    document([(1, 1000, 1, [5, 0, 5])]),
    document([(1, 1, 1000, [5, 0, 5])]),
    document([(100, 1, 100, [10, 0, 10, 0, 10])]),
])
suite.random_cases(lambda rng, count: document([
    (rng.randint(1, 1000), rng.randint(1, 1000), rng.randint(1, 1000),
     [rng.randint(0, 50) for _ in range(rng.randint(1, MAX_MONTHS))])
    for _ in range(count)]),
    seeds=32, per_seed=3)


def exhaustive_blocks():
    cases = []
    for hire in (1, 3):
        for salary in (1, 2):
            for severance in (1, 2):
                for months in (1, 2):
                    for needs in itertools.product(range(3), repeat=months):
                        cases.append((hire, salary, severance, list(needs)))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_cost_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 3 4 5 \n 0 \n",
    "1\t2\t3\t4\t5\n0\n",
    "1\r\n2\r\n3\r\n4\r\n5\r\n0\r\n",
    "1 2 3 4 5 1 2 3 4 6 0\n",
    "1\n2 3 4 5\n\n0\n",
])
suite.add_many("11_state", [
    document([(2, 3, 4, [1, 2]), (2, 3, 4, [1, 2])]),
    document([(2, 3, 4, [1, 2]), (4, 3, 2, [2, 1])]),
])
suite.add("12_numeric", "largest_values", document([(MAX_COST, MAX_COST, MAX_COST, [MAX_WORKERS])]))
suite.add("13_long_run", "thousand_mixed_cases", LONG_RUN)
suite.add("14_extreme", "combined_maxima",
          document([(MAX_COST, MAX_COST, MAX_COST, [MAX_WORKERS] * MAX_MONTHS)]))
suite.add("15_envelope", "no_final_newline", "1 2 3 4 5 0", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "1\t 2\t3  4\t5\n0", raw=True)
suite.skip("16_recursion", "the month DP is a short iterative loop over at most 24 months, with no recursion at all")
suite.skip("17_memory", "at most 26 worker levels are kept per month, so the largest allocation is a few hundred bytes")
suite.skip("18_precision", "all costs are integers added in 64-bit arithmetic, with no division or rounding anywhere")
suite.skip("19_collision", "no hashing or associative lookup is used; the DP indexes sorted worker levels directly")
suite.add_many("20_heuristic_trap", [
    document([(1, 1, 100, [1, 0, 0, 0, 1])]),
    document([(1, 100, 1, [1, 0, 1])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
