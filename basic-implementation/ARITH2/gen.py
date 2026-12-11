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

SAMPLE = ("4\n\n1 + 1 * 2 =\n\n29 / 5 =\n\n103 * 103 * 5 =\n\n"
          "50 * 40 * 250 + 791 =\n")

HAND = {
    "1 + 1 * 2 =": "4",
    "29 / 5 =": "5",
    "103 * 103 * 5 =": "53045",
    "50 * 40 * 250 + 791 =": "500791",
    "100 / 7 * 7 =": "98",
    "2 * 3 + 4 =": "10",
    "0 / 9 =": "0",
    "9 / 9 + 9 =": "10",
}


def evaluate(tokens, index):
    value = int(tokens[index])
    index += 1
    while tokens[index] != "=":
        operator = tokens[index]
        operand = int(tokens[index + 1])
        index += 2
        if operator == "+":
            value += operand
        elif operator == "-":
            value -= operand
        elif operator == "*":
            value *= operand
        else:
            value //= operand
    return value, index + 1


def oracle(text):
    tokens = re.findall(r"\d+|[+\-*/=]", text)
    results = []
    index = 1
    for _ in range(int(tokens[0])):
        value, index = evaluate(tokens, index)
        results.append(str(value))
    return "\n".join(results) + "\n"


for expression, expected in HAND.items():
    tokens = re.findall(r"\d+|[+\-*/=]", expression)
    assert str(evaluate(tokens, 0)[0]) == expected, expression

assert oracle(SAMPLE) == "4\n5\n53045\n500791\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"\n{case}\n" for case in cases)


def random_expression(rng):
    value = rng.randint(0, 50)
    parts = [str(value)]
    for _ in range(rng.randint(0, 6)):
        operator = rng.choice("+-*/")
        if operator == "/":
            operand = rng.randint(1, 10)
        elif operator == "-":
            operand = rng.randint(0, value)
        elif operator == "*":
            operand = rng.randint(0, 5)
        else:
            operand = rng.randint(0, 50)
        if operator == "+":
            value += operand
        elif operator == "-":
            value -= operand
        elif operator == "*":
            value *= operand
        else:
            value //= operand
        parts.extend([operator, str(operand)])
    return " ".join(parts) + " ="


generator = random.Random(20261210)
MAX_INPUT_CASES = []
for _ in range(1000):
    left = generator.randint(100000000, 999999999)
    middle = generator.randint(100000000, 999999999)
    MAX_INPUT_CASES.append(
        f"{left} * {middle} + {generator.randint(0, 999999999)} - "
        f"{generator.randint(0, 999999)} / {generator.randint(1, 999)} =")
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([f"{generator.randint(500000000, 999999999)} * "
                       f"{generator.randint(500000000, 999999999)} ="
                       for _ in range(1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ARITH2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["0 ="]),
    document(["5 ="]),
    document(["1 + 1 ="]),
    document(["0 * 5 ="]),
    document(["7 / 2 ="]),
])
suite.add_many("03_boundary", [
    document(["9223372036854775807 ="]),
    document(["9223372036854775800 + 7 ="]),
    document(["1000000000000000000 * 9 ="]),
    document(["0 - 0 ="]),
])
suite.add_many("04_structured", [
    document(["1 + 2 + 3 + 4 + 5 ="]),
    document(["5 * 4 * 3 * 2 * 1 ="]),
    document(["100 - 1 - 2 - 3 ="]),
    document(["1000 / 2 / 5 / 10 ="]),
    document(["1 + 1 * 1 + 1 * 1 ="]),
])
suite.add_many("05_adversarial", [
    document(["1 + 2 * 3 - 4 / 2 ="]),
    document(["9 / 2 * 2 ="]),
    document(["1 * 1 * 1 * 1 / 1 ="]),
    document(["100 - 50 - 25 - 25 ="]),
])
suite.random_cases(lambda rng, count: document(
    [random_expression(rng) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for left in range(0, 4):
        for operator in "+-*/":
            for right in range(0, 4):
                if operator == "/" and right == 0:
                    continue
                if operator == "-" and right > left:
                    continue
                cases.append(f"{left} {operator} {right} =")
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_chains", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_products", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "2\n\n1+1*2=\n\n29/5=\n",
    SAMPLE.replace("\n", "\r\n"),
    "1\n\n  7   *   6   =  \n",
])
suite.add_many("11_state", [
    document(["1 + 2 =", "1 + 2 ="]),
    document(["1 + 2 =", "2 + 1 ="]),
])
suite.add_many("12_numeric", [
    document(["9223372036854775807 - 9223372036854775807 ="]),
    document(["999999999999999999 * 9 ="]),
    document(["1 / 9223372036854775807 ="]),
])
suite.add("13_long_run", "five_hundred_pairs",
          document(["1 + 1 ="] * 500))
suite.add("14_extreme", "alternating", document(
    ["9223372036854775807 - 1 ="] * 50 + ["0 + 0 ="] * 50))
suite.add_many("15_envelope", [
    " 1 \n\n 2 \t+\t 3 = \n",
    "1\n\n2+3=",
])
suite.skip("16_recursion", "the evaluator is a single left-to-right loop")
suite.skip("17_memory", "one accumulator holds the whole state")
suite.add_many("18_precision", [
    document(["17 / 2 ="]),
    document(["999999999 / 1000000000 ="]),
    document(["15 / 5 ="]),
])
suite.skip("19_collision", "no hashing or keyed lookup is used")
suite.add_many("20_heuristic_trap", [
    document(["2 * 3 + 4 ="]),
    document(["2 + 3 * 4 ="]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
