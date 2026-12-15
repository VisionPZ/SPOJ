#!/usr/bin/env python3
import random
import sys
from collections import deque
from fractions import Fraction
from math import gcd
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
SAMPLE = "1 1\n1 2\n2 4\n0 0\n"


def stern(n):
    first = 0
    second = 1
    for bit in range(n.bit_length() - 1, -1, -1):
        if (n >> bit) & 1:
            first += second
        else:
            second += first
    return first


def formula(a, b):
    numerator = stern(a)
    denominator = stern(b + 1)
    divisor = gcd(numerator, denominator)
    return f"{numerator // divisor}/{denominator // divisor}"


def tree(limit):
    pending = deque([(1, 1)])
    nodes = []
    while pending and len(nodes) < limit:
        first, second = pending.popleft()
        nodes.append((first, second))
        pending.append((first, first + second))
        pending.append((first + second, second))
    return nodes


def brute(a, b):
    product = Fraction(1, 1)
    for first, second in tree(b)[a - 1:b]:
        product *= Fraction(first, second)
    return f"{product.numerator}/{product.denominator}"


for low in range(1, 40):
    for high in range(low, 40):
        assert formula(low, high) == brute(low, high), (low, high)

assert [formula(1, 1), formula(1, 2), formula(2, 4)] == ["1/1", "1/2", "1/3"]


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(0, len(tokens) - 1, 2):
        a = int(tokens[index])
        b = int(tokens[index + 1])
        if a == 0 and b == 0:
            break
        lines.append(formula(a, b))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "1/1\n1/2\n1/3\n"


def document(pairs):
    return "".join(f"{a} {b}\n" for a, b in pairs) + "0 0\n"


def alternating(bits, start):
    value = 0
    for index in range(bits):
        value = (value << 1) | ((index + start) & 1)
    return value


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


EXTREME = extreme_index(LIMIT.bit_length() - 1)
assert EXTREME <= LIMIT

candidates = set()
for bits in range(1, 35):
    for start in (0, 1):
        base = alternating(bits, start)
        for delta in range(-3, 4):
            value = base + delta
            if 1 <= value <= LIMIT + 1:
                candidates.add(value)
candidates = sorted(candidates)

BEST_PAIR = (1, 1)
BEST_LENGTH = 0
for left in candidates:
    for right in candidates:
        if right <= left:
            continue
        line = formula(left, right - 1)
        if len(line) > BEST_LENGTH:
            BEST_LENGTH = len(line)
            BEST_PAIR = (left, right - 1)
assert BEST_LENGTH == 15, BEST_LENGTH

MAX_INPUT = document([(LIMIT, LIMIT)] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([BEST_PAIR] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == MAX_CASES * 24 + 4
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == MAX_CASES * 16

suite = Suite("NG1FRCTN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 3)]),
    document([(2, 4)]),
    document([(4, 7)]),
])
suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(1, LIMIT)]),
    document([(2 ** 33 - 1, 2 ** 33)]),
    document([(2 ** 33, 2 ** 33 + 1)]),
])
suite.add_many("04_structured", [
    document([(index, index + 50) for index in range(1, 101)]),
    document([(index, LIMIT - index) for index in range(1, 101)]),
    document([(1, index) for index in range(1, 101)]),
    document([(2 ** (index % 34), 2 ** (index % 34) + 100) for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([(alternating(33, 0), alternating(33, 0))]),
    document([(2 ** 32 - 1, 2 ** 32 + 1)]),
    document([(2 ** 33, LIMIT)]),
])

suite.random_cases(lambda rng, count: document(
    [tuple(sorted((rng.randint(1, LIMIT), rng.randint(1, LIMIT))))
     for _ in range(rng.randint(1, 60))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(a, b) for a in range(1, 33) for b in range(a, 33)]
    for index in range(0, len(pairs), 64):
        yield f"g{index:04d}", document(pairs[index:index + 64])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  1 \n 1 2 \n2  4 \n 0 0 \n",
    "1 1\r\n1 2\r\n2 4\r\n0 0\r\n",
    "1 1 1 2\n2 4\n0 0\n",
])
suite.add_many("11_state", [
    document([(7, 7), (7, 7)]),
    document([(2, 7), (7, 7), (2, 7)]),
    document([(LIMIT, LIMIT), (1, 1), (LIMIT, LIMIT)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT - 1)]),
    document([(2 ** 33, 2 ** 33 + 1), (2 ** 33 + 1, 2 ** 33 + 2), (LIMIT, LIMIT)]),
])
suite.add("13_long_run", "deep_range", document([(2 ** 33, 2 ** 33 + 2 ** 20)] * MAX_CASES))
suite.add("14_extreme", "combined", document(
    [BEST_PAIR, (LIMIT, LIMIT), (2 ** 33 - 1, 2 ** 33), (1, LIMIT)] * (MAX_CASES // 4)))
suite.add("15_envelope", "no_final_newline", "1 1\n1 2\n2 4\n0 0", raw=True)
suite.add("15_envelope", "tabs", "1\t1\n1\t2\n2\t4\n0\t0\n")
suite.add("15_envelope", "leading_zeros", "0001 0001\n0001 0002\n0002 0004\n0000 0000\n")
suite.add("16_recursion", "deepest_chain", document([(1, 2 ** 33)]))
suite.skip("17_memory", "the state is three 64-bit counters with no allocation at all")
suite.skip("18_precision", "all arithmetic is exact integer addition and one gcd, no rounding")
suite.skip("19_collision", "no hashing, map or comparison key exists in the algorithm")
suite.skip("20_heuristic_trap", "the Stern telescoping identity is exact, with no greedy choice")

report = suite.write()
assert report["max_input_bytes"] == len(MAX_INPUT.encode("ascii"))
assert report["max_output_bytes"] == len(MAX_OUTPUT_EXPECTED.encode("ascii"))
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
