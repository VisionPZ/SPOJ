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

SAMPLE = "5 12\n2 1 3 4 5\n"
BUDGET = 2 ** 31 - 1


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    budget = int(tokens[1])
    values = [int(tokens[index + 2]) for index in range(count)]
    return values, budget


def oracle(text):
    values, budget = parse(text)
    prefix = [0]
    for value in values:
        prefix.append(prefix[-1] + value)
    best = 0
    for right in range(1, len(prefix)):
        position = bisect.bisect_left(prefix, prefix[right] - budget)
        best = max(best, prefix[right] - prefix[position])
    return f"{best}\n"


assert oracle(SAMPLE) == "12\n"

for trial in range(100):
    generator = random.Random(800 + trial)
    count = generator.randint(1, 15)
    values = [generator.randint(0, 5) for _ in range(count)]
    budget = generator.randint(1, 20)
    naive = 0
    for start in range(count):
        total = 0
        for end in range(start, count):
            total += values[end]
            if total <= budget:
                naive = max(naive, total)
    text = f"{count} {budget}\n" + " ".join(map(str, values)) + "\n"
    assert int(oracle(text)) == naive, (values, budget)


def document(values, budget):
    return f"{len(values)} {budget}\n" + " ".join(str(value) for value in values) + "\n"


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(0, 10 ** 6 - 1) for _ in range(300000)]
MAX_INPUT = document(MAX_VALUES, BUDGET)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([10 ** 6 - 1] * 299999, BUDGET)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HOTELS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5], 5),
    document([5], 4),
    document([0], 1),
    document([1, 2], 3),
])
suite.add_many("03_boundary", [
    document([10 ** 6 - 1] * 300000, BUDGET),
    document([0] * 100, 1),
    document([10 ** 6 - 1], 10 ** 6 - 1),
    document([1] * 100, BUDGET),
])
suite.add_many("04_structured", [
    document(list(range(1, 101)), 100),
    document(list(range(100, 0, -1)), 100),
    document([1] * 100, 50),
    document([2] * 100, 51),
])
suite.add_many("05_adversarial", [
    document([10] * 100, 9),
    document([1] * 50 + [10 ** 6 - 1] + [1] * 50, 10 ** 6),
    document(list(range(100)), 2500),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 10 ** 6 - 1) for _ in range(20)], rng.randint(1, BUDGET)),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1, 2, 3], [0, 1, 2], [3, 2, 1]):
        for budget in (1, 2, 4):
            cases.append(document(values, budget))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", "".join(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "large_best", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  5 \n 1 2 \n",
    "2 5\r\n1 2\r\n",
    "2 5\n1 2",
])
suite.add_many("11_state", [
    document([1, 2, 3], 4),
    document([1, 2, 3], 4) + document([5, 6], 10),
    document([5, 6], 10) + document([1, 2, 3], 4),
])
suite.add("12_numeric", "budget_edge", document([2 ** 31 - 2, 1], BUDGET))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:150000], 10 ** 9))
suite.add("14_extreme", "combined_maxima", document(MAX_VALUES, 10 ** 6))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "3\t5\n1\t2\t3\n")
suite.skip("16_recursion", "the sliding window is iterative with no recursion")
suite.skip("17_memory", "an array of hotel values and two sums")
suite.skip("18_precision", "sums fit in 64 bits, well above the 32-bit budget")
suite.skip("19_collision", "no hashing is used, only prefix indices")
suite.skip("20_heuristic_trap", "the two-pointer window is exact for nonnegative values")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
