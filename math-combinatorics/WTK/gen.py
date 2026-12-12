#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n2\n1\n5\n"


@lru_cache(maxsize=None)
def survivor(girls):
    position = 0
    for size in range(2, girls + 1):
        position = (position + girls - size + 1) % size
    return position + 1


def simulate(girls):
    circle = list(range(1, girls + 1))
    index = 0
    step = 1
    while len(circle) > 1:
        index = (index + step - 1) % len(circle)
        circle.pop(index)
        step += 1
    return circle[0]


for trial in range(200):
    generator = random.Random(6800 + trial)
    girls = generator.randint(1, 60)
    assert survivor(girls) == simulate(girls), girls


def oracle(text):
    tokens = text.split()
    lines = []
    for position in range(1, int(tokens[0]) + 1):
        lines.append(str(survivor(int(tokens[position]))))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n1\n4\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{girls}\n" for girls in cases)


MAX_INPUT = document([100000] * 250)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([99999] * 250)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("WTK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 1]),
])
suite.add_many("03_boundary", [
    document([99999]),
    document([99998]),
    document([100000, 100000]),
    document([1, 2]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([50000] * 100),
    document([1, 100000] * 50),
])
suite.add_many("05_adversarial", [
    document(list(range(100000, 99750, -1))),
    document([100000, 1] * 30),
    document([99999, 100000] * 40),
])


def random_block(rng, count):
    return document([rng.randint(1, 100000) for _ in range(rng.randint(2, 60))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(range(1, 501))
    for start in range(0, len(cases), 50):
        yield f"g{start:03d}", document(cases[start:start + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "girls_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_digit_positions", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "2\r\n5\r\n2\r\n",
    "2\n\n5\n\n2\n",
])
suite.add_many("11_state", [
    document([5, 5, 5, 5]),
    document([100000, 1, 100000, 1]),
])
suite.add("12_numeric", "largest_girls", document([100000]))
suite.add("13_long_run", "repeated_midpoint", document([50000] * 250))
suite.add("14_extreme", "combined_maxima", document([100000] * 249 + [99999]))
suite.add("15_envelope", "no_final_newline", "2\n5\n2", raw=True)
suite.add("15_envelope", "tabs", "2\n5\t2\n")
suite.skip("16_recursion", "the elimination recurrence is a loop over sizes")
suite.skip("17_memory", "two integers are the whole state, no allocation")
suite.skip("18_precision", "positions are exact integers below 100001")
suite.skip("19_collision", "no hashing or keyed container is used anywhere")
suite.skip("20_heuristic_trap", "the survivor recurrence is exact, no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
