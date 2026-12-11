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

SAMPLE = "10\n20\n30\n40\n50\n60\n70\n80\n90\n100\n"


def parse(text):
    return [int(token) for token in text.split()]


def oracle(text):
    total = 0
    best = 0
    for value in parse(text):
        total += value
        if abs(total - 100) < abs(best - 100) or (
                abs(total - 100) == abs(best - 100) and total > best):
            best = total
    return f"{best}\n"


assert oracle(SAMPLE) == "100\n"

for trial in range(200):
    generator = random.Random(8100 + trial)
    values = [generator.randint(1, 100) for _ in range(10)]
    prefix = 0
    candidates = [0]
    for value in values:
        prefix += value
        candidates.append(prefix)
    expected = min(candidates, key=lambda total: (abs(total - 100), -total))
    text = "".join(f"{value}\n" for value in values)
    assert int(oracle(text)) == expected, values


def document(values):
    return "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, 100) for _ in range(10)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([99] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GLJIVE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1] * 10),
    document([100] * 10),
    document([1, 1, 1, 1, 1, 1, 1, 1, 1, 100]),
    document([50] + [1] * 9),
])
suite.add_many("03_boundary", [
    document([10] * 10),
    document([100, 1, 1, 1, 1, 1, 1, 1, 1, 1]),
    document([3] * 10),
])
suite.add_many("04_structured", [
    document(list(range(1, 11))),
    document(list(range(10, 0, -1))),
    document([9, 10, 11, 12, 13, 14, 15, 16, 17, 18]),
])
suite.add_many("05_adversarial", [
    document([49, 51] + [1] * 8),
    document([51, 49] + [1] * 8),
    document([98, 4] + [1] * 8),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100) for _ in range(10)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for first in (1, 2, 49, 50, 51, 98, 99, 100):
        for second in (1, 2, 49, 50, 51, 98, 99, 100):
            yield f"g{first}_{second}", document([first, second] + [2] * 8)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundreds", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10 \n 20 \n 30 \n 40 \n 50 \n 60 \n 70 \n 80 \n 90 \n 100 \n",
    "10\r\n20\r\n30\r\n40\r\n50\r\n60\r\n70\r\n80\r\n90\r\n100\r\n",
])
suite.add("12_numeric", "tie_at_boundary", document([97, 1, 4] + [1] * 7))
suite.add("13_long_run", "ten_max_values", document([98] * 10))
suite.add("14_extreme", "combined_maxima", document([100, 100, 1, 1, 1, 1, 1, 1, 1, 1]))
suite.add("15_envelope", "no_final_newline", document([10] * 9) + "10", raw=True)
suite.add("15_envelope", "tabs", "\t".join(["10"] * 10) + "\n")
suite.skip("11_state", "a single ten-number run with no repeated cases")
suite.skip("16_recursion", "a single accumulation loop")
suite.skip("17_memory", "one running sum is the whole state")
suite.skip("18_precision", "small integers summed exactly")
suite.skip("19_collision", "no hashing is used here at all")
suite.skip("20_heuristic_trap", "the prefix scan is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
