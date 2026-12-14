#!/usr/bin/env python3
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 1000000007
MAX_STEPS = 25000
FACT = [1] * (MAX_STEPS + 1)
for index in range(1, MAX_STEPS + 1):
    FACT[index] = FACT[index - 1] * index % MOD
INV_FACT = [1] * (MAX_STEPS + 1)
INV_FACT[MAX_STEPS] = pow(FACT[MAX_STEPS], MOD - 2, MOD)
for index in range(MAX_STEPS, 0, -1):
    INV_FACT[index - 1] = INV_FACT[index] * index % MOD

SAMPLE = ("2\n2 1\n5 5\n"
          "4\n0 0 0 0\n1 2 3 4\n"
          "5\n1 2 3 4 5\n8 5 6 4 8\n"
          "5\n0 0 0 0 0\n100 100 100 100 100\n"
          "0\n")
SAMPLE_OUTPUT = "35\n12600\n19219200\n257055440\n"


def formula(start, target):
    total = 0
    result = 1
    for first, second in zip(start, target):
        difference = second - first
        if difference < 0:
            return 0
        total += difference
        result = result * INV_FACT[difference] % MOD
    return result * FACT[total] % MOD


def brute(start, target):
    differences = tuple(second - first for first, second in zip(start, target))
    if any(difference < 0 for difference in differences):
        return 0

    @lru_cache(maxsize=None)
    def ways(state):
        if not any(state):
            return 1
        total = 0
        for index, value in enumerate(state):
            if value > 0:
                following = list(state)
                following[index] -= 1
                total += ways(tuple(following))
        return total

    return ways(differences) % MOD


for trial in range(200):
    generator = random.Random(9100 + trial)
    dimensions = generator.randint(1, 3)
    start = [generator.randint(0, 3) for _ in range(dimensions)]
    target = [value + generator.randint(0, 3) for value in start]
    assert formula(start, target) == brute(start, target), (start, target)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        dimensions = int(tokens[position])
        position += 1
        if dimensions == 0:
            break
        start = [int(tokens[position + offset]) for offset in range(dimensions)]
        position += dimensions
        target = [int(tokens[position + offset]) for offset in range(dimensions)]
        position += dimensions
        lines.append(str(formula(start, target)))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(cases, terminator=True):
    text = ""
    for start, target in cases:
        text += f"{len(start)}\n"
        text += " ".join(map(str, start)) + "\n"
        text += " ".join(map(str, target)) + "\n"
    if terminator:
        text += "0\n"
    return text


def random_case(generator):
    dimensions = generator.randint(1, 50)
    remaining = generator.randint(0, 500)
    differences = [0] * dimensions
    for index in range(dimensions):
        if remaining == 0:
            break
        value = generator.randint(0, remaining)
        differences[index] = value
        remaining -= value
    if remaining > 0:
        differences[generator.randrange(dimensions)] += remaining
    start = [generator.randint(0, 500 - difference) for difference in differences]
    target = [start[index] + differences[index] for index in range(dimensions)]
    return start, target


def with_value(dimensions, difference):
    return [0] * dimensions, [difference] * dimensions


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(2500):
    start = [generator.randint(0, 250) for _ in range(50)]
    target = [value + 10 for value in start]
    MAX_CASES.append((start, target))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_CASES = []
for index in range(4000):
    left = 200 + index % 101
    OUTPUT_CASES.append(([0, 0], [left, 500 - left]))
