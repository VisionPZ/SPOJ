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

SAMPLE = "4 5\n0 1 2\n0 2 4\n1 2 3\n0 2 4\n1 1 4\n"


def parse(text):
    tokens = text.split()
    position = 2
    operations = []
    for _ in range(int(tokens[1])):
        operations.append((int(tokens[position]), int(tokens[position + 1]),
                           int(tokens[position + 2])))
        position += 3
    return int(tokens[0]), operations


def simulate(light_count, operations):
    lights = [0] * (light_count + 1)
    answers = []
    for operation, left, right in operations:
        if operation == 0:
            for position in range(left, right + 1):
                lights[position] ^= 1
        else:
            answers.append(str(sum(lights[left:right + 1])))
    return answers


def oracle(text):
    light_count, operations = parse(text)
    answers = simulate(light_count, operations)
    return "\n".join(answers) + "\n" if answers else ""


assert oracle(SAMPLE) == "1\n2\n"


def segment_tree_answers(light_count, operations):
    tree = [0] * (4 * light_count + 4)
    lazy = [0] * (4 * light_count + 4)
    answers = []

    def apply(node, left, right):
        tree[node] = (right - left + 1) - tree[node]
        lazy[node] ^= 1

    def push(node, left, right):
        if not lazy[node] or left == right:
            return
        middle = (left + right) // 2
        apply(node * 2, left, middle)
        apply(node * 2 + 1, middle + 1, right)
        lazy[node] = 0

    def update(node, left, right, start, end):
        if end < left or right < start:
            return
        if start <= left and right <= end:
            apply(node, left, right)
            return
        push(node, left, right)
        middle = (left + right) // 2
        update(node * 2, left, middle, start, end)
        update(node * 2 + 1, middle + 1, right, start, end)
        tree[node] = tree[node * 2] + tree[node * 2 + 1]

    def query(node, left, right, start, end):
        if end < left or right < start:
            return 0
        if start <= left and right <= end:
            return tree[node]
        push(node, left, right)
        middle = (left + right) // 2
        return (query(node * 2, left, middle, start, end)
                + query(node * 2 + 1, middle + 1, right, start, end))

    for operation, start, end in operations:
        if operation == 0:
            update(1, 1, light_count, start, end)
        else:
            answers.append(str(query(1, 1, light_count, start, end)))
    return answers


for trial in range(100):
    generator = random.Random(4400 + trial)
    light_count = generator.randint(2, 20)
    operations = []
    for _ in range(generator.randint(1, 25)):
        left = generator.randint(1, light_count)
        right = generator.randint(left, light_count)
        operations.append((generator.randint(0, 1), left, right))
    assert segment_tree_answers(light_count, operations) == simulate(light_count, operations)


def document(light_count, operations):
    return (f"{light_count} {len(operations)}\n"
            + "".join(f"{operation} {left} {right}\n" for operation, left, right in operations))


def random_case(generator, limit):
    light_count = generator.randint(2, limit)
    operations = []
    for _ in range(generator.randint(1, limit)):
        left = generator.randint(1, light_count)
        right = generator.randint(left, light_count)
        operations.append((generator.randint(0, 1), left, right))
    return light_count, operations


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 100000)]
MAX_INPUT = document(*MAX_CASES[0])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(100000, [(1, 1, 100000)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LITE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, [(0, 1, 1)]),
    document(2, [(1, 1, 1)]),
    document(2, [(0, 1, 2), (1, 1, 2)]),
    document(3, [(0, 1, 2), (0, 2, 3), (1, 1, 3)]),
])
suite.add_many("03_boundary", [
    document(100000, [(0, 1, 100000), (1, 1, 100000)]),
    document(2, [(0, 1, 1), (0, 1, 1), (1, 1, 1)]),
    document(100000, [(0, index, index) for index in range(1, 101)]),
])
suite.add_many("04_structured", [
    document(10, [(0, 1, 10), (1, 1, 10), (0, 5, 5), (1, 1, 10)]),
    document(10, [(0, 1, 5), (0, 6, 10), (1, 1, 10)]),
    document(10, [(0, index, index) for index in range(1, 11)]),
])
suite.add_many("05_adversarial", [
    document(5, [(0, 1, 5)] * 100),
    document(5, [(1, 1, 5)] * 100),
    document(5, [(0, 3, 3), (1, 1, 5), (0, 1, 5), (1, 3, 3)]),
])

suite.random_cases(lambda rng, count: document(*random_case(rng, 40)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for light_count in (2, 3, 4):
        for operation in (0, 1):
            for left in range(1, light_count + 1):
                for right in range(left, light_count + 1):
                    cases.append(document(light_count, [(operation, left, right)]))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", "".join(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  5 \n 0 1 2 \n 0 2 4 \n 1 2 3 \n 0 2 4 \n 1 1 4 \n",
    "4 5\r\n0 1 2\r\n0 2 4\r\n1 2 3\r\n0 2 4\r\n1 1 4\r\n",
])
suite.add("12_numeric", "full_range", document(100000, [(0, 1, 100000)] * 1000 + [(1, 1, 100000)]))
suite.add("13_long_run", "many_operations", document(100000, [(0, 1, 100000)] * 50000))
suite.add("14_extreme", "combined_maxima", document(100000, [(0, 1, 100000)] * 100000))
suite.add("15_envelope", "no_final_newline", "2 2\n0 1 2\n1 1 2", raw=True)
suite.add("15_envelope", "tabs", "2\t2\n0\t1\t2\n1\t1\t2\n")
suite.skip("11_state", "each run is one test case with freshly allocated trees")
suite.skip("16_recursion", "the segment tree recursion is bounded by log2 n")
suite.skip("17_memory", "four hundred thousand integers for the tree and lazy flags")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "the tree is indexed by position, never hashed")
suite.skip("20_heuristic_trap", "the lazy segment tree is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
