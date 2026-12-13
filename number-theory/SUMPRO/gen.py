#!/usr/bin/env python3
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
SAMPLE = "3\n2\n4\n6\n"


def brute(n):
    return sum(x * (n // x) for x in range(1, n + 1))


def divisor_sum(n):
    return sum(d * (n // d) for d in range(1, n + 1))


@lru_cache(maxsize=None)
def exact(n):
    total = 0
    q = 1
    while q <= n:
        value = n // q
        last = n // value
        total += value * (q + last) * (last - q + 1) // 2
        q = last + 1
    return total


for n in range(1, 400):
    assert exact(n) == brute(n), n
for n in random.Random(1234).sample(range(400, 30000), 60):
    assert exact(n) == divisor_sum(n), n
assert exact(2) == 4 and exact(4) == 15 and exact(6) == 33


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(case_count):
        value = int(tokens[position])
        position += 1
        lines.append(str(exact(value) % MOD))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n15\n33\n"


def document(values):
    text = f"{len(values)}\n"
    for value in values:
        text += f"{value}\n"
    return text


MAX_INPUT = document([10 ** 9] * 500)
longest = 10 ** 9 - 1
best_digits = 0
for offset in range(1, 65):
    candidate = 10 ** 9 - offset
    digits = len(str(exact(candidate) % MOD))
    if digits > best_digits:
        best_digits = digits
        longest = candidate
    if digits == 10:
        longest = candidate
        break
MAX_OUTPUT = document([longest] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SUMPRO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
])
suite.add_many("03_boundary", [
    document([10 ** 9]),
    document([10 ** 9 - 1]),
    document([31623]),
    document([31622]),
])
suite.add_many("04_structured", [
    document([1, 4, 9, 16, 25, 36, 49, 64, 81, 100]),
    document([536870912]),
    document([999999937, 1, 999999937, 1]),
])
suite.add_many("05_adversarial", [
    document([735134400]),
    document([999999937]),
    document([999950884]),
    document([999983]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 10 ** 9) for _ in range(count)]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), 50):
        yield f"g{index:03d}", document(values[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_load", MAX_INPUT)
suite.add("09_max_output", "widest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 2 \n 4 \n 6 \n",
    "3\r\n2\r\n4\r\n6\r\n",
    "3\n0000000002\n0004\n000000006\n",
    "3\n2\n4\n6\n\n",
])
suite.add_many("11_state", [
    document([10 ** 9, 1, 10 ** 9, 1]),
    document([2, 2, 2, 2]),
])
suite.add_many("12_numeric", [
    document([10 ** 9, 999999999]),
    document([999999998, 999999997]),
])
suite.add("13_long_run", "five_hundred_large", document([999999937] * 500))
suite.add("14_extreme", "alternating_maxima",
          document([10 ** 9 if index % 2 == 0 else 999999999 for index in range(500)]))
suite.add("15_envelope", "no_final_newline", "3\n2\n4\n6", raw=True)
suite.add_many("15_envelope", [
    "3\n2\n4\t6\n",
    "1\n0000000000000000000000002\n",
    "3 \n2 \n4 \n6 \n",
])
suite.skip("16_recursion", "the quotient-block loop is iterative with no recursion")
suite.skip("17_memory", "the program holds a handful of 64-bit scalars, no large table")
suite.add("18_precision", "mod_boundary", document([999999999, 999999979]))
suite.skip("19_collision", "no hashing or keyed lookup is used in the summation")
suite.add("20_heuristic_trap", "square_midpoint", document([999950884, 999950885]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
