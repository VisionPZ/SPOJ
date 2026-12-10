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

CODE = "POLYMUL"
MAX_COEFFICIENT = 1000
MAX_DEGREE = 10000
MAX_CASES = 10
SLOT_BYTES = 8


def convolve(left, right):
    left_bytes = b"".join(value.to_bytes(SLOT_BYTES, "little") for value in left)
    right_bytes = b"".join(value.to_bytes(SLOT_BYTES, "little") for value in right)
    product = int.from_bytes(left_bytes, "little") * int.from_bytes(right_bytes, "little")
    byte_count = SLOT_BYTES * (len(left) + len(right) - 1)
    raw = product.to_bytes(byte_count + SLOT_BYTES, "little")
    return [int.from_bytes(raw[index * SLOT_BYTES:(index + 1) * SLOT_BYTES], "little")
            for index in range(len(left) + len(right) - 1)]


def oracle(text):
    tokens = [int(token) for token in text.split()]
    case_count = tokens[0]
    cursor = 1
    lines = []
    for _ in range(case_count):
        degree = tokens[cursor]
        cursor += 1
        left = tokens[cursor:cursor + degree + 1]
        cursor += degree + 1
        right = tokens[cursor:cursor + degree + 1]
        cursor += degree + 1
        lines.append(" ".join(str(value) for value in convolve(left, right)))
    return "\n".join(lines) + "\n"


def schoolbook(text):
    tokens = [int(token) for token in text.split()]
    case_count = tokens[0]
    cursor = 1
    lines = []
    for _ in range(case_count):
        degree = tokens[cursor]
        cursor += 1
        left = tokens[cursor:cursor + degree + 1]
        cursor += degree + 1
        right = tokens[cursor:cursor + degree + 1]
        cursor += degree + 1
        result = [0] * (2 * degree + 1)
        for left_index, left_value in enumerate(left):
            for right_index, right_value in enumerate(right):
                result[left_index + right_index] += left_value * right_value
        lines.append(" ".join(str(value) for value in result))
    return "\n".join(lines) + "\n"


def block(polynomials):
    lines = [str(len(polynomials))]
    for left, right in polynomials:
        lines.append(str(len(left) - 1))
        lines.append(" ".join(map(str, left)))
        lines.append(" ".join(map(str, right)))
    return "\n".join(lines) + "\n"


SAMPLE = "2\n2\n1 2 3\n3 2 1\n2\n1 0 1\n2 1 0\n"
SAMPLE_OUT = "3 8 14 8 3\n2 1 2 1 0\n"
assert oracle(SAMPLE) == SAMPLE_OUT

rng_check = random.Random(12345)
for degree in range(0, 9):
    for _ in range(10):
        left = [rng_check.randrange(0, 11) for _ in range(degree + 1)]
        right = [rng_check.randrange(0, 11) for _ in range(degree + 1)]
        text = block([(left, right)])
        assert oracle(text) == schoolbook(text)


def all_same(degree, value):
    return [value] * (degree + 1)


def max_block(case_count=MAX_CASES, value=MAX_COEFFICIENT):
    return block([(all_same(MAX_DEGREE, value), all_same(MAX_DEGREE, value))
                  for _ in range(case_count)])


suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=1000163, max_output_bytes=2400120)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([([0], [0])]),
    block([([0], [5])]),
    block([([1000], [1000])]),
    block([([0, 1], [1, 0])]),
    block([([0], [0]), ([1], [1])]),
    block([([0, 0], [0, 0])]),
])

suite.add_many("03_boundary", [
    block([(all_same(MAX_DEGREE, 0), all_same(MAX_DEGREE, 0))]),
    block([(all_same(MAX_DEGREE, MAX_COEFFICIENT), [0] * MAX_DEGREE + [1])]),
    block([([MAX_COEFFICIENT], [MAX_COEFFICIENT - 1])]),
    block([([0] * MAX_DEGREE + [MAX_COEFFICIENT],
            [0] * MAX_DEGREE + [MAX_COEFFICIENT])]),
    max_block(case_count=9),
])

suite.add_many("04_structured", [
    block([([1] * 1001, [1] * 1001)]),
    block([([MAX_COEFFICIENT] * 1001, [1] * 1001)]),
    block([([index % 2 for index in range(1001)],
            [1 - index % 2 for index in range(1001)])]),
    block([([index % 1001 for index in range(1001)],
            [1000 - index % 1001 for index in range(1001)])]),
    block([([MAX_COEFFICIENT if index == 1000 else 0 for index in range(1001)],
            [MAX_COEFFICIENT if index == 0 else 0 for index in range(1001)])]),
])

