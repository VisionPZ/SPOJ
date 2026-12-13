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

SAMPLE = "5\n11\n15\n21\n1\n7626\n"
MAX_Y = 3000000000


def solve(value):
    disc = 1 + 8 * value
    root = math.isqrt(disc)
    if root * root == disc and root % 2 == 1:
        n = (root - 1) // 2
        if n * (n + 1) // 2 == value:
            return n
    return None


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        answer = solve(int(tokens[index + 1]))
        lines.append("NAI" if answer is None else str(answer))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "NAI\n5\n6\n1\n123\n"

triangular = {n * (n + 1) // 2 for n in range(2000)}
for value in range(1, 4000):
    assert (solve(value) is not None) == (value in triangular), value


def document(values):
    text = f"{len(values)}\n"
    for value in values:
        text += f"{value}\n"
    return text


LARGEST_N = (math.isqrt(1 + 8 * MAX_Y) - 1) // 2
while (LARGEST_N + 1) * (LARGEST_N + 2) // 2 <= MAX_Y:
    LARGEST_N += 1
while LARGEST_N * (LARGEST_N + 1) // 2 > MAX_Y:
    LARGEST_N -= 1
LARGEST_TRIANGULAR = LARGEST_N * (LARGEST_N + 1) // 2

MAX_INPUT = document([MAX_Y] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document([LARGEST_TRIANGULAR] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("MATHLOVE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([MAX_Y]),
    document([MAX_Y - 1]),
    document([LARGEST_TRIANGULAR]),
    document([LARGEST_TRIANGULAR + 1]),
    document([1, MAX_Y]),
])


def triangular_values(limit):
    return [n * (n + 1) // 2 for n in range(1, limit + 1)]


suite.add_many("04_structured", [
    document(triangular_values(300)),
    document(list(reversed(triangular_values(300)))),
    document([15] * 1000),
    document([16] * 1000),
    document([value for n in range(1, 201)
              for value in (n * (n + 1) // 2, n * (n + 1) // 2 + 1)]),
])
suite.add_many("05_adversarial", [
    document([LARGEST_TRIANGULAR - 1] * 100000),
    document([2, 3, 5, 6, 9, 10, 14, 15]),
    document([n * (n + 1) // 2 - 1 for n in range(70000, 70010)]),
])


def random_block(rng, count):
    size = rng.randint(1, count * 50)
    values = []
    for _ in range(size):
        if rng.random() < 0.5:
            n = rng.randint(1, LARGEST_N)
            values.append(min(MAX_Y, max(1, n * (n + 1) // 2 + rng.choice((-1, 0, 1)))))
        else:
            values.append(rng.randint(1, MAX_Y))
    return document(values)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 241))
    for index in range(0, len(values), 30):
        yield f"y{index:03d}", document(values[index:index + 30])
    mixed = []
    for n in range(1, 41):
        total = n * (n + 1) // 2
        mixed.extend(value for value in (total - 1, total, total + 1) if value >= 1)
    for index in range(0, len(mixed), 30):
        yield f"t{index:03d}", document(mixed[index:index + 30])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_largest", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 15 \n",
    "1\r\n15\r\n",
    "2\n\n15\n\n\n7626\n",
])
suite.add_many("11_state", [
    document([15, 15, 15, 16, 15]),
    document([MAX_Y, 15, MAX_Y, 16, MAX_Y]),
])
suite.add_many("12_numeric", [
    document([268435455, 268435456, 536870912, 1073741824, 2147483647, MAX_Y]),
    document(list(range(MAX_Y - 1000, MAX_Y + 1))),
])
suite.add("13_long_run", "ones", document([1] * 100000))
suite.add("14_extreme", "combined_maxima", document(
    [MAX_Y if index % 2 else LARGEST_TRIANGULAR for index in range(100000)]))
suite.add("15_envelope", "no_final_newline", "2\n15\n7626", raw=True)
suite.add("15_envelope", "tabs", "2\n\t15\t\n\t21\t\n")
suite.add("15_envelope", "leading_zeros", "3\n00015\n00021\n0000000001\n")
suite.add("15_envelope", "trailing_spaces", "1\n15   \n")
suite.skip("16_recursion", "there is no recursion: each case is one integer square root")
suite.skip("17_memory", "memory is constant: two 64-bit integers per test case")
suite.add_many("18_precision", [
    document([value for n in (77458, 77459)
              for value in (n * (n + 1) // 2 - 1, n * (n + 1) // 2,
                            n * (n + 1) // 2 + 1)]),
    document([2999999999, MAX_Y]),
])
suite.skip("19_collision", "no hashing or keyed container: the solution is integer arithmetic")
suite.add("20_heuristic_trap", "rounding_to_nearest",
          document([2, 5, 9, 14, 20, 27, 35]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
