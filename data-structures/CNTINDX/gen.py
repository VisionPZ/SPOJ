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

MAX_VALUE = 200000
MAX_OPS = 200000

SAMPLE = """7
1 10
1 20
2 20 1 2
0
2 10 1 1
0
0
"""


def document(operations):
    lines = [str(len(operations))]
    for operation in operations:
        lines.append(" ".join(map(str, operation)))
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    occurrences = {}
    stack = []
    lines = []
    for _ in range(count):
        operation = int(tokens[position])
        position += 1
        if operation == 1:
            value = int(tokens[position])
            position += 1
            stack.append(value)
            occurrences.setdefault(value, []).append(len(stack))
        elif operation == 0:
            if not stack:
                lines.append("invalid")
            else:
                occurrences[stack.pop()].pop()
        else:
            value = int(tokens[position])
            first = int(tokens[position + 1])
            last = int(tokens[position + 2])
            position += 3
            places = occurrences.get(value, [])
            lines.append(str(bisect_right(places, last) - bisect_left(places, first)))
    return "\n".join(lines) + ("\n" if lines else "")


def brute(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    array = []
    lines = []
    for _ in range(count):
        operation = int(tokens[position])
        position += 1
        if operation == 1:
            array.append(int(tokens[position]))
            position += 1
        elif operation == 0:
            if not array:
                lines.append("invalid")
            else:
                array.pop()
        else:
            value = int(tokens[position])
            first = int(tokens[position + 1])
            last = int(tokens[position + 2])
            position += 3
            lines.append(str(array[first - 1:last].count(value)))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "1\n1\ninvalid\n", oracle(SAMPLE)
assert brute(SAMPLE) == oracle(SAMPLE)


def random_document(rng):
    operations = []
    stack = []
    for _ in range(rng.randint(1, 120)):
        choices = [1, 1, 0]
        if stack:
            choices += [2, 2, 0]
        kind = rng.choice(choices)
        if kind == 1:
            value = rng.choice([1, 2, 3, 7, MAX_VALUE, rng.randint(1, 50)])
            operations.append((1, value))
            stack.append(value)
        elif kind == 0:
            operations.append((0,))
            if stack:
                stack.pop()
        else:
            value = rng.choice(stack)
            first = rng.randint(1, len(stack))
            last = rng.randint(first, len(stack))
            operations.append((2, value, first, last))
    return document(operations)


for trial in range(300):
    generator = random.Random(9100 + trial)
    text = random_document(generator)
    assert oracle(text) == brute(text), text


MAX_INPUT = document([(1, MAX_VALUE)] * 100000 +
                     [(2, MAX_VALUE, 100000, 100000)] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0,)] * MAX_OPS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CNTINDX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n0\n",
    "1\n1 1\n",
    "2\n1 1\n0\n",
    "2\n1 5\n2 5 1 1\n",
    "3\n1 5\n0\n0\n",
])

suite.add_many("03_boundary", [
    "2\n1 200000\n2 200000 1 1\n",
    "2\n1 1\n2 1 1 1\n",
    document([(1, value) for value in (1, MAX_VALUE)] * 5 +
             [(2, 1, 1, 10), (2, MAX_VALUE, 1, 10), (2, 1, 10, 10)]),
    document([(1, 8), (1, 9), (1, 8), (2, 8, 3, 3), (2, 8, 1, 3), (2, 9, 1, 3)]),
])

suite.add_many("04_structured", [
    document([(1, 42)] * 1000 + [(2, 42, 1, 1000), (2, 42, 500, 500)]),
    document([(1, index % 97 + 1) for index in range(1000)] +
             [(2, 1, 1, 1000), (2, 97, 1, 1000)]),
    document([(1, 1), (1, 2)] * 500 + [(2, 1, 1, 1000), (2, 2, 1, 1000)]),
    document([(1, index + 1) for index in range(1000)] + [(2, 1000, 1, 1000)]),
])

suite.add_many("05_adversarial", [
    document([(1, MAX_VALUE)] * 50000 +
             [(2, MAX_VALUE, 25000, 25000)] * 50000),
    document([(0,)] * 20000),
    document([(1, 1), (1, 2), (0,)] * 20000),
])

