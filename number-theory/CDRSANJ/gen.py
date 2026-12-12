#!/usr/bin/env python3
import random
import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "4\n"


def is_prime(value):
    if value < 2:
        return False
    for divisor in range(2, isqrt(value) + 1):
        if value % divisor == 0:
            return False
    return True


memo = {0: 0, 1: 1, 2: 2}


def closest_pair(value):
    for first in range(isqrt(value), 0, -1):
        if value % first == 0:
            return first, value // first
    return 1, value


def recursive(value):
    if value in memo:
        return memo[value]
    if value % 2 == 1 and is_prime(value):
        result = 0
    else:
        first, second = closest_pair(value)
        result = recursive(first) + recursive(second)
    memo[value] = result
    return result


def formula(value):
    if value == 1:
        return 1
    if value % 2 == 1:
        return 0
    exponent = 0
    while value % 2 == 0:
        value //= 2
        exponent += 1
    return 2 * exponent


for checked in range(1, 3001):
    assert formula(checked) == recursive(checked), checked
for trial in range(500):
    checked = random.Random(9000 + trial).randint(1, 100000)
    assert formula(checked) == recursive(checked), checked


def oracle(text):
    return f"{recursive(int(text.split()[0]))}\n"


def document(value):
    return f"{value}\n"


assert oracle(SAMPLE) == "4\n"

MAX_INPUT = document(100000)
MAX_OUTPUT_EXPECTED = oracle(document(65536))

suite = Suite("CDRSANJ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

reserved = {4}


def fixed(cls, values):
    for value in values:
        reserved.add(value)
        suite.add(cls, f"v{value:06d}", document(value))


suite.sample(SAMPLE)
fixed("02_tiny", [1, 2, 3])
fixed("03_boundary", [99999, 99998, 65535, 65537, 99997])
fixed("04_structured", [64, 128, 256, 512, 1024, 2048, 4096, 8192,
                        10000, 25000, 12345])
fixed("05_adversarial", [98304, 65534, 32768])

for value in range(5, 55):
    reserved.add(value)
    suite.add("07_exhaustive", f"e{value:03d}", document(value))

reserved.add(100000)
suite.add("08_max_input", "max_value", MAX_INPUT)
reserved.add(65536)
suite.add("09_max_output", "max_twos", document(65536),
          expected=MAX_OUTPUT_EXPECTED)

for value in (100, 101, 102):
    reserved.add(value)
suite.add_many("10_format", [
    " 100 \n",
    "101\r\n",
    "0102\n",
])
for value in (200,):
    reserved.add(value)
suite.add_many("11_state", [
    "200\n",
    " 200\n",
    "200 \n",
])
fixed("12_numeric", [99996, 99995, 99994, 65538])
suite.add("13_long_run", "leading_zeros", "0" * 2000 + "100000\n")
suite.add("14_extreme", "max_padded", "100000" + " " * 5000 + "\r\n")
suite.add("15_envelope", "no_final_newline", "7", raw=True)
suite.add("15_envelope", "tab_after", "7\t\n")
suite.add("15_envelope", "crlf", "7\r\n")
suite.skip("16_recursion", "the recursion bottoms out within 17 factors below 100001")
suite.skip("17_memory", "a single 32-bit counter is the whole state of the solution")
suite.skip("18_precision", "every value is an exact small integer in 32-bit arithmetic")
suite.skip("19_collision", "no hashing or keyed container appears anywhere in the solution")
suite.skip("20_heuristic_trap", "the closed form is exact for every legal x, checked by the oracle")

chosen = set()


def random_block(rng, count):
    value = rng.randint(1, 100000)
    while value in reserved or value in chosen:
        value = rng.randint(1, 100000)
    chosen.add(value)
    return document(value)


suite.random_cases(random_block, seeds=32, per_seed=1)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
