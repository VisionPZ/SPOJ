#!/usr/bin/env python3
import itertools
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

SAMPLE = "3\n1\n2\n3\n"
MAX_VALUE = 100000000
MAX_N = 300000


def fast(values):
    count = len(values)
    previous_greater = [-1] * count
    next_greater_equal = [count] * count
    previous_less = [-1] * count
    next_less_equal = [count] * count
    stack = []
    for index, value in enumerate(values):
        while stack and values[stack[-1]] <= value:
            stack.pop()
        previous_greater[index] = stack[-1] if stack else -1
        stack.append(index)
    stack = []
    for index in range(count - 1, -1, -1):
        value = values[index]
        while stack and values[stack[-1]] < value:
            stack.pop()
        next_greater_equal[index] = stack[-1] if stack else count
        stack.append(index)
    stack = []
    for index, value in enumerate(values):
        while stack and values[stack[-1]] >= value:
            stack.pop()
        previous_less[index] = stack[-1] if stack else -1
        stack.append(index)
    stack = []
    for index in range(count - 1, -1, -1):
        value = values[index]
        while stack and values[stack[-1]] > value:
            stack.pop()
        next_less_equal[index] = stack[-1] if stack else count
        stack.append(index)
    total_maximum = sum(values[index] * (index - previous_greater[index]) *
                        (next_greater_equal[index] - index) for index in range(count))
    total_minimum = sum(values[index] * (index - previous_less[index]) *
                        (next_less_equal[index] - index) for index in range(count))
    return total_maximum - total_minimum


def brute(values):
    total = 0
    for left in range(len(values)):
        smallest = values[left]
        largest = values[left]
        for right in range(left, len(values)):
            smallest = min(smallest, values[right])
            largest = max(largest, values[right])
            total += largest - smallest
    return total


for trial in range(300):
    generator = random.Random(9000 + trial)
    length = generator.randint(1, 8)
    values = [generator.randint(1, 5) for _ in range(length)]
    assert fast(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    return f"{fast(values)}\n"


assert oracle(SAMPLE) == "4\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(map(str, values)) + "\n"


generator = random.Random(20261213)
MAX_INPUT = document([MAX_VALUE] * MAX_N)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_VALUE if index % 2 == 0 else 1 for index in range(MAX_N)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DIFERENC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "sample2", "4\n7\n5\n7\n5\n")
suite.add("01_sample", "sample3", "4\n3\n1\n7\n2\n")
suite.add_many("02_tiny", [
    document([1, 1]),
    document([4, 4]),
    document([5, 5, 5]),
])
suite.add_many("03_boundary", [
    document([1, MAX_VALUE]),
    document([MAX_VALUE, 1]),
    document([MAX_VALUE, MAX_VALUE]),
    document([1, MAX_VALUE, 1]),
    document([MAX_VALUE, 1, MAX_VALUE]),
    document([3, 2, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([MAX_VALUE] * 1000),
    document([value for value in range(1, 501) for _ in range(2)]),
    document([MAX_VALUE if index % 2 == 0 else 1 for index in range(1000)]),
    document([index % 100 + 1 for index in range(1000)]),
    document(list(range(1, 501)) + list(range(500, 0, -1))),
    document(list(range(500, 0, -1)) + list(range(1, 501))),
])
suite.add_many("05_adversarial", [
    document(list(range(MAX_N, 0, -1))),
    document(list(range(1, 100001))),
])
suite.random_cases(lambda rng, count: document(
    [rng.choice([1, MAX_VALUE, rng.randint(1, 10), rng.randint(1, MAX_VALUE)])
     for _ in range(rng.randint(2, 3000))]),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    cases = []
    for length in range(2, 6):
        for combo in itertools.product((2, 3), repeat=length):
            cases.append(list(combo))
    for index, case in enumerate(cases):
        yield f"g{index:03d}", document(case)


suite.exhaustive_cases(exhaustive_blocks)
suite.add_many("10_format", [
    "3\n1 2 3\n",
    "3\r\n1\r\n2\r\n3\r\n",
    "3\n001\n002\n003\n",
    "3\n1\t2\t3\n",
    "  3 \n 1 \n 2 \n 3 \n",
    "3 1 2 3\n",
    "3\n\n1\n\n2\n\n3\n\n",
])
suite.add("10_format", "no_final_newline", "3\n1\n2\n3", raw=True)
suite.add_many("11_state", [
    document([5, 5, 1, 5, 5]),
    document([7, 7, 7, 1, 7, 7, 7]),
    document([2, 1, 2, 1, 2, 1, 2]),
    document([value for value in range(1, 1001) for _ in range(2)]),
])
suite.add_many("12_numeric", [
    document([MAX_VALUE, MAX_VALUE - 1]),
    document([MAX_VALUE - 1, MAX_VALUE]),
    document([MAX_VALUE, MAX_VALUE, 1]),
    document([1, MAX_VALUE, MAX_VALUE]),
])
suite.add("13_long_run", "increasing", document(list(range(1, MAX_N + 1))))
suite.add("14_extreme", "alternating_from_min",
          document([1 if index % 2 == 0 else MAX_VALUE for index in range(MAX_N)]))
suite.add_many("15_envelope", [
    "2\t1\t2\t",
    "2\n1\n2\n\n\n\n",
    "2\r\n1\r\n2\r\n",
    "2\n01\n002\n",
])
suite.add("15_envelope", "no_final_newline", "2\n1\n2", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n1\n2   ", raw=True)
suite.skip("16_recursion", "the solution is fully iterative, using only monotonic stacks")
suite.skip("17_memory", "peak memory is already exercised by the N=300000 cases")
suite.skip("19_collision", "the solution never hashes; it only stores indices in stacks")
suite.add_many("20_heuristic_trap", [
    document([2, 1, 2]),
    document([3, 2, 3, 1, 3]),
    document([8, 5, 8, 5]),
    document([10, 1, 10, 1, 10]),
    document([5, 4, 3, 4, 5]),
])
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("18_precision", "alternating_off_by_one",
          document([MAX_VALUE if index % 2 == 0 else 1 for index in range(MAX_N - 1)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
