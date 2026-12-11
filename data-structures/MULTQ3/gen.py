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

SAMPLE = "4 7\n1 0 3\n0 1 2\n0 1 3\n1 0 0\n0 0 3\n1 3 3\n1 0 3\n"


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    operations = [(int(tokens[index]), int(tokens[index + 1]), int(tokens[index + 2]))
                  for index in range(2, 2 + 3 * int(tokens[1]), 3)]
    return count, operations


def naive(count, operations):
    values = [0] * count
    answers = []
    for operation, left, right in operations:
        if operation == 0:
            for position in range(left, right + 1):
                values[position] += 1
        else:
            answers.append(str(sum(1 for position in range(left, right + 1)
                                   if values[position] % 3 == 0)))
    return answers


def tree_solve(count, operations):
    size = 4 * count + 4
    zeros = [0] * size
    ones = [0] * size
    twos = [0] * size
    lazy = [0] * size

    def build(node, left, right):
        zeros[node] = right - left + 1
        if left == right:
            return
        middle = (left + right) // 2
        build(node * 2, left, middle)
        build(node * 2 + 1, middle + 1, right)

    def apply(node):
        zeros[node], ones[node], twos[node] = twos[node], zeros[node], ones[node]
        lazy[node] = (lazy[node] + 1) % 3

    def push(node):
        for _ in range(lazy[node]):
            apply(node * 2)
            apply(node * 2 + 1)
        lazy[node] = 0

    def update(node, left, right, start, end):
        if end < left or right < start:
            return
        if start <= left and right <= end:
            apply(node)
            return
        push(node)
        middle = (left + right) // 2
        update(node * 2, left, middle, start, end)
        update(node * 2 + 1, middle + 1, right, start, end)
        zeros[node] = zeros[node * 2] + zeros[node * 2 + 1]
        ones[node] = ones[node * 2] + ones[node * 2 + 1]
        twos[node] = twos[node * 2] + twos[node * 2 + 1]

    def query(node, left, right, start, end):
        if end < left or right < start:
            return 0
        if start <= left and right <= end:
            return zeros[node]
        push(node)
        middle = (left + right) // 2
        return (query(node * 2, left, middle, start, end)
                + query(node * 2 + 1, middle + 1, right, start, end))

    build(1, 0, count - 1)
    answers = []
    for operation, start, end in operations:
        if operation == 0:
            update(1, 0, count - 1, start, end)
        else:
            answers.append(str(query(1, 0, count - 1, start, end)))
    return answers


def oracle(text):
    count, operations = parse(text)
    answers = (naive(count, operations) if count * len(operations) <= 20000
               else tree_solve(count, operations))
    return "\n".join(answers) + "\n" if answers else ""


assert oracle(SAMPLE) == "4\n1\n0\n2\n"

for trial in range(100):
    generator = random.Random(3700 + trial)
    count = generator.randint(1, 30)
    operations = []
    for _ in range(generator.randint(1, 30)):
        left = generator.randrange(count)
        right = generator.randrange(left, count)
        operations.append((generator.randint(0, 1), left, right))
    assert tree_solve(count, operations) == naive(count, operations)


def document(count, operations):
    return (f"{count} {len(operations)}\n"
            + "".join(f"{operation} {left} {right}\n" for operation, left, right in operations))


def random_case(generator, limit, operation_limit):
    count = generator.randint(1, limit)
    operations = []
    for _ in range(generator.randint(1, operation_limit)):
        left = generator.randrange(count)
        right = generator.randrange(left, count)
        operations.append((generator.randint(0, 1), left, right))
    return count, operations


generator = random.Random(20261210)
MAX_CASE = random_case(generator, 100000, 20000)
MAX_INPUT = document(*MAX_CASE)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(100000, [(1, 0, 99999)] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MULTQ3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [(1, 0, 0)]),
    document(1, [(0, 0, 0), (1, 0, 0)]),
    document(2, [(0, 0, 1), (1, 0, 1)]),
    document(3, [(0, 0, 2), (0, 0, 2), (1, 0, 2)]),
    document(4, [(0, 1, 3), (1, 0, 3)]),
    document(5, [(0, 0, 4), (1, 0, 4)]),
    document(6, [(0, 2, 5), (0, 2, 5), (0, 2, 5), (1, 0, 5)]),
])
suite.add_many("03_boundary", [
    document(100000, [(0, 0, 99999), (1, 0, 99999)]),
    document(1, [(0, 0, 0)] * 10 + [(1, 0, 0)]),
    document(100000, [(0, index, index) for index in range(100)]),
])
suite.add_many("04_structured", [
    document(10, [(0, 1, 8), (1, 1, 8), (0, 1, 8), (1, 1, 8)]),
    document(10, [(0, 0, 9)] * 3 + [(1, 0, 9)]),
    document(10, [(0, index, index) for index in range(10)] + [(1, 0, 9)]),
])
suite.add_many("05_adversarial", [
    document(5, [(0, 0, 4)] * 300 + [(1, 0, 4)]),
    document(5, [(1, 0, 4)] * 100),
    document(5, [(0, 2, 2), (1, 0, 4), (0, 0, 4), (1, 2, 2)]),
])

suite.random_cases(lambda rng, count: document(*random_case(rng, 40, 30)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in (1, 2, 3):
        for left in range(count):
            for right in range(left, count):
                cases.append(document(count, [(0, left, right), (1, left, right)]))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", "".join(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_case", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  7 \n 1 0 3 \n 0 1 2 \n 0 1 3 \n 1 0 0 \n 0 0 3 \n 1 3 3 \n 1 0 3 \n",
    "4 7\r\n1 0 3\r\n0 1 2\r\n0 1 3\r\n1 0 0\r\n0 0 3\r\n1 3 3\r\n1 0 3\r\n",
])
suite.add("12_numeric", "full_range", document(100000, [(0, 0, 99999)] * 100 + [(1, 0, 99999)]))
suite.add("13_long_run", "many_updates", document(100000, [(0, 0, 99999)] * 10000))
suite.add("14_extreme", "combined_maxima",
          document(100000, [(0, 50000, 99999), (1, 0, 99999)] * 1000))
suite.add("15_envelope", "no_final_newline", "3 2\n0 0 2\n1 0 2", raw=True)
suite.add("15_envelope", "tabs", "3\t2\n0\t0\t2\n1\t0\t2\n")
suite.skip("11_state", "each run is one test case with freshly allocated arrays")
suite.skip("16_recursion", "segment tree recursion depth is bounded by log2 n")
suite.skip("17_memory", "four arrays of four hundred thousand integers")
suite.skip("18_precision", "residue counts are exact integers")
suite.skip("19_collision", "the tree is indexed by position, never hashed")
suite.skip("20_heuristic_trap", "the lazy segment tree is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
