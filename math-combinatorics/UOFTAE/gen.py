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

MOD = 10 ** 9 + 7

SAMPLE = "2\n2 5\n1 4\n2 6\n3 5\n2 2\n2 9\n2 3\n"


def solve(scenarios):
    lines = []
    for total, bounds in scenarios:
        ways = [0] * (total + 1)
        ways[0] = 1
        for low, high in bounds:
            prefix = [0] * (total + 2)
            for value in range(total + 1):
                prefix[value + 1] = (prefix[value] + ways[value]) % MOD
            following = [0] * (total + 1)
            for value in range(total + 1):
                upper = value - low
                if upper < 0:
                    continue
                lower = value - high
                if lower < 0:
                    lower = 0
                following[value] = (prefix[upper + 1] - prefix[lower]) % MOD
            ways = following
        lines.append(str(ways[total]))
    return lines


def parse(text):
    tokens = text.split()
    position = 1
    scenarios = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        total = int(tokens[position + 1])
        position += 2
        bounds = []
        for _ in range(count):
            bounds.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        scenarios.append((total, bounds))
    return scenarios


def oracle(text):
    return "\n".join(solve(parse(text))) + "\n"


def brute(scenarios):
    lines = []
    for total, bounds in scenarios:
        count = 0
        choices = [range(low, high + 1) for low, high in bounds]
        for assignment in itertools.product(*choices):
            if sum(assignment) == total:
                count += 1
        lines.append(str(count % MOD))
    return lines


for trial in range(200):
    generator = random.Random(9100 + trial)
    scenarios = []
    for _ in range(generator.randint(1, 3)):
        total = generator.randint(1, 8)
        bounds = []
        for _ in range(generator.randint(1, 4)):
            low = generator.randint(1, 3)
            high = generator.randint(low, 4)
            bounds.append((low, high))
        scenarios.append((total, bounds))
    assert solve(scenarios) == brute(scenarios), scenarios


assert oracle(SAMPLE) == "3\n0\n"


def document(scenarios):
    text = f"{len(scenarios)}\n"
    for total, bounds in scenarios:
        text += f"{len(bounds)} {total}\n"
        for low, high in bounds:
            text += f"{low} {high}\n"
    return text


MAX_INPUT = document([(200, [(200, 200)] * 200) for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(200, [(1, 200)] * 10) for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("UOFTAE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [(1, 1)])]),
    document([(1, [(1, 2)])]),
    document([(2, [(2, 2)])]),
    document([(2, [(1, 1), (1, 1)])]),
])
suite.add_many("03_boundary", [
    document([(200, [(200, 200)] * 200)]),
    document([(1, [(1, 200)] * 200)]),
    document([(200, [(1, 200)])]),
])
suite.add_many("04_structured", [
    document([(5, [(1, 1)] * 5)]),
    document([(10, [(1, 4), (2, 5), (3, 6), (4, 7)])]),
    document([(20, [(1, 200), (200, 200), (1, 200), (200, 200)])]),
])
suite.add_many("05_adversarial", [
    document([(5, [(2, 2), (2, 2), (2, 2)])]),
    document([(10, [(1, 2), (1, 2)])]),
    document([(200, [(1, 200), (100, 100)])]),
])


def random_block(generator, count):
    scenarios = []
    for _ in range(count):
        bounds = []
        for _ in range(generator.randint(1, 6)):
            low = generator.randint(1, 10)
            high = generator.randint(low, 15)
            bounds.append((low, high))
        scenarios.append((generator.randint(1, 30), bounds))
    return document(scenarios)


suite.random_cases(random_block, seeds=32, per_seed=2)


def exhaustive_blocks():
    cases = []
    for total in range(1, 5):
        for low in range(1, 4):
            for high in range(low, 4):
                cases.append((total, [(low, high)]))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_wide_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2  5 \n 1  4 \n 2  6 \n 3  5 \n 2  2 \n 2  9 \n 2  3 \n",
    "1\r\n2 5\r\n1 4\r\n2 6\r\n",
    "1 \n2 5   \n1 4 \n2 6\t\n",
])
suite.add_many("11_state", [
    document([(5, [(1, 4), (2, 6)]), (5, [(1, 4), (2, 6)])]),
    document([(5, [(2, 6), (1, 4)]), (5, [(4, 4), (1, 1)])]),
])
suite.add_many("12_numeric", [
    document([(200, [(200, 200)])]),
    document([(200, [(1, 1)] * 200)]),
])
suite.add("13_long_run", "hundred_repeats",
          document([(50, [(1, 10), (5, 20), (2, 30)])] * 100))
suite.add("14_extreme", "combined_maxima", document(
    [(200, [(1, 100) if index % 2 == 0 else (100, 200) for index in range(200)])]))
suite.add("15_envelope", "no_final_newline", "1\n2 5\n1 4\n2 6", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t5\n1\t4\n2\t6\n")
suite.add("15_envelope", "leading_zeros", "01\n02 05\n01 04\n02 06\n")
suite.skip("16_recursion", "the DP is iterative and the solution never recurses")
suite.skip("17_memory", "the whole state is three arrays of at most 202 entries")
suite.add("18_precision", "modulo_wrap", document([(100, [(1, 100)] * 20)]))
suite.skip("19_collision", "no hashing or keyed containers appear anywhere")
suite.add("20_heuristic_trap", "greedy_gap", document([(5, [(1, 3), (1, 3)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
