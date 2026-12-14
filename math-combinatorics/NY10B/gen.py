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

SAMPLE = ("4\n"
          "1 2 123 456\n"
          "2 3 123 456\n"
          "3 4 123 456\n"
          "4 5 123 456\n")
SAMPLE_OUTPUT = "1 435\n2 300\n3 307\n4 429\n"

MAX_BASE = 2000000
MAX_VALUE = 2000000


def base_digits(value, base):
    digits = []
    while value:
        digits.append(value % base)
        value //= base
    return digits


def nim_sum(base, x, y):
    xs = base_digits(x, base)
    ys = base_digits(y, base)
    length = max(len(xs), len(ys))
    xs += [0] * (length - len(xs))
    ys += [0] * (length - len(ys))
    total = 0
    for index in range(length - 1, -1, -1):
        total = total * base + (xs[index] + ys[index]) % base
    return total


def no_carry_sum(base, x, y):
    xs = base_digits(x, base)
    ys = base_digits(y, base)
    length = max(len(xs), len(ys))
    xs += [0] * (length - len(xs))
    ys += [0] * (length - len(ys))
    total = 0
    for index in range(length):
        total += ((xs[index] + ys[index]) % base) * base ** index
    return total


for trial in range(400):
    generator = random.Random(4200 + trial)
    base = generator.randint(2, 16)
    x = generator.randint(0, 500)
    y = generator.randint(0, 500)
    assert nim_sum(base, x, y) == nim_sum(base, y, x)
    assert nim_sum(base, x, y) == no_carry_sum(base, x, y)
    if base == 2:
        assert nim_sum(base, x, y) == x ^ y


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        number = int(tokens[position])
        base = int(tokens[position + 1])
        x = int(tokens[position + 2])
        y = int(tokens[position + 3])
        position += 4
        lines.append(f"{number} {nim_sum(base, x, y)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(lines):
    text = f"{len(lines)}\n"
    for number, base, x, y in lines:
        text += f"{number} {base} {x} {y}\n"
    return text


MAX_INPUT_LINES = [(index + 1, MAX_BASE, MAX_VALUE, MAX_VALUE) for index in range(1000)]
MAX_INPUT = document(MAX_INPUT_LINES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_LINES = [(index + 1, 1000, MAX_VALUE, MAX_VALUE) for index in range(1000)]
MAX_OUTPUT = document(MAX_OUTPUT_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NY10B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2, 0, 0)]),
    document([(1, 2, 0, 1)]),
    document([(1, 2, 1, 1)]),
    document([(1, 2000000, 0, 0)]),
    document([(1, 2000000, 1, 0)]),
    document([(1, 2, 2000000, 2000000)]),
])
suite.add_many("03_boundary", [
    document([(1, 2, 0, 2000000)]),
    document([(1, 2, 2000000, 0)]),
    document([(1, 2000000, 2000000, 0)]),
    document([(1, 2000000, 0, 2000000)]),
    document([(1, 3, 2000000, 2000000)]),
])
suite.add_many("04_structured", [
    document([(index + 1, 7, 1234, 1234) for index in range(20)]),
    document([(index + 1, 10, 2000000 - index * 1000, index * 1000) for index in range(20)]),
    document([(index + 1, 2 + index, index * 7 % 2000001, index * 13 % 2000001) for index in range(20)]),
])
suite.add_many("05_adversarial", [
    document([(1, 2, 2000000, 1999999)]),
    document([(1, 3, 2000000, 1999999)]),
    document([(1, 1414, 2000000, 2000000)]),
    document([(1, 1000, 2000000, 2000000)]),
    document([(1, 10, 55, 66)]),
])


def random_document(rng, count):
    lines = []
    for index in range(rng.randint(1, count)):
        lines.append((index + 1, rng.randint(2, MAX_BASE),
                      rng.randint(0, MAX_VALUE), rng.randint(0, MAX_VALUE)))
    return document(lines)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(base, x, y) for base in (2, 3, 4) for x in range(5) for y in range(5)]
    for start in range(0, len(cases), 10):
        block = cases[start:start + 10]
        yield f"g{start:03d}", document(
            [(index + 1, base, x, y) for index, (base, x, y) in enumerate(block)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_result", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  3  123  456 \n",
    "2\n\n1 2 123 456\n\n2 3 123 456\n\n",
    "1\n1 0002 000123 000456\n",
    "1\n1 2 123 456   \n",
])
suite.add_many("11_state", [
    document([(1, 1000, 123456, 654321), (2, 1000, 123456, 654321), (3, 1000, 123456, 654321)]),
    document([(1, 2, 111, 222), (2, 2000000, 111, 222), (3, 2, 111, 222)]),
    document([(1, 7, 123, 456), (2, 7, 456, 123)]),
])
suite.add_many("12_numeric", [
    document([(1, 2000000, 2000000, 2000000)]),
    document([(1, 2, 1999999, 1999999)]),
    document([(1, 1999999, 1999999, 1999999)]),
    document([(1, 1024, 1048575, 1048575)]),
    document([(1, 2000000, 1999999, 1999999)]),
])
suite.add("13_long_run", "thousand_repeat", document(
    [(index + 1, 2 + index % 9, index * 37 % 2000001, index * 91 % 2000001) for index in range(1000)]))
suite.add("14_extreme", "alternating_maxima", document(
    [(index + 1, 2000000 if index % 2 else 1000, 2000000, 2000000) for index in range(1000)]))
suite.add("15_envelope", "no_final_newline", "1\n1 2 123 456", raw=True)
suite.add_many("15_envelope", [
    ("tabs", "1\n1\t2\t123\t456\n", ""),
    ("crlf", "1\r\n1 2 123 456\r\n", ""),
    ("leading_zeros", "2\n1 02 0123 0456\n2 0003 0000123 0000456\n", ""),
    ("trailing_spaces", "1\n1 2 123 456 \n", ""),
])
suite.add("16_recursion", "binary_chain", document([(1, 2, 1999999, 1000000)]))
suite.add("17_memory", "thousand_varied", document(
    [(index + 1, 2000000 - index, 2000000 - index * 13, 2000000 - index * 29)
     for index in range(1000)]))
suite.add_many("18_precision", [
    document([(1, 3, 1999999, 2000000)]),
    document([(1, 10, 999999, 999999)]),
    document([(1, 2, 1999999, 1048575)]),
    document([(1, 5, 2000000, 1999999)]),
])
suite.skip("19_collision", "no hashing or keyed lookup happens anywhere in this digit arithmetic")
suite.add_many("20_heuristic_trap", [
    document([(1, 10, 7, 5)]),
    document([(1, 10, 5, 5)]),
    document([(1, 2, 3, 5)]),
    document([(1, 1000, 1999999, 1999999)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
