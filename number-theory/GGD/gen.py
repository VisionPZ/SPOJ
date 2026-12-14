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

SAMPLE = "1\n2\n"


def formula(n):
    if n == 3:
        return 2, 3
    if n % 2 == 0:
        return n // 2, n
    return (n - 1) // 2, n - 1


def brute(n):
    best = (-1, -1, (0, 0))
    for a in range(1, n):
        for b in range(a + 1, n + 1):
            key = (math.gcd(a, b), a + b)
            if key > best[:2]:
                best = (key[0], key[1], (a, b))
    return best[2]


for value in range(2, 251):
    assert formula(value) == brute(value), value


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, count + 1):
        n = int(tokens[position])
        position += 1
        a, b = formula(n)
        lines.append(f"Case {case}: {a} {b}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 1 2\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n in cases:
        text += f"{n}\n"
    return text


MAX_INPUT = document([1000000] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1000000] * 99 + [999999])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GGD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([3]),
    document([4]),
    document([5]),
    document([6]),
])
suite.add_many("03_boundary", [
    document([2, 1000000]),
    document([999999]),
    document([999998]),
    document([7]),
    document([8]),
])
suite.add_many("04_structured", [
    document(list(range(2, 102))),
    document(list(range(102, 2, -1))),
    document([1000001 - index for index in range(2, 102)]),
    document([index % 2 + 2 for index in range(100)]),
    document([500000] * 100),
])
suite.add_many("05_adversarial", [
    document([5, 7, 9, 11]),
    document([999999, 1000000]),
    document([3, 3, 3]),
    document([999997]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(2, 1000000) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(2, 122))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_near_max", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n",
    "1\r\n2\r\n",
    "1\n\t3\n",
    "2\n\n2\n\n4\n",
])
suite.add_many("11_state", [
    document([2, 2, 2]),
    document([1000000, 2, 1000000]),
    document([3, 2, 3, 2]),
])
suite.add_many("12_numeric", [
    document([1000000, 999999]),
    document([999999, 1000000, 2]),
    document([524288, 524289]),
])
suite.add("13_long_run", "hundred_min", document([2] * 100))
suite.add("13_long_run", "hundred_odd_max", document([999999] * 100))
suite.add("14_extreme", "alternating_max", document(
    [1000000 if index % 2 == 0 else 999999 for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n2", raw=True)
suite.add("15_envelope", "crlf_no_final_newline", "1\r\n3", raw=True)
suite.add("15_envelope", "tabs", "1\n\t4\n")
suite.skip("16_recursion", "N is at most 10^6 and the answer is a closed form, "
                           "so no recursion exists")
suite.skip("17_memory", "only two integers per case are stored, far below the "
                        "1536MB limit")
suite.skip("18_precision", "every value is below 10^6 and all arithmetic is "
                           "exact integer division")
suite.skip("19_collision", "the algorithm uses no hash table or unordered "
                           "container at all")
suite.add_many("20_heuristic_trap", [
    document([3, 5]),
    document([7, 999999]),
    document([999997, 999998]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
