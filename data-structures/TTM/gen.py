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

SAMPLE_ONE = """10 5
1 2 3 4 5 6 7 8 9 10
Q 4 4
Q 1 10
Q 2 4
C 3 6 3
Q 2 4
"""

SAMPLE_TWO = """2 4
0 0
C 1 1 1
C 2 2 -1
Q 1 2
H 1 2 1
"""


def document(values, operations):
    lines = [f"{len(values)} {len(operations)}", " ".join(map(str, values))]
    for operation in operations:
        lines.append(" ".join(map(str, operation)))
    return "\n".join(lines) + "\n"


def brute(text):
    tokens = text.split()
    position = 0
    element_count = int(tokens[position])
    position += 1
    operation_count = int(tokens[position])
    position += 1
    values = [int(tokens[position + index]) for index in range(element_count)]
    position += element_count
    versions = [list(values)]
    current = 0
    answers = []
    for _ in range(operation_count):
        kind = tokens[position]
        position += 1
        if kind == "C":
            left = int(tokens[position])
            right = int(tokens[position + 1])
            value = int(tokens[position + 2])
            position += 3
            updated = list(versions[current])
            for index in range(left - 1, right):
                updated[index] += value
            del versions[current + 1:]
            versions.append(updated)
            current += 1
        elif kind == "Q":
            left = int(tokens[position])
            right = int(tokens[position + 1])
            position += 2
            answers.append(sum(versions[current][left - 1:right]))
        elif kind == "H":
            left = int(tokens[position])
            right = int(tokens[position + 1])
            moment = int(tokens[position + 2])
            position += 3
            answers.append(sum(versions[moment][left - 1:right]))
        else:
            current = int(tokens[position])
            position += 1
            del versions[current + 1:]
    return "".join(f"{answer}\n" for answer in answers)


def oracle(text):
    tokens = text.split()
    position = 0
    element_count = int(tokens[position])
    position += 1
    operation_count = int(tokens[position])
    position += 1
    initial = [int(tokens[position + index]) for index in range(element_count)]
    position += element_count

    delta_left = [0]
    delta_right = [0]
    delta_value = [0]
    children = [[]]
    queries = [[]]
    time_node = [0] * (operation_count + 1)
    current = 0
    time = 0
    answers = []
    for _ in range(operation_count):
        kind = tokens[position]
        position += 1
        if kind == "C":
            left = int(tokens[position])
            right = int(tokens[position + 1])
            value = int(tokens[position + 2])
            position += 3
            node = len(delta_left)
            delta_left.append(left)
            delta_right.append(right)
            delta_value.append(value)
            children.append([])
            queries.append([])
            children[current].append(node)
            time += 1
            time_node[time] = node
            current = node
        elif kind == "Q":
            left = int(tokens[position])
            right = int(tokens[position + 1])
            position += 2
            queries[current].append((left, right, len(answers)))
            answers.append(0)
        elif kind == "H":
            left = int(tokens[position])
            right = int(tokens[position + 1])
            moment = int(tokens[position + 2])
            position += 3
            queries[time_node[moment]].append((left, right, len(answers)))
            answers.append(0)
        else:
            time = int(tokens[position])
            position += 1
            current = time_node[time]

    size = element_count
    first_tree = [0] * (size + 2)
    second_tree = [0] * (size + 2)
    previous = 0
    for index in range(1, size + 1):
        difference = initial[index - 1] - previous
        previous = initial[index - 1]
        first_tree[index] = difference
        second_tree[index] = difference * (index - 1)
    for index in range(1, size + 1):
        parent_index = index + (index & -index)
        if parent_index <= size:
            first_tree[parent_index] += first_tree[index]
            second_tree[parent_index] += second_tree[index]

    def add(tree, index, value):
        while index <= size:
            tree[index] += value
            index += index & -index

    def prefix(tree, index):
        total = 0
        while index > 0:
            total += tree[index]
            index -= index & -index
        return total

    def range_add(left, right, value):
        add(first_tree, left, value)
        add(first_tree, right + 1, -value)
        add(second_tree, left, value * (left - 1))
        add(second_tree, right + 1, -value * right)

    def range_sum(left, right):
        return ((right * prefix(first_tree, right) - prefix(second_tree, right)) -
                ((left - 1) * prefix(first_tree, left - 1) - prefix(second_tree, left - 1)))

    stack = [(0, False)]
    while stack:
        node, leaving = stack.pop()
        if leaving:
            if node:
                range_add(delta_left[node], delta_right[node], -delta_value[node])
            continue
        if node:
            range_add(delta_left[node], delta_right[node], delta_value[node])
        for left, right, index in queries[node]:
            answers[index] = range_sum(left, right)
        stack.append((node, True))
        for child in reversed(children[node]):
            stack.append((child, False))
    return "".join(f"{answer}\n" for answer in answers)


