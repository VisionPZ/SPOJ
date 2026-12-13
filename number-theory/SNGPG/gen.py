#!/usr/bin/env python3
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

SAMPLE = "2\n0 1\n4 5\n"
LIMIT = 100000


def is_prime64(value):
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % small == 0:
            return value == small
    remaining = value - 1
    shift = 0
    while remaining % 2 == 0:
        remaining //= 2
        shift += 1
    for base in (2, 3, 5, 7, 11, 13, 17):
        power = pow(base, remaining, value)
        if power == 1 or power == value - 1:
            continue
        for _ in range(shift - 1):
            power = power * power % value
            if power == value - 1:
                break
        else:
            return False
    return True


def qualifies(value):
    if value not in (0, 1) and not is_prime64(value):
        return False
    return is_prime64(value * value + 1) or is_prime64(value * value + 2)


QUALIFYING = tuple(value for value in range(LIMIT + 1) if qualifies(value))
assert QUALIFYING == (0, 1, 2, 3), QUALIFYING
PREFIX = [0] * (LIMIT + 2)
for value in QUALIFYING:
    PREFIX[value + 1] = 1
for index in range(1, LIMIT + 2):
    PREFIX[index] += PREFIX[index - 1]


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        low = int(tokens[position])
        high = int(tokens[position + 1])
        position += 2
        lines.append(str(PREFIX[high + 1] - PREFIX[low]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for low, high in cases:
        text += f"{low} {high}\n"
    return text


MAX_INPUT = document([(50000, 100000)] * 99)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, 100000)] * 99)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SNGPG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 1)]),
    document([(1, 2)]),
    document([(3, 4)]),
    document([(4, 5)]),
])
suite.add_many("03_boundary", [
    document([(0, 100000)]),
    document([(50000, 100000)]),
    document([(0, 2)]),
    document([(2, 3)]),
    document([(99999, 100000)]),
])
suite.add_many("04_structured", [
    document([(value, value + 1) for value in range(0, 40)]),
    document([(value, value + 1) for value in range(39, -1, -1)]),
    document([(0, 3)] * 10),
    document([(index % 2, 4 + index % 3) for index in range(20)]),
])
suite.add_many("05_adversarial", [
    document([(5, 100000)]),
    document([(4, 100000)]),
    document([(2, 100000)]),
    document([(3, 5)]),
])


def random_document(rng, count):
    cases = []
    for _ in range(count):
        if rng.random() < 0.3:
            low = rng.randint(0, 6)
        else:
            low = rng.randint(0, 50000)
        high = rng.randint(low + 1, 100000)
        cases.append((low, high))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(low, high) for low in range(0, 6) for high in range(low + 1, 8)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_four", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 0  3 \n",
    "1\r\n0 3\r\n",
    "1\n0\t3\n",
    "1\n\n0 3\n",
])
suite.add_many("11_state", [
    document([(0, 3), (0, 3)]),
    document([(3, 7), (0, 3), (7, 100000)]),
])
suite.add_many("12_numeric", [
    document([(0, 100000)] * 2),
    document([(50000, 100000)] * 2),
    document([(0, 1)] * 50),
])
suite.add("13_long_run", "repeated_high", document([(0, 99999)] * 99))
suite.add("14_extreme", "mixed_maxima",
          document([(50000, 100000), (0, 100000)] * 49 + [(0, 99999)]))
suite.add_many("15_envelope", [
    "1\n000 003\n",
    "1\n0 3 \n",
    "1\n 0\t3\n",
    "1\n0\t3\r\n",
])
suite.add("15_envelope", "no_final_newline", "1\n0 3", raw=True)
suite.skip("16_recursion", "the answer is a closed-form count with no recursion")
suite.skip("17_memory", "the whole state is a 100002-entry prefix table")
suite.skip("18_precision", "every value is an integer below 100001, exact in 32 bits")
suite.skip("19_collision", "no hashing or keyed container is used anywhere")
suite.add_many("20_heuristic_trap", [
    document([(5, 6)]),
    document([(4, 100000), (2, 4)]),
    document([(3, 100000), (0, 4)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
