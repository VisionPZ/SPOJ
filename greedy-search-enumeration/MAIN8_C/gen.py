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

SAMPLE = "2\n3 2\n3 1 4\n4 1\n3 2 3 9\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        boxes, students = int(tokens[position]), int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(boxes)]
        position += boxes
        cases.append((values, students))
    return cases


def linear(values, students):
    best = 0
    for candidate in range(1, max(values) + 1):
        if sum(value // candidate for value in values) >= students:
            best = candidate
    return best


def bisection(values, students):
    low, high = 0, max(values)
    while low < high:
        middle = (low + high + 1) // 2
        if sum(value // middle for value in values) >= students:
            low = middle
        else:
            high = middle - 1
    return low


def oracle(text):
    lines = []
    for values, students in parse(text):
        lines.append(str(linear(values, students) if max(values) <= 100000
                         else bisection(values, students)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n9\n"

for trial in range(150):
    generator = random.Random(5100 + trial)
    values = [generator.randint(1, 50) for _ in range(generator.randint(1, 8))]
    students = generator.randint(1, sum(values) + 5)
    assert linear(values, students) == bisection(values, students), (values, students)


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(values)} {students}\n" + " ".join(map(str, values)) + "\n"
        for values, students in cases)


generator = random.Random(20261210)
MAX_CASES = [([generator.randint(1, 10 ** 9) for _ in range(50000)],
              generator.randint(1, 10 ** 9)) for _ in range(2)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([999999999] * 50000, 1)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAIN8_C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], 1)]),
    document([([1], 2)]),
    document([([5], 3)]),
    document([([2, 3], 4)]),
])
suite.add_many("03_boundary", [
    document([([10 ** 9], 1)]),
    document([([10 ** 9] * 50000, 1)]),
    document([([1], 10 ** 9)]),
])
suite.add_many("04_structured", [
    document([([index + 1 for index in range(100)], 100)]),
    document([([100 - index for index in range(100)], 50)]),
    document([([2] * 100, 100)]),
])
suite.add_many("05_adversarial", [
    document([([10 ** 9, 1, 1], 2)]),
    document([([1, 1, 10 ** 9], 2)]),
    document([([5, 5, 5], 15)]),
])


def random_block(rng, count):
    values = [rng.randint(1, 1000) for _ in range(rng.randint(1, 30))]
    return document([(values, rng.randint(1, sum(values)))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1], [2], [1, 2], [3, 3], [1, 5]):
        for students in (1, 2, 3):
            cases.append((values, students))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "one_large_box", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  1 \n 5  4 \n",
    "1\r\n2 1\r\n5 4\r\n",
])
suite.add_many("11_state", [
    document([([5], 1), ([5], 1)]),
    document([([5], 1), ([9], 2)]),
])
suite.add("12_numeric", "maximum_value", document([([10 ** 9], 1), ([10 ** 9], 2)]))
suite.add("13_long_run", "many_boxes", document([(list(range(1, 50001)), 50000)]))
suite.add("14_extreme", "combined_maxima", document([([10 ** 9] * 50000, 50000)]))
suite.add("15_envelope", "no_final_newline", "1\n3 2\n3 1 4", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t2\n3\t1\t4\n")
suite.skip("16_recursion", "bisection is an iterative loop")
suite.skip("17_memory", "an array of fifty thousand box counts")
suite.skip("18_precision", "the total pieces stay below 10^18 in 64 bits")
suite.skip("19_collision", "boxes are scanned linearly, never hashed")
suite.skip("20_heuristic_trap", "the monotone bisection is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