suite.random_cases(lambda rng, count: random_document(rng), seeds=32, per_seed=20)


def exhaustive_blocks():
    alphabet = ("push1", "push2", "pop", "query")

    def walk(depth, stack, operations):
        if depth == 3:
            yield list(operations)
            return
        for op in alphabet:
            if op == "query" and not stack:
                continue
            if op == "push1":
                yield from walk(depth + 1, stack + [1], operations + [(1, 1)])
            elif op == "push2":
                yield from walk(depth + 1, stack + [2], operations + [(1, 2)])
            elif op == "pop":
                yield from walk(depth + 1, stack[:-1], operations + [(0,)])
            else:
                yield from walk(depth + 1, stack,
                                operations + [(2, min(stack), 1, len(stack))])

    for index, operations in enumerate(walk(0, [], [])):
        yield f"e{index:03d}", document(operations)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_hundred_thousand_operations", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "invalid_storm", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "\n 7 \n\n 1  10 \n 1  20 \n 2  20  1  2 \n 0 \n 2  10  1  1 \n 0 \n 0 \n\n",
    "007\n01 10\n01 20\n02 20 1 2\n00\n02 10 1 1\n00\n00\n",
    "7\r\n1 10\r\n1 20\r\n2 20 1 2\r\n0\r\n2 10 1 1\r\n0\r\n0\r\n",
    "7\n1\t10\n1\t20\n2\t20\t1\t2\n0\n2\t10\t1\t1\n0\n0\n",
])

suite.add_many("11_state", [
    "5\n1 5\n1 5\n0\n1 5\n2 5 1 2\n",
    "4\n1 3\n0\n1 3\n2 3 1 1\n",
    "5\n0\n1 9\n0\n1 9\n2 9 1 1\n",
    "6\n1 4\n1 4\n1 4\n0\n0\n2 4 1 1\n",
])

suite.add_many("12_numeric", [
    document([(1, MAX_VALUE), (1, 1), (2, MAX_VALUE, 1, 2), (2, 1, 2, 2)]),
    document([(1, MAX_VALUE)] * 1000 +
             [(2, MAX_VALUE, 1, 1000), (2, MAX_VALUE, 1000, 1000)]),
    document([(1, 1), (1, MAX_VALUE)] * 500 +
             [(2, 1, 1, 1000), (2, MAX_VALUE, 1, 1000)]),
])

suite.add("13_long_run", "push_pop_pairs", document([(1, 7), (0,)] * 100000))
suite.add("14_extreme", "combined_maxima", document(
    [(1, MAX_VALUE)] * 150000 +
    [(2, MAX_VALUE, 1, 150000)] * 49998 + [(0,), (0,)]))

suite.add("15_envelope", "no_final_newline", "5\n1 5\n1 6\n2 5 1 2\n0\n0", raw=True)
suite.add_many("15_envelope", [
    "5 \n1 5 \n1 6 \n2 5 1 2 \n0 \n0 \n",
    "2\r\n1 9\r\n2 9 1 1\r\n",
    "003\n001 4\n002 4 1 1\n000\n",
    "3\n1\t8\n1\t8\n2\t8\t1\t2\n",
])

suite.skip("16_recursion", "the input is a flat operation list; nothing recurses or nests")
suite.add("17_memory", "full_stack", document([(1, MAX_VALUE)] * MAX_OPS))
suite.skip("18_precision", "counts stay within 200000, exact in 32-bit integers; no rounding")

suite.add("19_collision", "clustered_values", document(
    [(1, index % 2 + 1) for index in range(100000)] +
    [(2, 1, 1, 100000), (2, 2, 1, 100000), (2, 1, 50000, 50001)]))
suite.add("19_collision", "many_keys", document(
    [(1, index % 1000 + 1) for index in range(100000)] +
    [(2, index % 1000 + 1, index + 1, index + 1) for index in range(1000)]))

suite.add_many("20_heuristic_trap", [
    "4\n1 5\n1 7\n1 5\n2 5 1 3\n",
    "5\n1 9\n1 1\n0\n1 9\n2 9 2 2\n",
    "6\n1 1\n1 1\n1 2\n0\n1 1\n2 1 1 3\n",
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