suite.add_many("05_adversarial", [
    block([(all_same(MAX_DEGREE, MAX_COEFFICIENT),
            all_same(MAX_DEGREE, MAX_COEFFICIENT))]),
    block([([MAX_COEFFICIENT if index % 2 == 0 else 0 for index in range(MAX_DEGREE + 1)],
            [MAX_COEFFICIENT if index % 2 == 1 else 0 for index in range(MAX_DEGREE + 1)])]),
    block([(all_same(MAX_DEGREE, 1), all_same(MAX_DEGREE, MAX_COEFFICIENT))]),
    max_block(case_count=3),
])


def random_block(rng, count):
    polynomials = []
    for _ in range(4):
        degree = count
        polynomials.append(([rng.randrange(0, MAX_COEFFICIENT + 1) for _ in range(degree + 1)],
                            [rng.randrange(0, MAX_COEFFICIENT + 1) for _ in range(degree + 1)]))
    return block(polynomials)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for left_value in range(1, 4):
        for right_value in range(1, 4):
            yield f"n0a{left_value}b{right_value}", block([([left_value], [right_value])])
    for mask in range(16):
        if mask in (0, 6):
            continue
        left = [(mask >> 0) & 1, (mask >> 1) & 1]
        right = [(mask >> 2) & 1, (mask >> 3) & 1]
        yield f"n1m{mask}", block([(left, right)])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "max_all_1000", max_block())
suite.add("09_max_output", "max_all_999", max_block(value=999))

for label, text in [
    ("blank", "1\n\n0\n\n7 8\n"),
    ("spaces", "  1  \n  0 \n  7   8  \n"),
    ("tab", "1\t\n0\n7\t8\n"),
    ("crlf", "1\r\n0\r\n7 8\r\n"),
    ("around", "\n\n1\n0\n7 8\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

repeated = ([1, 2, 3, 4, 5], [5, 4, 3, 2, 1])
suite.add("11_state", "ten_same", block([repeated] * MAX_CASES))
suite.add("11_state", "mixed", block([([index % 7], [index % 5]) for index in range(20)]))
suite.add("11_state", "growing", block([(all_same(index, 1), all_same(index, 2))
                                        for index in range(1, 31)]))

suite.add_many("12_numeric", [
    block([(all_same(100, MAX_COEFFICIENT), all_same(100, MAX_COEFFICIENT))]),
    block([(all_same(MAX_DEGREE, MAX_COEFFICIENT), all_same(MAX_DEGREE, MAX_COEFFICIENT))] * 2),
    block([(all_same(MAX_DEGREE, MAX_COEFFICIENT), all_same(MAX_DEGREE, 1))]),
    block([(all_same(MAX_DEGREE, 1), all_same(MAX_DEGREE, 1))]),
])

suite.add("13_long_run", "mixed_max",
         block([(all_same(MAX_DEGREE, 1000 - index),
                 all_same(MAX_DEGREE, 1000 - (index + 1) % 10)) for index in range(MAX_CASES)]))
suite.add("14_extreme", "first_max_rest_999",
         block([(all_same(MAX_DEGREE, MAX_COEFFICIENT if index == 0 else 999),
                 all_same(MAX_DEGREE, MAX_COEFFICIENT if index == MAX_CASES - 1 else 999))
                for index in range(MAX_CASES)]))
suite.add("17_memory", "max_tables",
         block([([index % 1001 for index in range(MAX_DEGREE + 1)],
                 [MAX_COEFFICIENT - index % 1001 for index in range(MAX_DEGREE + 1)])]))

for label, text in [
    ("no_newline", "1\n0\n7 8"),
    ("leading_zeros", "01\n00\n0007 0008\n"),
    ("trailing_spaces", "1\n0\n7 8   "),
    ("crlf_no_newline", "1\r\n0\r\n7 8"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion",
           "Polynomial convolution is iterative and the statement exposes no nested or recursive structure.")
suite.skip("18_precision",
           "Every coefficient is an exact integer below 2^63; the statement has no floating-point arithmetic.")
suite.skip("19_collision",
           "The transform walks fixed index arrays and uses no hash container, so key clustering cannot occur.")
suite.skip("20_heuristic_trap",
           "The transform computes the exact convolution; there is no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
