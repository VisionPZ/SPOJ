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

SAMPLE = (
    "5\n3 -4 3 -1 6\n10\n"
    "I 6 2\nQ 3 5\nR 5 -4\nQ 3 5\nD 2\n"
    "Q 1 5\nI 2 -10\nQ 1 6\nR 2 -1\nQ 1 6\n"
)


def kadane(values):
    current = values[0]
    best = current
    for value in values[1:]:
        current = value if current < 0 else current + value
        if current > best:
            best = current
    return best


def brute_best(values):
    best = values[0]
    for start in range(len(values)):
        total = 0
        for end in range(start, len(values)):
            total += values[end]
            if total > best:
                best = total
    return best


for trial in range(300):
    generator = random.Random(9100 + trial)
    values = [generator.randint(-5, 5) for _ in range(generator.randint(1, 8))]
    assert kadane(values) == brute_best(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    sequence = [int(token) for token in tokens[position:position + count]]
    position += count
    operation_count = int(tokens[position])
    position += 1
    answers = []
    memo = {}
    version = 0
    for _ in range(operation_count):
        kind = tokens[position]
        position += 1
        if kind == "I":
            index = int(tokens[position])
            number = int(tokens[position + 1])
            position += 2
            sequence.insert(index - 1, number)
            version += 1
        elif kind == "D":
            index = int(tokens[position])
            position += 1
            del sequence[index - 1]
            version += 1
        elif kind == "R":
            index = int(tokens[position])
            number = int(tokens[position + 1])
            position += 2
            sequence[index - 1] = number
            version += 1
        else:
            left = int(tokens[position])
            right = int(tokens[position + 1])
            position += 2
            key = (version, left, right)
            result = memo.get(key)
            if result is None:
                result = kadane(sequence[left - 1:right])
                memo[key] = result
            answers.append(str(result))
    return "".join(answer + "\n" for answer in answers)


def document(sequence, operations):
    chunks = [f"{len(sequence)}\n", " ".join(map(str, sequence)), "\n",
              f"{len(operations)}\n"]
    for operation in operations:
        chunks.append(" ".join(map(str, operation)))
        chunks.append("\n")
    return "".join(chunks)


def random_document(generator, size_limit, operation_limit):
    size = generator.randint(1, size_limit)
    sequence = [generator.randint(-10000, 10000) for _ in range(size)]
    operations = []
    for _ in range(generator.randint(1, operation_limit)):
        kind = generator.choice("IIDRQQ")
        if kind == "I":
            operations.append(("I", generator.randint(1, size + 1),
                               generator.randint(-10000, 10000)))
            size += 1
        elif kind == "D" and size > 1:
            operations.append(("D", generator.randint(1, size)))
            size -= 1
        elif kind == "R" or kind == "D":
            operations.append(("R", generator.randint(1, size),
                               generator.randint(-10000, 10000)))
        else:
            left = generator.randint(1, size)
            operations.append(("Q", left, generator.randint(left, size)))
    return document(sequence, operations)


generator = random.Random(20261212)

MAX_INITIAL = [generator.randint(-10000, 10000) for _ in range(100000)]
max_operations = []
max_size = 100000
for index in range(100000):
    cycle = index % 5
    if cycle == 0:
        max_operations.append(("I", max_size + 1, generator.randint(-10000, 10000)))
        max_size += 1
    elif cycle == 1:
        max_operations.append(("D", max_size))
        max_size -= 1
    elif cycle == 2:
        max_operations.append(("R", generator.randint(1, max_size),
                               generator.randint(-10000, 10000)))
    elif cycle == 3:
        start = generator.randint(1, max_size)
        max_operations.append(("Q", start, min(max_size, start + 3)))
    else:
        max_operations.append(("I", 1, generator.randint(-10000, 10000)))
        max_size += 1
MAX_INPUT = document(MAX_INITIAL, max_operations)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

output_sequence = [10000] * 100000
output_ranges = [(index + 1, index + 99900) for index in range(100)]
output_operations = [("Q", output_ranges[index % 100][0], output_ranges[index % 100][1])
                     for index in range(100000)]
MAX_OUTPUT = document(output_sequence, output_operations)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GSS6", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([-5], [("Q", 1, 1), ("R", 1, 7), ("Q", 1, 1)]),
    document([0], [("I", 2, 3), ("Q", 1, 2), ("D", 1), ("Q", 1, 1)]),
    document([-1, -2], [("Q", 1, 2), ("Q", 2, 2)]),
    document([5, -3], [("Q", 1, 2), ("I", 1, 0), ("Q", 1, 3)]),
    document([0, 0, 0], [("Q", 1, 3), ("R", 2, 4), ("Q", 1, 3)]),
    document([7], [("I", 1, -10000), ("Q", 1, 2), ("D", 2), ("Q", 1, 1)]),
])
suite.add_many("03_boundary", [
    document([10000], [("Q", 1, 1), ("R", 1, -10000), ("Q", 1, 1)]),
    document([-10000], [("Q", 1, 1), ("I", 1, 10000), ("Q", 1, 2), ("D", 1), ("Q", 1, 1)]),
    document([1, 2], [("I", 1, -10000), ("I", 4, 10000), ("Q", 1, 4), ("D", 1), ("Q", 1, 3)]),
    document([1, 2, 3, 4, 5], [("D", 1), ("D", 1), ("D", 1), ("D", 1), ("Q", 1, 1),
                              ("I", 1, 9), ("I", 3, 8), ("Q", 1, 3)]),
    document([10000] * 1000, [("Q", 1, 1000)]),
    document([-10000] * 1000, [("Q", 1, 1000)]),
    document([-10000] * 1000, [("R", 500, 10000), ("Q", 1, 1000), ("Q", 499, 501)]),
])
suite.add_many("04_structured", [
    document(list(range(-1000, 1000)), [("Q", 1, 2000), ("Q", 1000, 1001)]),
    document(list(range(1000, -1000, -1)), [("Q", 1, 2000)]),
    document([7] * 2000, [("Q", 1, 2000), ("R", 1000, -7), ("Q", 1, 2000)]),
    document([10000 if index % 2 == 0 else -10000 for index in range(2000)],
             [("Q", 1, 2000), ("D", 1000), ("Q", 1, 1999)]),
    document([index % 7 - 3 for index in range(2000)], [("Q", 1, 2000), ("I", 1, 3), ("Q", 1, 2001)]),
    document([5, 5, 5, -5, -5, 5, 5], [("Q", 1, 7), ("D", 4), ("Q", 1, 6)]),
])

