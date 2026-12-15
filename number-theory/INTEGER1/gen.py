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

SAMPLE = "2 10\n248832 248832\n0 0\n"
LIMIT = 10 ** 18
MAX_EXPONENT = 60


def euler_phi(value):
    result = value
    factor = 2
    remaining = value
    while factor * factor <= remaining:
        if remaining % factor == 0:
            while remaining % factor == 0:
                remaining //= factor
            result -= result // factor
        factor += 1
    if remaining > 1:
        result -= result // remaining
    return result


PHI = [0] + [euler_phi(value) for value in range(1, MAX_EXPONENT + 1)]


def integer_root(value, exponent):
    if exponent == 1:
        return value
    low, high = 1, 1
    while high ** exponent <= value:
        high *= 2
    while low < high:
        middle = (low + high + 1) // 2
        if middle ** exponent <= value:
            low = middle
        else:
            high = middle - 1
    return low


def prefix_sum(limit):
    if limit < 2:
        return 0
    total = 0
    for exponent in range(1, MAX_EXPONENT + 1):
        root = integer_root(limit, exponent)
        if root < 2:
            break
        total += PHI[exponent] * (root - 1)
    return total


def brute_power(value):
    best = 1
    exponent = 2
    while 2 ** exponent <= value:
        root = integer_root(value, exponent)
        if root ** exponent == value:
            best = exponent
        exponent += 1
    return best


running = 0
for value in range(2, 5000):
    running += brute_power(value)
    assert running == prefix_sum(value), value

CACHE = {}


def answer(first, last):
    key = (first, last)
    if key not in CACHE:
        CACHE[key] = prefix_sum(last) - prefix_sum(first - 1)
    return CACHE[key]


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        first = int(tokens[position])
        last = int(tokens[position + 1])
        position += 2
        if first == 0 and last == 0:
            break
        lines.append(str(answer(first, last)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "13\n5\n"


def document(cases):
    return "".join(f"{first} {last}\n" for first, last in cases) + "0 0\n"


MAX_CASES = [(LIMIT, LIMIT)] * 10000
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(2, LIMIT)] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("INTEGER1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2)]),
    document([(2, 3)]),
    document([(3, 3)]),
    document([(2, 4)]),
    document([(4, 4)]),
])
suite.add_many("03_boundary", [
    document([(2, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(LIMIT - 2, LIMIT - 1)]),
    document([(2, LIMIT - 1)]),
])
suite.add_many("04_structured", [
    document([(2, 1024)]),
    document([(1024, 1024)]),
    document([(2, 2 ** 59)]),
    document([(2 ** 30, 2 ** 30)]),
    document([(10 ** 9, 10 ** 9)]),
    document([(10 ** 6, 10 ** 6)]),
    document([(2, 1000000)]),
])
suite.add_many("05_adversarial", [
    document([(2 ** 59, 2 ** 59)]),
    document([(2 ** 59 - 1, 2 ** 59 - 1)]),
    document([(2 ** 58, 2 ** 59)]),
    document([(LIMIT, LIMIT), (2, LIMIT)]),
    document([(LIMIT - 3, LIMIT - 1)]),
])


def random_document(rng, count):
    cases = []
    for _ in range(count):
        if rng.random() < 0.4:
            low = rng.randint(2, 10 ** 6)
        else:
            low = rng.randint(2, LIMIT)
        cases.append((low, rng.randint(low, LIMIT)))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b) for a in range(2, 13) for b in range(a, 13)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_widest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "2   10\n\n 248832 248832 \n0 0\n",
    "2 10\r\n248832 248832\r\n0 0\r\n",
    "0002 0010\n0000 0000\n",
    " 2 10 \n 0 0 \n",
])
suite.add_many("11_state", [
    document([(2, 10), (2, 10), (2, 10)]),
    document([(2, 10), (10, 10), (2, 10)]),
    document([(LIMIT, LIMIT), (2, LIMIT), (LIMIT, LIMIT)]),
])
suite.add_many("12_numeric", [
    document([(2, LIMIT), (LIMIT, LIMIT)]),
    document([(2 ** 59, 2 ** 59), (2 ** 59 + 1, 2 ** 59 + 1)]),
    document([(LIMIT - 2, LIMIT)]),
    document([(999999999999999999, 999999999999999999)]),
])


def long_run_cases():
    cases = []
    for index in range(5000):
        low = 2 + (index * 199999999999999) % (LIMIT - 1)
        cases.append((low, min(LIMIT, low + index % 1000)))
    return cases


suite.add("13_long_run", "five_thousand_mixed", document(long_run_cases()))
suite.add("14_extreme", "combined_maxima",
          document([(LIMIT, LIMIT)] * 9999 + [(2, LIMIT)]))
suite.add("15_envelope", "no_final_newline", "2 10\n0 0", raw=True)
suite.add("15_envelope", "tabs", "2\t10\n0 0\n")
suite.add("15_envelope", "crlf_only", "2 10\r\n0 0\r\n")
suite.add("15_envelope", "spaced", "  2   10  \n  0  0\n")
suite.skip("16_recursion", "the statement defines no recursion: only exact integer roots and a phi table")
suite.skip("17_memory", "the whole state is a 61-entry phi table, no large allocation exists")
suite.add_many("18_precision", [
    document([(LIMIT - 1, LIMIT), (2 ** 59 - 1, 2 ** 59), (10 ** 12 - 1, 10 ** 12)]),
    document([(10 ** 9 - 1, 10 ** 9), (10 ** 9, 10 ** 9), (10 ** 9 + 1, 10 ** 9 + 1)]),
])
suite.skip("19_collision", "no hashing, sets or maps are used anywhere in the arithmetic")
suite.add_many("20_heuristic_trap", [
    document([(64, 64), (4096, 4096), (531441, 531441)]),
    document([(2 ** 6, 2 ** 6), (3 ** 12, 3 ** 12), (2 ** 12, 2 ** 12)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
