#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "11 + 11\n988726 - 978625\n12 * 41\n1124 / 1112\n13 * 33\n15 / 16\n"
SAMPLE_OUTPUT = ("11 + 11 = 12\n988726 - 978625 = 919111\n12 * 41 = 42\n"
                 "1124 / 1112 = 1112\n13 * 33 = 39\n15 / 16 = 10\n")
MAX_SIGNED = 2 ** 63 - 1
LINE_PATTERN = re.compile(r"(\d+)\s*([+\-*/])\s*(\d+)")


def decode(encoded):
    digits = "".join(encoded[index + 1] * int(encoded[index])
                    for index in range(0, len(encoded) - 1, 2))
    return int(digits or "0")


def encode(value):
    parts = []
    for match in re.finditer(r"(.)\1*", str(value)):
        run = len(match.group(0))
        while run > 0:
            chunk = min(run, 9)
            parts.append(f"{chunk}{match.group(1)}")
            run -= chunk
    return "".join(parts)


def evaluate(first, operation, second):
    left = decode(first)
    right = decode(second)
    if operation == "+":
        return left + right
    if operation == "-":
        return left - right
    if operation == "*":
        return left * right
    return left // right


def oracle(text):
    lines = []
    for line in text.splitlines():
        match = LINE_PATTERN.search(line)
        if not match:
            continue
        first, operation, second = match.groups()
        result = encode(evaluate(first, operation, second))
        lines.append(f"{first} {operation} {second} = {result}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT
for value in (0, 1, 9, 10, 99, 111, 1234567890, MAX_SIGNED,
              1111111111111111111, 9090909090909090909):
    assert decode(encode(value)) == value, value
assert encode(44455) == "3425"
assert encode(11) == "21"
assert encode(42) == "1412"
assert encode(111111111111111) == "9161"


def expression(left, right, operation):
    return f"{encode(left)} {operation} {encode(right)}"


def document(lines):
    return "\n".join(lines) + "\n"


OPERATIONS = ["+", "-", "*", "/"]


def random_expression(rng):
    operation = rng.choice(OPERATIONS)
    if operation == "*":
        left = rng.randint(0, 10 ** rng.randint(1, 9))
        right = rng.randint(0, 10 ** rng.randint(1, 9))
    elif operation == "+":
        left = rng.randint(0, MAX_SIGNED // 2)
        right = rng.randint(0, MAX_SIGNED // 2)
    elif operation == "-":
        left = rng.randint(0, MAX_SIGNED)
        right = rng.randint(0, left)
    else:
        left = rng.randint(0, MAX_SIGNED)
        right = rng.randint(1, MAX_SIGNED)
    return expression(left, right, operation)


LONG_VALUE = 9090909090909090909
LONG_OPERAND = encode(LONG_VALUE)
MAX_LINES = 20000
MAX_INPUT = document([f"{LONG_OPERAND} / {LONG_OPERAND}"] * MAX_LINES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([f"{LONG_OPERAND} - 10"] * MAX_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RLM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["10 + 10"]),
    document(["10 * 10"]),
    document(["11 / 11"]),
    document(["10 - 10"]),
    document(["10 / 11"]),
])
suite.add_many("03_boundary", [
    document([expression(MAX_SIGNED, 0, "+")]),
    document([expression(MAX_SIGNED, MAX_SIGNED, "-")]),
    document([expression(MAX_SIGNED, 1, "*")]),
    document([expression(MAX_SIGNED, MAX_SIGNED, "/")]),
    document([expression(0, 1, "+")]),
])
suite.add_many("04_structured", [
    document([expression(1111111111111111111, 1, "*")]),
    document([expression(999999999, 999999999, "*")]),
    document([expression(int("9" * 18), 1, "/")]),
    document([expression(1010101010101010101, 1010101010101010101, "-")]),
])
suite.add_many("05_adversarial", [
    document([expression(MAX_SIGNED, 1, "/")]),
    document([expression(1, MAX_SIGNED, "/")]),
    document([expression(MAX_SIGNED // 2, 2, "+")]),
    document([expression(1111111111111111111, 9, "/")]),
    document([expression(MAX_SIGNED, 3, "-")]),
])

suite.random_cases(lambda rng, count: document(
    [random_expression(rng) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [expression(a, b, op)
             for op in ("+", "*")
             for a in range(0, 5) for b in range(0, 5)]
    cases += [expression(a, b, "-")
              for a in range(0, 5) for b in range(0, 5) if a >= b]
    cases += [expression(a, b, "/")
              for a in range(0, 5) for b in range(1, 5)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "long_division", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_subtraction", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  11 + 11  \n",
    "\t11\t+\t11\t\n",
    "11 + 11\r\n12 * 41\r\n",
    "\n11 + 11\n\n12 * 41\n\n",
    "11+11\n",
])
suite.add_many("11_state", [
    document(["11 + 11", "11 + 11", "11 + 11"]),
    document(["12 * 41", "11 + 11", "12 * 41", "11 + 11"]),
    document(["1112 / 1112", "1112 / 1112"]),
])
suite.add_many("12_numeric", [
    document([expression(MAX_SIGNED, 2, "/")]),
    document([expression(MAX_SIGNED - 1, 1, "+")]),
    document([expression(MAX_SIGNED, 1, "-")]),
    document([expression(2 ** 61, 2, "*")]),
    document([expression(999999999999999999, 9, "*")]),
])
suite.add("13_long_run", "mixed_run", document(
    [expression((index * 7919) % MAX_SIGNED, index % 7 + 1, "*")
     for index in range(1, 12001)]))
suite.add("14_extreme", "combined_maxima", document(
    [expression(MAX_SIGNED - index, index % 13 + 1, "/")
     for index in range(1, 15001)]))
suite.add_many("15_envelope", [
    "11 + 11\n988726 - 978625",
    "11\t+\t11\n12\t*\t41\n",
    "13 * 33\r\n15 / 16\r\n",
    "011 + 11\n",
])
suite.add("15_envelope", "no_trailing_newline", "13 * 33", raw=True)
suite.skip("16_recursion", "the calculator is a flat loop over input lines, "
                           "with no recursive call")
suite.skip("17_memory", "one input line and one encoded result are held at a "
                        "time, with no large table")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer arithmetic "
                           "with no rounding")
suite.skip("19_collision", "no hash container is used; the arithmetic is exact")
suite.skip("20_heuristic_trap", "the arithmetic is exact and the greedy "
                                "encoding rule is fixed by the statement")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
