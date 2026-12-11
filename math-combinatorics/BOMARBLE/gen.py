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

SAMPLE = "1\n2\n3\n0\n"
LIMIT = 1000


def marbles(count):
    return (3 * count + 2) * (count + 1) // 2


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        lines.append(str(marbles(value)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "5\n12\n22\n"
assert (marbles(1), marbles(2), marbles(3)) == (5, 12, 22)
assert (marbles(3) - marbles(2)) - (marbles(2) - marbles(1)) == (marbles(4) - marbles(3)) - (marbles(3) - marbles(2))


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(2000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BOMARBLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([4]),
    document([5]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([11]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(1000, 900, -1))),
    document([index * 10 for index in range(1, 101)]),
])
suite.add_many("05_adversarial", [
    document([LIMIT] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 201, 20):
        yield f"g{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_pentagons", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 0 \n",
    "1\r\n2\r\n0\r\n",
])
suite.add("12_numeric", "largest_count", document([1000, 999]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:1000]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 1000))
suite.add("15_envelope", "no_final_newline", "1\n0", raw=True)
suite.add("15_envelope", "tabs", "1\t2\t0\n")
suite.skip("11_state", "each value is an independent formula")
suite.skip("16_recursion", "the closed form has no recursion")
suite.skip("17_memory", "one 64-bit scalar is the whole state")
suite.skip("18_precision", "the product stays below a million and the division is exact")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the quadratic is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