MAX_OUTPUT = document(OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

assert formula([0, 0], [250, 250]) == math.comb(500, 250) % MOD
assert formula([0] * 50, [10] * 50) == math.factorial(500) // math.factorial(10) ** 50 % MOD

suite = Suite("UCV2013E", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([0], [0])]),
    document([([0], [1])]),
    document([([7], [7])]),
    document([([0], [2])]),
    document([([0, 0], [1, 1])]),
    document([([3, 4, 5], [3, 4, 5])]),
])
suite.add_many("03_boundary", [
    document([([0] * 50, [0] * 50)]),
    document([([499] * 50, [499] * 50)]),
    document([([0], [500])]),
    document([([0] * 50, [10] * 50)]),
    document([([490] * 50, [500] * 50)]),
    document([([0, 0], [500, 0])]),
])
suite.add_many("04_structured", [
    document([([0] * 31, list(range(31)))]),
    document([([0] * 31, list(range(30, -1, -1)))]),
    document([([1] * 50, [11] * 50)]),
    document([([0] * 50, [0, 5] * 25)]),
    document([([0] * 50, [0, 20] * 25)]),
])
suite.add_many("05_adversarial", [
    document([([2] * 50, [12] * 50)]),
    document([([0] * 50, [451] + [1] * 49)]),
    document([([0] * 50, [20, 0] * 25)]),
    document([([3], [500])]),
    document([([0, 0], [250, 250])]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [document([([10], [10 + value])]) for value in range(6)]
    for index, text in enumerate(singles):
        yield f"o1_{index:03d}", text
    pairs = [([10, 10], [10 + first, 10 + second])
             for first in range(4) for second in range(4)]
    for index in range(0, len(pairs), 8):
        yield f"o2_{index:03d}", document(pairs[index:index + 8])
    triples = [([10, 10, 10], [10 + a, 10 + b, 10 + c])
               for a in range(3) for b in range(3) for c in range(3)]
    for index in range(0, len(triples), 9):
        yield f"o3_{index:03d}", document(triples[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_wide_binomials", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n\n 2  1 \n 5 5 \n\n 0 \n",
    "2\r\n2 1\r\n5 5\r\n0\r\n",
    "2\n\t2\t1\n\t5\t5\n0\n",
    "1\n0000\n0500\n0\n",
])
suite.add_many("11_state", [
    document([([0, 0], [3, 4]), ([0, 0], [3, 4]), ([0, 0], [3, 4])]),
    document([([0, 0], [0, 0]), ([0] * 50, [10] * 50)]),
    document([([0] * 50, [10] * 50), ([0, 0], [0, 0])]),
    document([([0, 0], [3, 4]), ([1, 1], [4, 5]), ([0, 0], [3, 4])]),
])
suite.add_many("12_numeric", [
    document([([5], [500])]),
    document([([7, 7], [257, 257])]),
    document([([3] * 50, [13] * 50)]),
    document([([1] * 50, [452] + [2] * 49)]),
    document([([0] * 50, [500] + [0] * 49)]),
    document([([500] * 50, [500] * 50)]),
])
suite.add("13_long_run", "max_case_repeated",
          document([([0] * 50, [10] * 50)] * 500))
suite.add("14_extreme", "combined_maxima",
          document([([250] * 50, [260] * 50)]))
suite.add_many("15_envelope", [
    ("no_terminator", document([([0, 0], [3, 4]), ([1], [3])], terminator=False), ""),
    ("tabs", "2\n2\t1\n5\t5\n0\n", ""),
    ("crlf", "2\r\n0 0\r\n3 4\r\n0\r\n", ""),
    ("leading_zeros", "1\n0002\n0009\n0\n", ""),
    ("trailing_spaces", "2 \n2 1 \n5 5 \n0 \n", ""),
])
suite.add("15_envelope", "no_final_newline", "2\n2 1\n5 5\n0", raw=True)
suite.add_many("18_precision", [
    document([([9, 9], [259, 259])]),
    document([([20] * 50, [30] * 50)]),
    document([([1], [500])]),
    document([([0, 0], [499, 1])]),
])
suite.skip("16_recursion", "path counting is iterative with factorial tables and no recursion")
suite.skip("17_memory", "only 50-coordinate arrays and 25001-entry factorial tables are stored")
suite.skip("19_collision", "no hashing is used; factorials are indexed by exact step counts")
suite.skip("20_heuristic_trap", "the multinomial count is exact, so no greedy choice can be wrong")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
