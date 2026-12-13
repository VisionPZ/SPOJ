#!/usr/bin/env python3
import io
import itertools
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

MAX_TEST_CASES = 25
MAX_OPS = 100000
MAX_SIZE = 100000

SAMPLE = """2
6
A 10
A 5
Q
A 100
R
Q
6
A 5
Q
R
Q
R
R
"""

SAMPLE_OUTPUT = """Case 1:
10
10
Case 2:
5
Empty
"""


def oracle(text):
    lines = (line.split() for line in io.StringIO(text))
    lines = (parts for parts in lines if parts)
    output = []
    case_count = int(next(lines)[0])
    for case_index in range(1, case_count + 1):
        operation_count = int(next(lines)[0])
        maxima = []
        output.append(f"Case {case_index}:")
        for _ in range(operation_count):
            parts = next(lines)
            kind = parts[0]
            if kind == "A":
                value = int(parts[1])
                if maxima and maxima[-1] > value:
                    maxima.append(maxima[-1])
                else:
                    maxima.append(value)
            elif kind == "R":
                if maxima:
                    maxima.pop()
            else:
                output.append(str(maxima[-1]) if maxima else "Empty")
    return "\n".join(output) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(cases):
    text = f"{len(cases)}\n"
    for operations in cases:
        text += f"{len(operations)}\n"
        text += "".join(operations)
    return text


def pushes(count, size=MAX_SIZE):
    return [f"A {size}\n"] * count


def pops(count):
    return ["R\n"] * count


def queries(count):
    return ["Q\n"] * count


MAX_INPUT_CASES = [pushes(MAX_OPS) for _ in range(MAX_TEST_CASES)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [pushes(1) + queries(MAX_OPS - 1) for _ in range(MAX_TEST_CASES)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CMG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([["Q\n"]]),
    document([["A 1\n", "Q\n"]]),
    document([["A 100000\n", "Q\n"]]),
    document([["R\n", "Q\n"]]),
    document([["A 5\n", "R\n", "R\n", "Q\n"]]),
    document([["A 5\n", "Q\n", "R\n", "Q\n"]]),
])

suite.add_many("03_boundary", [
    document([pushes(100000, 1)]),
    document([queries(100000)]),
    document([pushes(10) + queries(99990)]),
    document([pushes(50000, 1) + pops(50000) + queries(3)]),
])

suite.add_many("04_structured", [
    document([[f"A {index % 100000 + 1}\n" for index in range(50000)] + queries(50000)]),
    document([[f"A {100000 - index}\n" for index in range(50000)] + queries(50000)]),
    document([["A 7\n"] * 50000 + queries(50000)]),
    document([["A 1\n", "A 2\n", "R\n", "A 3\n", "Q\n", "R\n", "Q\n", "R\n", "Q\n"]]),
    document([["A 1\n", "A 2\n", "A 3\n", "A 4\n", "R\n", "R\n", "Q\n", "Q\n"]]),
])

suite.add_many("05_adversarial", [
    document([["A 1\n", "A 100000\n", "R\n", "Q\n"] * 1000]),
    document([pops(100000)]),
    document([["A 100000\n", "R\n"] * 50000]),
    document([["A 100000\n", "A 1\n", "Q\n", "R\n", "Q\n", "R\n", "Q\n"] * 100]),
])

suite.add("08_max_input", "twenty_five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "queries_after_single_push", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1 \n 3 \n A  10 \n Q \n R \n",
    "1\r\n2\r\nA\t5\r\nQ\r\n",
    "1\n2\nA   100000\nQ\n",
    "\n\n1\n\n2\nA 4\n\nQ\n\n",
])

suite.add_many("11_state", [
    document([["A 5\n", "Q\n"], ["A 5\n", "Q\n"]]),
    document([["A 5\n", "Q\n"], ["A 7\n", "Q\n"]]),
    document([["A 5\n", "A 3\n", "Q\n"], ["Q\n"]]),
    document([["A 9\n", "R\n"], ["A 2\n", "Q\n"]]),
])

suite.add_many("12_numeric", [
    document([pushes(1000) + queries(1000)]),
    document([["A 1\n", "A 100000\n"] * 100 + queries(500)]),
    document([[f"A {value}\n" for value in (1, 99999, 100000, 2, 99998)] + queries(5)]),
    document([["A 99999\n"] * 500 + ["A 100000\n"] * 500 + ["Q\n"] * 500]),
])

suite.add("13_long_run", "push_half_pop_half", document([pushes(50000) + pops(50000)]))

EXTREME_CASE = pushes(40000) + queries(20000) + pops(20000) + queries(20000)
suite.add("14_extreme", "three_combined_max_cases", document([EXTREME_CASE] * 3))

suite.add("15_envelope", "no_final_newline", "1\n3\nA 10\nQ\nR", raw=True)
suite.add_many("15_envelope", [
    "1\n3\nA\t10\nQ\nR\n",
    "1\r\n3\r\nA 10\r\nQ\r\nR\r\n",
    "  1  \n  2  \n  A   100000  \n  Q  \n",
])

suite.add_many("17_memory", [
    document([pushes(100000)]),
    document([pushes(50000) + queries(50000)]),
    document([pushes(20000), pushes(20000), pushes(20000)]),
])

suite.skip("16_recursion", "the solution uses an explicit array stack, so recursion depth is never a factor")

suite.add_many("20_heuristic_trap", [
    document([["A 5\n", "A 3\n", "R\n", "Q\n"]]),
    document([["A 5\n", "Q\n", "R\n", "R\n", "Q\n"]]),
    document([["A 1\n", "A 5\n", "A 3\n", "R\n", "Q\n", "R\n", "Q\n"]]),
    document([["A 5\n", "A 5\n", "R\n", "Q\n"]]),
])


def exhaustive_blocks():
    alphabet = [["A 1\n"], ["A 2\n"], ["R\n"], ["Q\n"]]
    sequences = []
    for length in range(1, 5):
        for combo in itertools.product(range(4), repeat=length):
            sequences.append([op for index in combo for op in alphabet[index]])
    for start in range(0, len(sequences), 20):
        yield f"g{start:03d}", document(sequences[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)


def random_document(rng, count):
    cases = []
    for _ in range(rng.randint(1, 3)):
        operations = []
        for _ in range(rng.randint(1, 60)):
            roll = rng.random()
            if roll < 0.45:
                operations.append(f"A {rng.randint(1, MAX_SIZE)}\n")
            elif roll < 0.75:
                operations.append("R\n")
            else:
                operations.append("Q\n")
        cases.append(operations)
    return document(cases)


suite.random_cases(random_document, seeds=32)
suite.skip("18_precision", "mango sizes are exact integers up to 100000, so no rounding or overflow is possible")
suite.skip("19_collision", "the stack stores plain integers with no hashing or key clustering")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