front_operations = []
front_size = 1
for index in range(2000):
    position = 1 if index % 2 == 0 else front_size + 1
    front_operations.append(("I", position, index % 20001 - 10000))
    front_size += 1
for index in range(250):
    front_operations.append(("Q", 1, front_size))
    front_operations.append(("R", index % front_size + 1, -10000 if index % 2 else 10000))
suite.add("05_adversarial", "front_and_back_inserts", document([0], front_operations))

alternating_operations = []
alternating_size = 500
for index in range(2000):
    alternating_operations.append(("I", 1, index % 7 - 3))
    alternating_size += 1
    alternating_operations.append(("D", 1))
    alternating_size -= 1
alternating_operations.append(("Q", 1, alternating_size))
suite.add("05_adversarial", "insert_delete_front", document(list(range(500)), alternating_operations))

suite.add("05_adversarial", "full_range_alternating",
          document([10000 if index % 2 == 0 else -10000 for index in range(3000)],
                   [("Q", 1, 3000)] * 100))

suite.add("05_adversarial", "same_position_replaces",
          document([index % 11 - 5 for index in range(1000)],
                   [("R", 500, (-1) ** index * 10000) for index in range(1000)] +
                   [("Q", 1, 1000)]))

suite.random_cases(lambda rng, count: random_document(rng, 40, 20), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(-1, 2):
        cases.append(document([first], [("Q", 1, 1), ("I", 1, -first), ("Q", 1, 2)]))
        cases.append(document([first], [("Q", 1, 1), ("R", 1, -first), ("Q", 1, 1)]))
    for first in range(-1, 2):
        for second in range(-1, 2):
            sequence = [first, second]
            operations = [("Q", 1, 1), ("Q", 2, 2), ("Q", 1, 2)]
            operations += [("I", 2, first), ("Q", 1, 3), ("D", 3), ("R", 1, second), ("Q", 1, 2)]
            cases.append(document(sequence, operations))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_operations", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 3 -4 3 -1 6 \n 3 \n I 6 2 \n Q 3 5 \n Q 3 5 \n",
    "5\r\n3 -4 3 -1 6\r\n2\r\nR 5 -4\r\nQ 3 5\r\n",
    "5\n3\t-4\t3\t-1\t6\n2\nI\t6\t2\nQ\t3\t5\n",
    "\n\n5\n\n3 -4 3 -1 6\n\n2\n\nQ 3 5\n\nR 5 -4\n\n",
])
suite.add_many("11_state", [
    document([1, -2, 3, -4, 5], [("Q", 1, 5), ("R", 3, 100), ("Q", 1, 5), ("Q", 1, 5),
                                 ("R", 3, 3), ("Q", 1, 5)]),
    document([500, -500] * 500, [("Q", 1, 1000), ("D", 1), ("Q", 1, 999), ("I", 1, 500), ("Q", 1, 1000)]),
    document([index % 9 - 4 for index in range(1000)],
             [("R", 1, 10000), ("Q", 1, 1000), ("R", 1, -10000), ("Q", 1, 1000),
              ("I", 500, 0), ("Q", 1, 1001), ("D", 500), ("Q", 1, 1000)]),
    document([1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
             [("Q", 1, 10), ("Q", 10, 10), ("Q", 5, 5), ("R", 5, -100), ("Q", 1, 10), ("Q", 5, 5)]),
    document([-1] * 500, [("Q", 250, 251)] * 5 + [("R", 250, 1), ("Q", 250, 251)] * 5),
])
suite.add_many("12_numeric", [
    document([10000] * 100000, [("Q", 1, 100000)]),
    document([-10000] * 100000, [("Q", 1, 100000)]),
    document([10000 if index % 2 == 0 else -10000 for index in range(100000)],
             [("Q", 1, 100000), ("R", 50000, 10000), ("Q", 1, 100000)]),
    document([-10000, 10000] * 500, [("Q", 1, 1000), ("R", 1, 0), ("Q", 1, 1000)]),
    document([10000], [("Q", 1, 1), ("R", 1, -10000), ("Q", 1, 1), ("I", 2, 10000), ("Q", 1, 2)]),
])
suite.add_many("13_long_run", [
    document([generator.randint(-10000, 10000) for _ in range(100000)],
             [("Q", (index * 37) % 99800 + 1, (index * 37) % 99800 + 200) for index in range(100000)]),
    document([index % 3 - 1 for index in range(50000)],
             [("I" if index % 4 == 0 else "R", (index * 13) % 50000 + 1, index % 20001 - 10000)
              for index in range(50000)]),
])
suite.add_many("14_extreme", [
    document([10000 if index % 2 == 0 else -10000 for index in range(100000)],
             [("Q", 1, 100000)] + [("I", (index * 7919) % 100000 + 1, generator.randint(-10000, 10000))
                                  for index in range(25000)] + [("Q", 1, 125000)]),
    document([generator.randint(-10000, 10000) for _ in range(100000)],
             [("Q", index * 3 % 99000 + 1, index * 3 % 99000 + 50) for index in range(50000)] +
             [("D", (index * 7) % (100000 - index) + 1) for index in range(25000)]),
])
suite.add("15_envelope", "no_final_newline",
          document([3, -4, 3, -1, 6], [("Q", 1, 5), ("R", 3, 5), ("Q", 1, 5)])[:-1], raw=True)
suite.add_many("15_envelope", [
    "5\n3 -4 3 -1 6\n2\nQ 1 5\t\nR 5 -4\t\n",
    "0005\n0003 -0004 3 -1 6\n0002\nQ 0001 5\nQ 3 5\n",
    "5\r\n3 -4 3 -1 6\r\n2\r\nI 6 2\r\nQ 3 5\r\n",
])
suite.add("16_recursion", "two_hundred_thousand_nodes",
          document([index % 17 - 8 for index in range(100000)],
                   [("I", 100001 + index, index % 20001 - 10000) for index in range(100000)] +
                   [("Q", 1, 200000), ("Q", 100000, 100001)]))
suite.add("17_memory", "largest_allocation",
          document([index % 21 - 10 for index in range(100000)],
                   [("I", 100001 + index, index % 20001 - 10000) for index in range(100000)] +
                   [("Q", 50000, 50001)]))
suite.add_many("18_precision", [
    document([10000] * 100000, [("Q", 1, 100000), ("R", 50000, -10000), ("Q", 1, 100000)]),
    document([9999] * 100000, [("Q", 1, 100000), ("I", 50000, 10000), ("Q", 1, 100001)]),
    document([-9999] * 100000, [("Q", 1, 100000), ("R", 50000, 10000), ("Q", 1, 100000)]),
    document([10000, -10000] * 500, [("Q", 1, 1000), ("R", 1, 10000), ("Q", 1, 1000)]),
])
suite.skip("19_collision", "the treap indexes nodes by insertion counter and orders them by a random priority, so no hashing of keys or values exists")
suite.add_many("20_heuristic_trap", [
    document([5, -1, 5], [("Q", 1, 3)]),
    document([10, -100, 10], [("Q", 1, 3)]),
    document([2, -1, 2, -1, 2], [("Q", 1, 5)]),
    document([-3, -1, -4, -1, -5], [("Q", 1, 5)]),
    document([1, 2, -5, 3, 4], [("Q", 1, 5)]),
    document([3, -4, 3, -4, 3, -4, 3], [("Q", 1, 7), ("R", 4, 100), ("Q", 1, 7)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
