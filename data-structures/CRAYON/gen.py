#!/usr/bin/env python3
import random
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "6\nD 1 3\nD 2 4\nQ 2 3\nD 2 4\nC 2\nQ 2 3\n"


def parse(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    operations = []
    for _ in range(count):
        command = tokens[position]
        position += 1
        if command == "C":
            operations.append(("C", int(tokens[position])))
            position += 1
        else:
            operations.append((command, int(tokens[position]), int(tokens[position + 1])))
            position += 2
    return operations


def brute(operations):
    segments = []
    answers = []
    for operation in operations:
        if operation[0] == "D":
            segments.append((operation[1], operation[2]))
        elif operation[0] == "C":
            segments[operation[1] - 1] = None
        else:
            left, right = operation[1], operation[2]
            answers.append(sum(1 for segment in segments if segment is not None
                               and segment[0] <= right and segment[1] >= left))
    return answers


def fast(operations):
    coordinates = sorted({value for operation in operations
                          if operation[0] != "C" for value in operation[1:3]})
    size = len(coordinates)
    left_tree = [0] * (size + 1)
    right_tree = [0] * (size + 1)

    def add(tree, position, delta):
        while position <= size:
            tree[position] += delta
            position += position & -position

    def prefix(tree, position):
        total = 0
        while position > 0:
            total += tree[position]
            position -= position & -position
        return total

    segments = []
    answers = []
    for operation in operations:
        if operation[0] == "D":
            segments.append((operation[1], operation[2]))
            add(left_tree, bisect_left(coordinates, operation[1]) + 1, 1)
            add(right_tree, bisect_left(coordinates, operation[2]) + 1, 1)
        elif operation[0] == "C":
            left, right = segments[operation[1] - 1]
            add(left_tree, bisect_left(coordinates, left) + 1, -1)
            add(right_tree, bisect_left(coordinates, right) + 1, -1)
        else:
            answers.append(prefix(left_tree, bisect_right(coordinates, operation[2])) -
                           prefix(right_tree, bisect_left(coordinates, operation[1])))
    return answers


def random_operations(generator, count, span):
    operations = []
    added = 0
    active = []
    for _ in range(count):
        choice = generator.random()
        if not active or choice < 0.45:
            left = generator.randint(1, span)
            right = generator.randint(left, span)
            operations.append(("D", left, right))
            added += 1
            active.append(added)
        elif choice < 0.65:
            which = active.pop(generator.randrange(len(active)))
            operations.append(("C", which))
        else:
            left = generator.randint(1, span)
            right = generator.randint(left, span)
            operations.append(("Q", left, right))
    return operations


for trial in range(300):
    generator = random.Random(6800 + trial)
    span = generator.choice([3, 8, 1000000000])
    operations = random_operations(generator, generator.randint(1, 40), span)
    assert brute(operations) == fast(operations), operations

for trial in range(40):
    generator = random.Random(90000 + trial)
    operations = random_operations(generator, 500, 1000000000)
    assert brute(operations) == fast(operations), trial


def oracle(text):
    operations = parse(text)
    answers = brute(operations) if len(operations) <= 2000 else fast(operations)
    return "".join(f"{answer}\n" for answer in answers)


assert oracle(SAMPLE) == "2\n2\n"


def document(operations):
    lines = [str(len(operations))]
    for operation in operations:
        if operation[0] == "C":
            lines.append(f"C {operation[1]}")
        else:
            lines.append(f"{operation[0]} {operation[1]} {operation[2]}")
    return "\n".join(lines) + "\n"


def mixed_operations(generator, count):
    operations = []
    added = 0
    active = []
    spans = [1000, 1000000, 1000000000]
    for _ in range(count):
        choice = generator.random()
        span = generator.choice(spans)
        if not active or choice < 0.45:
            left = generator.randint(1, span)
            right = generator.randint(left, span)
            operations.append(("D", left, right))
            added += 1
            active.append(added)
        elif choice < 0.70:
            which = active.pop(generator.randrange(len(active)))
            operations.append(("C", which))
        else:
            left = generator.randint(1, span)
            right = generator.randint(left, span)
            operations.append(("Q", left, right))
    return operations


generator = random.Random(20261215)
MAX_INPUT_OPS = mixed_operations(generator, 1000000)
MAX_INPUT = document(MAX_INPUT_OPS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_OPS = ([("D", 1, 1000000000) for _ in range(100000)] +
                  [("Q", 1, 1000000000) for _ in range(900000)])
MAX_OUTPUT = document(MAX_OUTPUT_OPS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CRAYON", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\nQ 1 1\n",
    "1\nD 1 1\n",
    "2\nD 1 1\nQ 1 1\n",
    "2\nD 1 1\nQ 2 2\n",
    "2\nD 1 1000000000\nQ 1000000000 1000000000\n",
])
suite.add_many("03_boundary", [
    "2\nD 1 1\nQ 1 1000000000\n",
    "2\nD 1000000000 1000000000\nQ 1 999999999\n",
    "2\nD 1000000000 1000000000\nQ 999999999 1000000000\n",
    "3\nD 1 1000000000\nQ 1 1\nQ 1000000000 1000000000\n",
])
suite.add_many("04_structured", [
    document([("D", 1, 10), ("D", 11, 20), ("D", 21, 30), ("Q", 5, 25)]),
    document([("D", 21, 30), ("D", 11, 20), ("D", 1, 10), ("Q", 5, 25)]),
    document([("D", 5, 5), ("D", 5, 5), ("D", 5, 5), ("D", 5, 5), ("D", 5, 5),
              ("Q", 5, 5), ("C", 3), ("Q", 5, 5)]),
    document([("D", 1, 2), ("D", 4, 5), ("D", 7, 8), ("Q", 2, 7)]),
])
suite.add_many("05_adversarial", [
    document([("D", 1 + index, 100 - index) for index in range(50)] + [("Q", 50, 50)]),
    document([("D", 1, 2), ("D", 3, 4), ("Q", 2, 3)]),
    document([("D", 1, 2), ("D", 4, 5), ("Q", 3, 3)]),
])
suite.add_many("10_format", [
    " 1 \n Q  1  2 \n",
    "2\r\nD 1 2\r\nQ 2 3\r\n",
    "2\nD 1 2\nQ 1\t2\n",
])
suite.add_many("11_state", [
    document([operation for index in range(1, 4) for operation in
              [("D", 1, 2), ("Q", 1, 2), ("C", index), ("Q", 1, 2)]]),
    document([("D", 1, 2), ("C", 1), ("D", 1, 2), ("C", 2), ("D", 2, 3), ("Q", 1, 3)]),
])
suite.add_many("12_numeric", [
    document([("D", 1, 1000000000), ("Q", 1000000000, 1000000000),
              ("D", 1000000000, 1000000000), ("Q", 1, 1)]),
    document([("D", 1000000000, 1000000000)] * 3 + [("Q", 1000000000, 1000000000)]),
])
suite.add_many("13_long_run", [
    document([operation for index in range(1, 100001) for operation in
              [("D", 1, 1000000000), ("Q", 1, 1000000000), ("C", index)]]),
])
suite.add_many("14_extreme", [
    document([("D", 1, 1000000000)] * 100000 +
             [("Q", 1, 1) if index % 2 else ("Q", 1000000000, 1000000000)
              for index in range(100000)]),
])
suite.add("15_envelope", "no_final_newline", "2\nD 1 2\nQ 1 2", raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", "2\nD 01 002\nQ 1 2\n", ""),
    ("tabs", "2\nD 1\t2\nQ\t1 2\n", ""),
    ("crlf", "2\r\nD 1 2\r\nQ 1 2\r\n", ""),
    ("trailing_spaces", "2\nD 1 2   \nQ 1 2 \n", ""),
])
suite.add("19_collision", "clustered_keys",
          document([("D", 7, 7)] * 1000 + [("Q", 7, 7), ("C", 500), ("Q", 7, 7), ("Q", 8, 8)]))

suite.random_cases(lambda rng, count: document(
    random_operations(rng, rng.randint(1, count * 5), rng.choice([5, 1000, 1000000000]))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [("D", left, right, queryLeft, queryRight)
             for left in range(1, 5) for right in range(left, 5)
             for queryLeft in range(1, 5) for queryRight in range(queryLeft, 5)]
    for index in range(0, len(cases), 10):
        chunk = cases[index:index + 10]
        operations = []
        for _, left, right, queryLeft, queryRight in chunk:
            operations.append(("D", left, right))
            operations.append(("Q", queryLeft, queryRight))
        yield f"g{index:03d}", document(operations)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_operations", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.skip("16_recursion", "the Fenwick loops are iterative, there is no recursion anywhere")
suite.skip("17_memory", "the working set is linear arrays already covered by the maximum input case")
suite.skip("18_precision", "all arithmetic is exact integer counting, there is no floating point")
suite.skip("20_heuristic_trap", "the intersection formula is exact, there is no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
