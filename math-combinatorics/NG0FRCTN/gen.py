#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

LIMIT = 10 ** 10
MAX_CASES = 30000
SAMPLE = "1\n2\n3\n7\n0\n"


def fraction(n):
    numerator = 1
    denominator = 1
    for bit in range(n.bit_length() - 2, -1, -1):
        if (n >> bit) & 1:
            numerator += denominator
        else:
            denominator += numerator
    return numerator, denominator


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        numerator, denominator = fraction(value)
        lines.append(f"{numerator}/{denominator}")
    return "".join(line + "\n" for line in lines)


def tree(limit):
    pending = deque([(1, 1)])
    nodes = []
    while pending and len(nodes) < limit:
        first, second = pending.popleft()
        nodes.append((first, second))
        pending.append((first, first + second))
        pending.append((first + second, second))
    return nodes


for index, pair in enumerate(tree(5000), start=1):
    assert fraction(index) == pair, index

assert oracle(SAMPLE) == "1/1\n1/2\n2/1\n3/1\n"


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


def extreme_index(depth):
    fib = [0, 1]
    for _ in range(depth + 2):
        fib.append(fib[-1] + fib[-2])
    best_sum = 0
    best_index = 1
    stack = [(1, 1, 1, 1)]
    while stack:
        first, second, level, index = stack.pop()
        total = first + second
        if total * fib[depth - level + 2] <= best_sum:
            continue
        if level == depth:
            if total > best_sum:
                best_sum = total
                best_index = index
            continue
        stack.append((first + second, second, level + 1, 2 * index + 1))
        stack.append((first, first + second, level + 1, 2 * index))
    return best_index


def alternating(depth):
    value = 1
    for step in range(depth):
        value = 2 * value + (step % 2)
    return value


EXTREME = extreme_index(LIMIT.bit_length() - 1)
EXTREME_LINE = "%d/%d" % fraction(EXTREME)
assert len(EXTREME_LINE) == 15, EXTREME_LINE
MAX_INPUT = document([LIMIT] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([EXTREME] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == MAX_CASES * 12 + 2
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == MAX_CASES * 16

suite = Suite("NG0FRCTN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([5]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([2 ** 33 - 1]),
    document([2 ** 32]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([1 if index % 2 else 2 for index in range(100)]),
    document([2 ** (index % 34) for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([alternating(32)]),
    document([2 ** 32 - 1]),
    document([2 ** 32 + 1]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 60))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 1025))
    for index in range(0, len(values), 64):
        yield f"g{index:04d}", document(values[index:index + 64])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "extremal_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 3 \n 7 \n 0 \n",
    "1\r\n2\r\n3\r\n7\r\n0\r\n",
    "1 2 3\n7\t4\n0\n",
])
suite.add_many("11_state", [
    document([7, 7]),
    document([7, 2, 7]),
    document([LIMIT, LIMIT, 1]),
])
suite.add_many("12_numeric", [
    document([LIMIT, LIMIT - 1]),
    document([2 ** 33, 2 ** 33 + 1, LIMIT]),
])
suite.add("13_long_run", "deep_left", document([2 ** 33] * MAX_CASES))
suite.add("14_extreme", "combined", document(
    [LIMIT, EXTREME, 2 ** 33 - 1, alternating(32)] * (MAX_CASES // 4)))
suite.add("15_envelope", "no_final_newline", "1\n2\n3\n7\n0", raw=True)
suite.add("15_envelope", "tabs", "1\t2\t3\t7\t0\n")
suite.add("15_envelope", "leading_zeros", "007\n0010\n0\n")
suite.add("16_recursion", "deepest_chain", document([2 ** 33]))
suite.skip("17_memory", "the state is two 64-bit counters and a 64-bit index, with no allocation")
suite.skip("18_precision", "all arithmetic is exact integer addition in 64 bits, with no rounding")
suite.skip("19_collision", "no hashing, map or comparison key exists in the algorithm")
suite.skip("20_heuristic_trap", "the binary path is exact, so no greedy or heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
