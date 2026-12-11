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

SAMPLE = "5\n1 2 3 4 5\n6\nQ 2 4\nQ 2 5\nU 1 6\nQ 1 5\nU 1 7\nQ 1 5\n"


def merge_pair(current, add_first, add_second):
    current_first, current_second = current
    if add_first >= current_first:
        return add_first, max(current_second, current_first, add_second)
    return current_first, max(current_second, add_first, add_second)


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    values = [int(tokens[position + offset]) for offset in range(count)]
    position += count
    size = 1
    while size < count:
        size *= 2
    first = [-1] * (2 * size)
    second = [-1] * (2 * size)
    for index, value in enumerate(values):
        first[size + index] = value

    def pull(node):
        left = 2 * node
        right = left + 1
        left_first, left_second = first[left], second[left]
        right_first, right_second = first[right], second[right]
        first[node] = max(left_first, right_first)
        second[node] = max(min(left_first, right_first),
                          left_second, right_second)

    for node in range(size - 1, 0, -1):
        pull(node)
    operation_count = int(tokens[position])
    position += 1
    output = []
    for _ in range(operation_count):
        operation = tokens[position]
        first_argument = int(tokens[position + 1])
        second_argument = int(tokens[position + 2])
        position += 3
        if operation == "U":
            node = size + first_argument - 1
            first[node] = second_argument
            node //= 2
            while node >= 1:
                pull(node)
                node //= 2
        else:
            left = size + first_argument - 1
            right = size + second_argument - 1
            current = (-1, -1)
            while left <= right:
                if left % 2 == 1:
                    current = merge_pair(current, first[left], second[left])
                    left += 1
                if right % 2 == 0:
                    current = merge_pair(current, first[right], second[right])
                    right -= 1
                left //= 2
                right //= 2
            output.append(str(current[0] + current[1]))
    return "\n".join(output) + ("\n" if output else "")


def brute(values, operations):
    values = list(values)
    output = []
    for operation, first_argument, second_argument in operations:
        if operation == "U":
            values[first_argument - 1] = second_argument
        else:
            window = sorted(values[first_argument - 1:second_argument],
                            reverse=True)
            output.append(str(window[0] + window[1]))
    return "\n".join(output) + ("\n" if output else "")


def document(values, operations):
    text = f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    text += f"{len(operations)}\n"
    for operation, first_argument, second_argument in operations:
        text += f"{operation} {first_argument} {second_argument}\n"
    return text


for trial in range(150):
    generator = random.Random(5500 + trial)
    size = generator.randint(2, 10)
    values = [generator.randint(0, 20) for _ in range(size)]
    operations = []
    for _ in range(generator.randint(1, 12)):
        if generator.random() < 0.4:
            operations.append(("U", generator.randint(1, size),
                               generator.randint(0, 20)))
        else:
            left = generator.randint(1, size - 1)
            right = generator.randint(left + 1, size)
            operations.append(("Q", left, right))
    text = document(values, operations)
    assert oracle(text) == brute(values, operations), text

assert oracle(SAMPLE) == "7\n9\n11\n12\n"

generator = random.Random(20261210)
MAX_VALUES = [generator.randint(0, 100000000) for _ in range(100000)]
MAX_OPERATIONS = []
for _ in range(100000):
    if generator.random() < 0.5:
        MAX_OPERATIONS.append(("U", generator.randint(1, 100000),
                               generator.randint(0, 100000000)))
    else:
        left = generator.randint(1, 99999)
        right = generator.randint(left + 1, 100000)
        MAX_OPERATIONS.append(("Q", left, right))
MAX_INPUT = document(MAX_VALUES, MAX_OPERATIONS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([100000000] * 100000,
                      [("Q", 1, 100000)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("KGSS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0, 0], [("Q", 1, 2)]),
    document([5, 3], [("Q", 1, 2), ("U", 1, 1), ("Q", 1, 2)]),
    document([1, 1], [("Q", 1, 2)]),
])
suite.add_many("03_boundary", [
    document([100000000] * 100000, [("Q", 1, 100000)]),
    document([0] * 100000, [("Q", 1, 100000), ("Q", 1, 2)]),
    document(list(range(100000)), [("Q", 1, 100000), ("Q", 99999, 100000)]),
    document([0, 100000000], [("Q", 1, 2)]),
])
suite.add_many("04_structured", [
    document(list(range(100)), [("Q", 1, 100), ("Q", 50, 51)]),
    document(list(range(99, -1, -1)), [("Q", 1, 100), ("Q", 1, 2)]),
    document([7] * 100, [("Q", 1, 100), ("U", 50, 9), ("Q", 1, 100)]),
    document([1, 2] * 50, [("Q", 1, 100), ("Q", 2, 3)]),
])
suite.add_many("05_adversarial", [
    document([1, 100000000] * 50000, [("Q", 1, 100000),
                                      ("Q", 1, 2), ("Q", 99999, 100000)]),
    document([0] * 99999 + [100000000], [("Q", 1, 100000), ("U", 1, 99999999),
                                         ("Q", 1, 100000)]),
])


def random_block(rng, count):
    size = rng.randint(2, 40)
    values = [rng.randint(0, 100) for _ in range(size)]
    operations = []
    for _ in range(rng.randint(1, 30)):
        if rng.random() < 0.4:
            operations.append(("U", rng.randint(1, size), rng.randint(0, 100)))
        else:
            left = rng.randint(1, size - 1)
            right = rng.randint(left + 1, size)
            operations.append(("Q", left, right))
    return document(values, operations)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(0, 3):
        for second in range(0, 3):
            for third in range(0, 3):
                values = [first, second, third]
                operations = [("Q", 1, 2), ("Q", 2, 3), ("Q", 1, 3)]
                cases.append(document(values, operations))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 1  2 3 4 5 \n 2 \n Q 2 4 \n U 1 6 \n",
    SAMPLE.replace("\n", "\r\n"),
    "2\n0\t1\n1\nQ\t1\t2\n",
])
suite.add_many("11_state", [
    document([3, 1], [("Q", 1, 2), ("Q", 1, 2)]),
    document([3, 1], [("Q", 1, 2), ("U", 2, 9), ("Q", 1, 2)]),
])
suite.add_many("12_numeric", [
    document([100000000, 100000000], [("Q", 1, 2)]),
    document([0, 0], [("Q", 1, 2), ("U", 1, 100000000), ("Q", 1, 2)]),
])
suite.add("13_long_run", "many_updates",
          document([1] * 1000, [("U", index % 1000 + 1, index)
                                for index in range(1000)]))
suite.add("14_extreme", "alternating", document(
    [100000000 if index % 2 == 0 else 0 for index in range(100000)],
    [("Q", 1, 100000), ("Q", 1, 2), ("U", 1, 100000000),
     ("Q", 1, 100000)]))
suite.add_many("15_envelope", [
    " 2 \n 1 \t 2 \n 1 \n Q 1 2 \n",
    "2\n1 2\n1\nQ 1 2",
])
suite.skip("16_recursion", "the segment tree is an iterative array")
suite.skip("17_memory", "four arrays of 2*2^17 integers are the whole state")
suite.skip("18_precision", "values are integers below 10^8, no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used")
suite.add_many("20_heuristic_trap", [
    document([5, 4, 3], [("Q", 1, 3), ("Q", 1, 2)]),
    document([3, 4, 5], [("Q", 1, 3), ("Q", 2, 3)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
