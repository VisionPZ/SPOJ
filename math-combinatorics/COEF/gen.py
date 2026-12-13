#!/usr/bin/env python3
import math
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

SAMPLE = "2 2\n1 1\n2 12\n1 0 0 0 0 0 0 0 0 0 1 0\n"


def coefficient(values):
    total = math.factorial(sum(values))
    for value in values:
        total //= math.factorial(value)
    return total


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    lines = []
    while position < len(tokens):
        n = tokens[position]
        k = tokens[position + 1]
        position += 2
        values = tokens[position:position + k]
        position += k
        assert sum(values) == n, (n, k, values)
        lines.append(str(coefficient(values)))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "2\n2\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{sum(values)} {len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def random_case(generator):
    n = generator.randint(1, 12)
    k = generator.randint(1, 12)
    values = [0] * k
    for _ in range(n):
        values[generator.randrange(k)] += 1
    return values


def compositions(total, parts):
    if parts == 1:
        yield [total]
        return
    for first in range(total + 1):
        for rest in compositions(total - first, parts - 1):
            yield [first] + rest


generator = random.Random(20261213)
MAX_INPUT = document([random_case(generator) for _ in range(100000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1] * 12] * 50000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("COEF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 1\n1\n",
    "1 2\n1 0\n",
    "1 2\n0 1\n",
    "2 2\n1 1\n",
    "2 1\n2\n",
])
suite.add_many("03_boundary", [
    document([[12]]),
    document([[12] + [0] * 11]),
    document([[11, 1] + [0] * 10]),
    document([[0] * 12]),
    document([[12, 0, 0]]),
])
suite.add_many("04_structured", [
    document([[0, 1, 2, 3, 4, 2]]),
    document([[2, 4, 3, 2, 1, 0]]),
    document([[2, 2, 2, 2, 2, 2]]),
    document([[2, 2], [2, 2]]),
    document([[0, 12, 0], [12, 0, 0]]),
])
suite.add_many("05_adversarial", [
    document([[1] * 12, [1] * 12]),
    document([[6, 6], [0, 12], [12, 0]]),
    document([[0] * 11 + [12], [12] + [0] * 11]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in range(1, 5):
        for k in range(1, min(n + 1, 4) + 1):
            for values in compositions(n, k):
                cases.append(values)
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_thousand_maxima", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 2 \n 1  1 \n",
    "\n\n2 2\n1 1\n\n",
    "2 2\r\n1 1\r\n",
    "2  2\n1\t1\n",
])
suite.add_many("11_state", [
    document([[1, 2], [2, 1]]),
    document([[1], [2], [3], [4], [5], [6], [7], [8], [9], [10], [11], [12]]),
])
suite.add_many("12_numeric", [
    document([[6, 6], [4, 4, 4], [3, 3, 3, 3]]),
    document([[12], [1] * 12, [2] * 6]),
])
suite.add("13_long_run", "two_thousand_maxima", document([[1] * 12] * 2000))
suite.add("14_extreme", "combined_maxima", document([[1] * 12]))
suite.add("15_envelope", "no_final_newline", "2 2\n1 1", raw=True)
suite.add("15_envelope", "tabs", "3\t2\n1\t2\n")
suite.add("15_envelope", "leading_zeros", "02 2\n01 1\n")
suite.add("15_envelope", "trailing_spaces", "2 2 \n1 1 \n")
suite.skip("16_recursion", "the solution is a flat loop over tokens with no recursion")
suite.skip("17_memory", "thirteen factorial values are the whole state, no allocation")
suite.skip("18_precision", "exact 64-bit factorials, no floating point anywhere")
suite.skip("19_collision", "no hash table or associative container is used")
suite.skip("20_heuristic_trap", "the multinomial formula is exact, with no greedy choice")

suite.max_input_bytes = max(len(case["text"].encode("utf-8")) for case in suite.cases)
suite.max_output_bytes = max(len(case["expected"].encode("utf-8")) for case in suite.cases)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
