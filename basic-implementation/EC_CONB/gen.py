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

SAMPLE = "5\n10\n8\n3\n5\n2\n"
LIMIT = 10 ** 7


def transform(value):
    if value & 1:
        return value
    return int(bin(value)[:1:-1], 2) if value else 0


def oracle(text):
    tokens = text.split()
    return "\n".join(str(transform(int(tokens[index + 1])))
                     for index in range(int(tokens[0]))) + "\n"


assert oracle(SAMPLE) == "5\n1\n3\n5\n1\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(100000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([2 ** 23] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EC_CONB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([7]),
    document([2 ** 23]),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(24)]),
    document([2 ** power - 1 for power in range(1, 24)]),
    document([2 ** power + 1 for power in range(1, 24)]),
])
suite.add_many("05_adversarial", [
    document([LIMIT, LIMIT - 2, LIMIT - 1]),
    document([6, 12, 24, 48, 96]),
    document([10, 100, 1000, 10000, 100000]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 101, 10):
        yield f"g{start:03d}", document(list(range(start, start + 10)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "same_reversed", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 10 \n 8 \n",
    "2\r\n10\r\n8\r\n",
    "2\n10\n8",
])
suite.add_many("11_state", [
    document([10, 10, 10]),
    document([10, 8, 10]),
])
suite.add("12_numeric", "largest_values", document([LIMIT, LIMIT - 1, 9999999]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:50000]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 1000))
suite.add("15_envelope", "no_final_newline", "2\n10\n8", raw=True)
suite.add("15_envelope", "tabs", "2\n10\t8\n")
suite.skip("16_recursion", "the bit reversal is an iterative loop")
suite.skip("17_memory", "a single integer of state")
suite.skip("18_precision", "bit operations are exact")
suite.skip("19_collision", "no hashing is used, only bit shifts")
suite.skip("20_heuristic_trap", "the reversal is deterministic, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
