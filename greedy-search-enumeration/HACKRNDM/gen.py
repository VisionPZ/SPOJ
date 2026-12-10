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

SAMPLE = "5 2\n1 5 3 4 2\n"


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    target = int(tokens[1])
    values = [int(tokens[index + 2]) for index in range(count)]
    return values, target


def oracle(text):
    values, target = parse(text)
    present = set(values)
    pairs = sum(1 for value in values if value + target in present)
    return f"{pairs}\n"


assert oracle(SAMPLE) == "3\n"

for trial in range(100):
    generator = random.Random(1500 + trial)
    count = generator.randint(1, 12)
    values = generator.sample(range(-20, 21), count)
    target = generator.randint(1, 10)
    naive = sum(1 for first in range(count) for second in range(first + 1, count)
                if abs(values[first] - values[second]) == target)
    text = f"{count} {target}\n" + " ".join(map(str, values)) + "\n"
    assert int(oracle(text)) == naive, (values, target)


def document(values, target):
    return f"{len(values)} {target}\n" + " ".join(map(str, values)) + "\n"


generator = random.Random(20261210)
MAX_VALUES = generator.sample(range(-1000000000, 1000000001), 100000)
MAX_INPUT = document(MAX_VALUES, 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(list(range(100000)), 1)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HACKRNDM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5], 1),
    document([1, 2], 1),
    document([1, 2, 3], 1),
    document([1, 2, 3], 2),
    document([1, 2, 3, 4], 1),
])
suite.add_many("03_boundary", [
    document(list(range(100)), 1),
    document(list(range(100)), 99),
    document([-1000000000, 1000000000], 2000000000),
    document([0], 1),
])
suite.add_many("04_structured", [
    document(list(range(0, 200, 2)), 2),
    document(list(range(0, 200, 2)), 1),
    document(list(range(200)), 100),
])
suite.add_many("05_adversarial", [
    document([index * 1000 for index in range(100)], 1),
    document([-index for index in range(100)], 1),
    document([index for index in range(100)], 50),
])

suite.random_cases(lambda rng, count: document(
    rng.sample(range(-1000, 1001), 20), rng.randint(1, 50)),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1, 2, 3], [1, 3, 5], [-1, 0, 1], [0, 2, 4]):
        for target in (1, 2, 3):
            cases.append(document(values, target))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", "".join(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "consecutive", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  1 \n 5 6 \n",
    "2 1\r\n5 6\r\n",
    "2 1\n5 6",
])
suite.skip("11_state", "the input is a single case per run, so there is no state to leak")
suite.add("12_numeric", "extreme_values",
          document([-1000000000, -999999999, 999999999, 1000000000], 1))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:50000], 1000))
suite.add("14_extreme", "combined_maxima", document(MAX_VALUES, 1000000000))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "3\t1\n1\t2\t3\n")
suite.skip("16_recursion", "sorting and two pointers are iterative")
suite.skip("17_memory", "one array of a hundred thousand integers")
suite.skip("18_precision", "differences are compared in 64 bits")
suite.skip("19_collision", "the oracle set is exact and the solution never hashes")
suite.skip("20_heuristic_trap", "the two-pointer scan is exact for sorted distinct values")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
