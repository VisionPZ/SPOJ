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

SAMPLE = "2\n5\n4 -10 4 4 4\n5\n1 2 3 4 5\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        cases.append([int(tokens[position + offset]) for offset in range(count)])
        position += count
    return cases


def oracle(text):
    lines = []
    for index, values in enumerate(parse(text), 1):
        running = 0
        lowest = 0
        for value in values:
            running += value
            lowest = min(lowest, running)
        lines.append(f"Scenario #{index}: {1 - lowest}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Scenario #1: 7\nScenario #2: 1\n"


def brute(values):
    energy = 1
    while True:
        current = energy
        alive = True
        for value in values:
            current += value
            if current <= 0:
                alive = False
                break
        if alive:
            return energy
        energy += 1


for trial in range(120):
    generator = random.Random(2000 + trial)
    values = [generator.randint(-5, 5) for _ in range(generator.randint(1, 8))]
    expected = brute(values)
    running = 0
    lowest = 0
    for value in values:
        running += value
        lowest = min(lowest, running)
    assert 1 - lowest == expected, (values, 1 - lowest, expected)


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(values)}\n" + " ".join(map(str, values)) + "\n" for values in cases)


generator = random.Random(20261210)
MAX_CASES = [[generator.randint(-10000000, 10000000) for _ in range(1000000)] for _ in range(2)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[-10000000] * 1000000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RPLC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[-1]]),
    document([[0]]),
    document([[1, -1]]),
    document([[-1, 1]]),
    document([[5, -5, 5]]),
    document([[-3, -2, -1]]),
])
suite.add_many("03_boundary", [
    document([[10000000] * 100]),
    document([[-10000000] * 100]),
    document([[10000000, -10000000] * 50]),
])
suite.add_many("04_structured", [
    document([list(range(-50, 51))]),
    document([list(range(51, -50, -1))]),
    document([[index - 100 for index in range(200)]]),
])
suite.add_many("05_adversarial", [
    document([[-1] * 10 + [100]]),
    document([[100] + [-1] * 10]),
    document([[-5, 10, -5, 10, -5]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(-1000, 1000) for _ in range(50)]]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1], [-1], [1, -1], [-1, 1], [2, -3, 1], [-2, 3, -1]):
        cases.append(values)
    for start in range(0, len(cases), 3):
        yield f"g{start:03d}", document(cases[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_negative", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 1  -1 \n",
    "1\r\n2\r\n1 -1\r\n",
])
suite.add("12_numeric", "extreme_values", document([[-10000000, 10000000, -10000000]]))
suite.add("13_long_run", "long_case", document([[-1000, 999] * 500000]))
suite.add("14_extreme", "combined_maxima", document([[10000000] * 1000000]))
suite.add("15_envelope", "no_final_newline", "1\n2\n1 -1", raw=True)
suite.add("15_envelope", "tabs", "1\n2\n1\t-1\n")
suite.skip("11_state", "each case is independent and no state is shared")
suite.skip("16_recursion", "a single prefix pass with no recursion")
suite.skip("17_memory", "one running sum and one minimum")
suite.skip("18_precision", "prefix sums of a million values of 10^7 fit 64 bits")
suite.skip("19_collision", "no hashing is used, only running sums")
suite.skip("20_heuristic_trap", "the minimum prefix is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
