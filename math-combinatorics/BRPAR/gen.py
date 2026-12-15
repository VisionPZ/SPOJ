#!/usr/bin/env python3
import itertools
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

MOD = 1000000007
SAMPLE = "3\n1 4\n2 2 2\n3 1 2 3\n"

FACT = [math.factorial(value) for value in range(2001)]


def formula(values):
    total = sum(values)
    denominator = FACT[total + 1]
    for pairs in values:
        denominator *= FACT[pairs]
    return FACT[2 * total] // denominator % MOD


def is_correct(word):
    stack = []
    for opening, bracket_type in word:
        if opening:
            stack.append(bracket_type)
        elif not stack or stack.pop() != bracket_type:
            return False
    return not stack


def brute(values):
    tokens = []
    for bracket_type, pairs in enumerate(values):
        tokens += [(True, bracket_type)] * pairs
        tokens += [(False, bracket_type)] * pairs
    return sum(1 for word in set(itertools.permutations(tokens)) if is_correct(word))


for trial in range(80):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 2)
    values = [generator.randint(1, 2) for _ in range(count)]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        types = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(types)]
        position += types
        lines.append(str(formula(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "14\n84\n7920\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)} " + " ".join(map(str, values)) + "\n"
    return text


MAX_INPUT = document([[10] * 100] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

chosen = []
for case in [[pairs] for pairs in range(1, 1001)] + [[pairs, 1] for pairs in range(1, 1000)]:
    if len(str(formula(case))) == 9:
        chosen.append(case)
        if len(chosen) == 1000:
            break
MAX_OUTPUT = document(chosen)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 10000

suite = Suite("BRPAR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 1]]),
    document([[1], [1]]),
    document([[2]]),
])
suite.add_many("03_boundary", [
    document([[1000]]),
    document([[1] * 100]),
    document([[10] * 100]),
])
suite.add_many("04_structured", [
    document([list(range(1, 45))]),
    document([list(range(44, 0, -1))]),
    document([[index % 2 + 1 for index in range(100)]]),
])
suite.add_many("05_adversarial", [
    document([[1] * 99 + [901]]),
    document([[901] + [1] * 99]),
    document([[500, 500]]),
])


def random_block(generator, count):
    cases = []
    for _ in range(count):
        types = generator.randint(1, 100)
        values = [1] * types
        for _ in range(generator.randint(0, 1000 - types)):
            values[generator.randrange(types)] += 1
        cases.append(values)
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[pairs] for pairs in range(1, 9)]
    cases += [[a, b] for a in range(1, 5) for b in range(1, 5)]
    cases += [[a, b, c] for a in range(1, 4) for b in range(1, 4) for c in range(1, 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_types", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "every_line_nine_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1   4 \n 3\t1 2 3 \n",
    "\n\n2\n1 4\n\n3 1 2 3\n\n",
])
suite.add_many("11_state", [
    document([[2, 1], [2, 1]]),
    document([[1, 2], [2, 1]]),
    document([[2, 2, 2], [2, 2, 2]]),
])
suite.add_many("12_numeric", [
    document([[1000], [999]]),
    document([[500, 500], [501, 499]]),
    document([[2] * 100]),
])
suite.add("13_long_run", "thousand_max_cases", document([[1000]] * 1000))
suite.add("14_extreme", "combined_maxima", document([[10] * 100] * 999 + [[1000]]))
suite.add("15_envelope", "no_final_newline", "1\n1 4", raw=True)
suite.add_many("15_envelope", [
    "1\t1\t4\n",
    "1\r\n1 4\r\n",
    "2\n1 4\n3 1 2 3",
])
suite.skip("16_recursion", "the solution is an iterative factorial table with no recursion")
suite.skip("17_memory", "the whole state is a 2001-entry factorial table")
suite.skip("18_precision", "products of residues below 10^9+7 are exact in signed 64-bit")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the closed form is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
