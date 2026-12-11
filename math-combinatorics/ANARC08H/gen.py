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

SAMPLE = "5 3\n7 4\n0 0\n"


def survivor(people, step):
    result = 0
    for count in range(2, people + 1):
        result = (result + step) % count
    return result + 1


def simulate(people, step):
    circle = list(range(1, people + 1))
    position = 0
    while len(circle) > 1:
        position = (position + step - 1) % len(circle)
        circle.pop(position)
    return circle[0]


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(0, len(tokens), 2):
        people, step = int(tokens[index]), int(tokens[index + 1])
        if people == 0 and step == 0:
            break
        lines.append(f"{people} {step} {survivor(people, step)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "5 3 4\n7 4 2\n"

for people in range(1, 60):
    for step in (1, 2, 3, 7, 13):
        assert survivor(people, step) == simulate(people, step), (people, step)


def document(pairs):
    return "".join(f"{a} {b}\n" for a, b in pairs) + "0 0\n"


generator = random.Random(20261210)
MAX_PAIRS = [(generator.randint(1, 999999), generator.randint(1, 999999)) for _ in range(200)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(999999, 1)] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC08H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(2, 1)]),
    document([(2, 2)]),
    document([(5, 3)]),
])
suite.add_many("03_boundary", [
    document([(999999, 999999)]),
    document([(1, 999999)]),
    document([(999999, 1)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1, 51)]),
    document([(index, 2) for index in range(1, 51)]),
    document([(index, 3) for index in range(1, 51)]),
])
suite.add_many("05_adversarial", [
    document([(100, 1), (100, 99)]),
    document([(999, 997)]),
    document([(1000, 999)]),
])


def random_block(rng, count):
    return document([(rng.randint(1, 2000), rng.randint(1, 2000)) for _ in range(4)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(people, step) for people in range(1, 6) for step in range(1, 6)]
    for start in range(0, len(pairs), 6):
        yield f"g{start:03d}", document(pairs[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_hundred_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "large_counts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5  3 \n 7  4 \n 0 0 \n",
    "5 3\r\n7 4\r\n0 0\r\n",
])
suite.add_many("11_state", [
    document([(5, 3), (5, 3)]),
    document([(5, 3), (7, 4), (5, 3)]),
])
suite.add("12_numeric", "largest_values", document([(999999, 999999), (999999, 2)]))
suite.add("13_long_run", "many_people", document([(500000, 123456)]))
suite.add("14_extreme", "combined_maxima", document([(999999, 999999), (999998, 999998)]))
suite.add("15_envelope", "no_final_newline", "5 3\n0 0", raw=True)
suite.add("15_envelope", "tabs", "5\t3\n0 0\n")
suite.skip("16_recursion", "the Josephus recurrence is a loop")
suite.skip("17_memory", "one integer of state")
suite.skip("18_precision", "positions stay below a million")
suite.skip("19_collision", "no hashing is used anywhere in this recurrence")
suite.skip("20_heuristic_trap", "the recurrence is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
