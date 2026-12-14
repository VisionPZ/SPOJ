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

MOD = 1000000007
MAX_N = 10000
MAX_VALUE = 2000000000

factorial = [1] * (MAX_N + 1)
for index in range(1, MAX_N + 1):
    factorial[index] = factorial[index - 1] * index % MOD
inverse_factorial = [1] * (MAX_N + 1)
inverse_factorial[MAX_N] = pow(factorial[MAX_N], MOD - 2, MOD)
for index in range(MAX_N, 0, -1):
    inverse_factorial[index - 1] = inverse_factorial[index] * index % MOD


def choose(n, k):
    if k < 0 or k > n:
        return 0
    return factorial[n] * inverse_factorial[k] % MOD * inverse_factorial[n - k] % MOD


def solve_case(values, hand):
    ordered = sorted(values)
    total = 0
    for index in range(hand - 1, len(ordered)):
        total = (total + ordered[index] * choose(index, hand - 1)) % MOD
    return total


def brute(values, hand):
    return sum(max(group) for group in itertools.combinations(values, hand)) % MOD


for trial in range(200):
    generator = random.Random(4100 + trial)
    count = generator.randint(1, 7)
    hand = generator.randint(1, count)
    values = generator.sample(range(0, 40), count)
    assert solve_case(values, hand) == brute(values, hand), (values, hand)


SAMPLE = """5
4 3
3 6 2 8
5 2
10 20 30 40 50
6 4
0 1 2 3 5 8
2 2
1069 1122
10 5
10386 10257 10432 10087 10381 10035 10167 10206 10347 10088
"""

SAMPLE_EXPECTED = ("Case #1: 30\nCase #2: 400\nCase #3: 103\n"
                   "Case #4: 1122\nCase #5: 2621483\n")


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        count = int(tokens[position])
        hand = int(tokens[position + 1])
        position += 2
        values = [int(token) for token in tokens[position:position + count]]
        if len(values) != count:
            raise ValueError("document ended before the case values")
        position += count
        lines.append(f"Case #{case_index}: {solve_case(values, hand)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    for values, hand in cases:
        text += f"{len(values)} {hand}\n" + " ".join(map(str, values)) + "\n"
    return text


def descending(base, count):
    return [base - index for index in range(count)]


MAX_CASES = [(descending(MAX_VALUE - case * MAX_N, MAX_N), 5000) for case in range(25)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([1000000000 + case % 7], 1) for case in range(25)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

assert len(MAX_INPUT.encode("ascii")) == 3 + 25 * (11 + MAX_N * 11)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 9 * 20 + 16 * 21

suite = Suite("HC12", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([0], 1)]),
    document([([MAX_VALUE], 1)]),
    document([([5, 7], 1)]),
    document([([5, 7], 2)]),
])
suite.add_many("03_boundary", [
    document([(list(range(MAX_N)), 1)]),
    document([(list(range(MAX_N)), MAX_N)]),
    document([(descending(MAX_VALUE, MAX_N), MAX_N)]),
])
suite.add_many("04_structured", [
    document([(list(range(1000)), 500)]),
    document([(list(range(1000, 0, -1)), 500)]),
    document([([index * 2 for index in range(1000)], 999)]),
    document([([index * 7919 for index in range(1000)], 1)]),
])
suite.add_many("05_adversarial", [
    document([(descending(MAX_VALUE, MAX_N), 5000)]),
    document([(descending(MAX_VALUE, MAX_N), 9999)]),
    document([(list(range(MAX_N)), 2)]),
])


def random_document(generator, count):
    cases = []
    for _ in range(generator.randint(1, 6)):
        size = generator.randint(1, 40)
        hand = generator.randint(1, size)
        values = generator.sample(range(0, MAX_VALUE + 1), size)
        cases.append((values, hand))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in range(1, 4):
        for hand in range(1, size + 1):
            for values in itertools.permutations(range(0, size + 1), size):
                cases.append((list(values), hand))
    for index in range(0, len(cases), 25):
        yield f"g{index:03d}", document(cases[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  1 \n 1  2  3 \n",
    "1\r\n3 1\r\n1 2 3\r\n",
    "\n\n1\n3 1\n1 2 3\n\n",
])
suite.add_many("11_state", [
    document([([5, 1, 4], 2), ([5, 1, 4], 2)]),
    document([([5, 1, 4], 2), ([5, 1, 4], 1)]),
    document([([MAX_VALUE, 0], 2), ([0], 1)]),
])
suite.add_many("12_numeric", [
    document([([MAX_VALUE, 0], 1)]),
    document([([MAX_VALUE, MAX_VALUE - 1], 2)]),
    document([([0, MAX_VALUE], 1)]),
])
suite.add("13_long_run", "repeated_max_cases", document([(list(range(MAX_N)), 5000)] * 25))
suite.add("14_extreme", "combined_maxima", document(
    [(descending(MAX_VALUE - case, MAX_N), 5000 + case) for case in range(25)]))
suite.add_many("15_envelope", [
    "1\n3 1\n1\t2\t3\n",
    "1\n3 1\n0001 0002 0003\n",
])
suite.add("15_envelope", "no_final_newline", "1\n3 1\n1 2 3", raw=True)
suite.add_many("20_heuristic_trap", [
    document([([0, 1, 2], 2)]),
    document([([1, 2, 100], 2)]),
])

suite.skip("16_recursion", "the solution is a flat loop over the sorted array with no recursion")
suite.skip("17_memory", "the largest allocation is a 10001-entry factorial table, far below the limit")
suite.skip("18_precision", "all arithmetic is exact integer modular arithmetic with no rounding")
suite.skip("19_collision", "no hashing is used: the solution only sorts and multiplies modulo a prime")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
