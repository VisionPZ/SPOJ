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

SAMPLE = "1\n11 8 2 102\n"


def total_boxes(initial, per_box, rounds, empty):
    filled = (empty - initial) // (per_box - 1)
    return initial + per_box * filled


def simulate(initial, per_box, rounds, selections):
    boxes = [initial]
    for selected in selections:
        boxes.append(per_box * selected)
    empty = boxes[0] - selections[0]
    for index in range(1, len(selections)):
        empty += boxes[index] - selections[index]
    empty += boxes[-1]
    return empty, sum(boxes)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        initial, per_box, rounds, empty = (int(tokens[1 + 4 * index + offset])
                                           for offset in range(4))
        lines.append(str(total_boxes(initial, per_box, rounds, empty)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "115\n"

for trial in range(150):
    generator = random.Random(3900 + trial)
    initial = generator.randint(2, 30)
    per_box = generator.randint(2, 6)
    rounds = generator.randint(2, 4)
    boxes = initial
    selections = []
    for _ in range(rounds):
        selected = generator.randint(0, boxes)
        selections.append(selected)
        boxes = per_box * selected
    empty, total = simulate(initial, per_box, rounds, selections)
    if empty <= initial or (empty - initial) % (per_box - 1):
        continue
    assert total_boxes(initial, per_box, rounds, empty) == total, (initial, per_box, rounds, empty, total)


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{a} {b} {c} {d}\n" for a, b, c, d in cases)


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(2000):
    initial = generator.randint(2, 500)
    per_box = generator.randint(2, 500)
    rounds = generator.randint(2, 500)
    filled = generator.randint(0, 1000)
    empty = initial + (per_box - 1) * filled
    MAX_CASES.append((initial, per_box, rounds, empty))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(999999, 999999, 999999, 999999)] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EBOXES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2, 2, 2)]),
    document([(2, 2, 2, 4)]),
    document([(3, 2, 2, 5)]),
    document([(5, 3, 2, 9)]),
])
suite.add_many("03_boundary", [
    document([(999999, 999999, 999999, 999999)]),
    document([(2, 999999, 2, 1000000)]),
    document([(1000000, 2, 2, 1000000)]),
])
suite.add_many("04_structured", [
    document([(initial, 2, 2, initial + 2) for initial in range(2, 22)]),
    document([(10, per_box, 2, 10 + per_box - 1) for per_box in range(2, 22)]),
    document([(100, 10, rounds, 100 + 9) for rounds in range(2, 22)]),
])
suite.add_many("05_adversarial", [
    document([(2, 2, 2, 2), (2, 2, 2, 3)]),
    document([(999999, 999998, 2, 999999)]),
])

suite.random_cases(lambda rng, count: document([
    (rng.randint(2, 500), rng.randint(2, 500), rng.randint(2, 500),
     rng.randint(2, 500) + (rng.randint(2, 500) - 1) * rng.randint(0, 500))
    for _ in range(3)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for initial in (2, 3, 5):
        for per_box in (2, 3, 5):
            for filled in (0, 1, 2):
                cases.append((initial, per_box, 2, initial + (per_box - 1) * filled))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "large_values", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 11  8  2  102 \n",
    "1\r\n11 8 2 102\r\n",
])
suite.add("12_numeric", "extreme_values", document([(999999, 999999, 999999, 1999997)]))
suite.add("13_long_run", "many_cases", document(MAX_CASES[:1000]))
suite.add("14_extreme", "combined_maxima", document([(999999, 2, 999999, 1000000)] * 500))
suite.add("15_envelope", "no_final_newline", "1\n11 8 2 102", raw=True)
suite.add("15_envelope", "tabs", "1\n11\t8\t2\t102\n")
suite.skip("11_state", "each case is a single arithmetic expression")
suite.skip("16_recursion", "closed form with no recursion")
suite.skip("17_memory", "four 64-bit scalars are the whole state")
suite.skip("18_precision", "the division is exact by construction and fits 64 bits")
suite.skip("19_collision", "no hashing is used, only arithmetic")
suite.skip("20_heuristic_trap", "the telescoping count is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
