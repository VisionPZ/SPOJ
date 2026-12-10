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

SAMPLE = "43\n1\n7\n19\n15\n-1\n"
LIMIT = 10 ** 9

beehive = set()
layer = 0
while 3 * layer * (layer + 1) + 1 <= LIMIT:
    beehive.add(3 * layer * (layer + 1) + 1)
    layer += 1


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == -1:
            break
        lines.append("Y" if value in beehive else "N")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "N\nY\nY\nY\nN\n"

for value in range(1, 2001):
    layer = 0
    found = False
    while 3 * layer * (layer + 1) + 1 <= value:
        found = found or 3 * layer * (layer + 1) + 1 == value
        layer += 1
    assert (value in beehive) == found


def document(values):
    return "".join(f"{value}\n" for value in values) + "-1\n"


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(2000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(sorted(beehive) * 3)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BEENUMS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([7, 19]),
    document([]),
])
suite.add_many("03_boundary", [
    document([5]),
    document([LIMIT]),
    document([max(beehive)]),
    document([min(beehive) + 2]),
])
suite.add_many("04_structured", [
    document(sorted(beehive)[:30]),
    document(sorted(beehive)[-30:]),
    document([3 * layer * (layer + 1) + 2 for layer in range(1, 30)]),
])
suite.add_many("05_adversarial", [
    document([value + delta for value in sorted(beehive)[1:31] for delta in (-1, 1)]),
    document([LIMIT - delta for delta in range(10)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 501, 20):
        yield f"g{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_beehives", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 7 \n -1 \n",
    "1\r\n7\r\n-1\r\n",
    "1\n7\n-1",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "largest_values", document([LIMIT, LIMIT - 1, max(beehive)]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:1000]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 1000))
suite.add("15_envelope", "no_final_newline", "43\n1\n-1", raw=True)
suite.add("15_envelope", "tabs", "1\t7\t-1\n")
suite.skip("16_recursion", "a closed-form check with no recursion")
suite.skip("17_memory", "a few 64-bit scalars")
suite.skip("18_precision", "the integer square root is corrected exactly; 12_numeric covers the edge")
suite.skip("19_collision", "a set of exact integers, never a hash of the value")
suite.skip("20_heuristic_trap", "membership in the hexagonal sequence is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