assert oracle(SAMPLE_ONE) == "4\n55\n9\n15\n"
assert oracle(SAMPLE_TWO) == "0\n1\n"


def random_document(rng, operation_count):
    element_count = rng.randint(1, 30)
    values = [rng.randint(-1000, 1000) for _ in range(element_count)]
    operations = []
    time = 0
    for _ in range(operation_count):
        roll = rng.random()
        if roll < 0.5:
            left = rng.randint(1, element_count)
            right = rng.randint(left, element_count)
            operations.append(("C", left, right, rng.randint(-100, 100)))
            time += 1
        elif roll < 0.75:
            left = rng.randint(1, element_count)
            right = rng.randint(left, element_count)
            operations.append(("Q", left, right))
        elif roll < 0.95:
            left = rng.randint(1, element_count)
            right = rng.randint(left, element_count)
            operations.append(("H", left, right, rng.randint(0, time)))
        else:
            moment = rng.randint(0, time)
            operations.append(("B", moment))
            time = moment
    return document(values, operations)


for trial in range(120):
    generator = random.Random(9100 + trial)
    sample_text = random_document(generator, generator.randint(1, 14))
    assert oracle(sample_text) == brute(sample_text), sample_text

MAX_N = 100000
MAX_M = 100000

MAX_INPUT = document(
    [-1000000000] * MAX_N,
    [("C", 1, MAX_N, -10000)] * 50000 + [("H", 1, MAX_N, 50000)] * 50000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([1000000000] * MAX_N, [("Q", 1, MAX_N)] * MAX_M)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

LONG_RUN_OPERATIONS = []
for index in range(MAX_M):
    if index % 4 == 0:
        LONG_RUN_OPERATIONS.append(("C", 1, MAX_N, 1))
    elif index % 4 == 1:
        LONG_RUN_OPERATIONS.append(("Q", 1, MAX_N))
    elif index % 4 == 2:
        LONG_RUN_OPERATIONS.append(("H", 1, MAX_N, index // 4))
    else:
        LONG_RUN_OPERATIONS.append(("B", index // 4))

EXTREME_OPERATIONS = []
for index in range(MAX_M):
    if index % 2 == 0:
        EXTREME_OPERATIONS.append(("C", 1, MAX_N, 10000))
    elif index % 3 == 0:
        EXTREME_OPERATIONS.append(("Q", 1, MAX_N))
    else:
        EXTREME_OPERATIONS.append(("H", 1, MAX_N, index // 2))

suite = Suite("TTM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_ONE)
suite.add("01_sample", "sample_two", SAMPLE_TWO)
suite.add_many("02_tiny", [
    document([0], []),
    document([0], [("Q", 1, 1)]),
    document([0, 0], [("Q", 1, 2), ("H", 1, 2, 0)]),
    document([-1], [("C", 1, 1, 1), ("Q", 1, 1), ("B", 0), ("Q", 1, 1)]),
])
suite.add_many("03_boundary", [
    document([-1000000000], [("C", 1, 1, -10000), ("Q", 1, 1), ("H", 1, 1, 0), ("B", 0), ("Q", 1, 1)]),
    document([1000000000], [("C", 1, 1, 10000), ("Q", 1, 1), ("H", 1, 1, 1)]),
    document([-1000000000, 1000000000], [("C", 1, 2, 10000), ("Q", 1, 2), ("H", 1, 2, 0)]),
    document([1, 2, 3], [("C", 1, 3, -10000), ("C", 2, 2, 10000), ("Q", 1, 3), ("H", 1, 3, 1), ("B", 1), ("Q", 2, 3)]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001)), [("Q", 1, 1000), ("C", 1, 1000, 7), ("Q", 1, 1000), ("H", 1, 1000, 0)]),
    document(list(range(1000, 0, -1)), [("Q", 1, 1000), ("C", 500, 1000, -3), ("Q", 1, 1000)]),
    document([5] * 1000, [("C", 1, 1000, 5), ("Q", 1, 1000), ("C", 1, 1000, -10), ("Q", 1, 1000), ("B", 1), ("Q", 1, 1000)]),
    document([index % 2 for index in range(1000)], [("C", 1, 1000, 1), ("Q", 1, 1000), ("H", 1, 1000, 1)]),
    document([index // 100 for index in range(1000)], [("C", 1, 500, 9), ("C", 400, 900, -4), ("Q", 1, 1000), ("H", 1, 1000, 1)]),
])
suite.add_many("05_adversarial", [
    document([1] * MAX_N,
             [("C", 1, MAX_N, 1), ("H", 1, MAX_N, 0), ("B", 0),
              ("C", 1, MAX_N, -1), ("H", 1, MAX_N, 0)] * 12500),
    document([0] * MAX_N,
             [("C", 1, 1, 1), ("C", MAX_N, MAX_N, 1), ("Q", 1, MAX_N),
              ("B", 0), ("H", 1, MAX_N, 0)] * 20000),
])
suite.add("08_max_input", "half_updates_half_history", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_full_range_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3   2 \n\n1  2    3\n Q 1   3 \n\n C 2 3 -5 \n Q 1 3 \n",
    "2\t2\n1\t2\nQ\t1\t2\nC\t1\t2\t4\n",
    "2 3\r\n1 -2\r\nQ 1 2\r\nC 1 1 7\r\nH 1 2 1\r\n",
])
suite.add_many("11_state", [
    document([1, 2], [("C", 1, 2, 3), ("Q", 1, 2), ("H", 1, 2, 1), ("B", 0), ("C", 1, 2, 3), ("Q", 1, 2), ("H", 1, 2, 1)]),
    document([-4, 7], [("C", 1, 1, 1), ("Q", 1, 2), ("B", 0), ("Q", 1, 2), ("C", 2, 2, 9), ("Q", 1, 2)]),
])
suite.add_many("12_numeric", [
    document([1000000000] * 2000, [("C", 1, 2000, 10000)] * 100 + [("Q", 1, 2000), ("H", 1, 2000, 50)]),
    document([-1000000000] * 2000, [("C", 1, 2000, -10000)] * 100 + [("Q", 1, 2000), ("H", 1, 2000, 100)]),
    document([1000000000, -1000000000], [("C", 1, 1, 10000), ("C", 2, 2, -10000), ("Q", 1, 2), ("H", 1, 2, 1), ("B", 0), ("H", 1, 2, 0)]),
])
suite.add("13_long_run", "mixed_full_size",
           document([index % 997 - 500 for index in range(MAX_N)], LONG_RUN_OPERATIONS))
suite.add("14_extreme", "combined_maxima",
           document([1000000000 if index % 2 else -1000000000 for index in range(MAX_N)],
                    EXTREME_OPERATIONS))
suite.add("15_envelope", "no_final_newline", "2 3\n1 2\nQ 1 2\nC 1 2 5\nH 1 2 0", raw=True)
suite.add("15_envelope", "tabs", "2 3\n\t1\t-2\nQ\t1\t2\nC\t1\t2\t5\nQ 1 2\n")
suite.add("15_envelope", "crlf", "2 2\r\n1 -2\r\nQ 1 2\r\nC 1 1 7\r\n")
suite.add("15_envelope", "leading_zeros", "01 2\n001\nQ 01 01\nC 1 1 5\n")
suite.add("15_envelope", "trailing_spaces", "2 2\n1 2   \nQ 1 2   \nC 1 2 1   \n")
suite.add("16_recursion", "deep_tree_full_range",
           document([index % 5 for index in range(MAX_N)],
                    [("C", 1, MAX_N, 7), ("Q", 1, MAX_N), ("H", 1, MAX_N, 0), ("B", 0), ("Q", 1, MAX_N)]))
suite.add("17_memory", "large_persistent_pool",
           document([index % 13 - 6 for index in range(MAX_N)],
                    [("C", 1 + index % MAX_N, MAX_N, index % 7 - 3) for index in range(30000)] +
                    [("Q", 1, MAX_N), ("H", 1, MAX_N, 0), ("B", 0), ("Q", 1, MAX_N)]))
suite.skip("18_precision", "all arithmetic is exact 64-bit integer addition, with no floating point")
suite.skip("19_collision", "the solution indexes plain arrays directly, with no hash container")
suite.skip("20_heuristic_trap", "the persistent segment tree is exact, with no greedy or approximate choice")


def exhaustive_documents():
    alphabet = [("C", 1, 1, 1), ("Q", 1, 1), ("H", 1, 1, 0), ("B", 0)]
    index = 0
    for first in alphabet:
        for second in alphabet:
            yield f"seq{index:03d}", document([0], [first, second])
            index += 1
    for first in alphabet[:3]:
        for second in alphabet[:3]:
            yield f"pair{index:03d}", document([3, -1], [first, second])
            index += 1


suite.exhaustive_cases(exhaustive_documents)
suite.random_cases(lambda rng, count: random_document(rng, count), seeds=32, per_seed=40)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
