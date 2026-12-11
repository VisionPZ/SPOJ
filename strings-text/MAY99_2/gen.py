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

SAMPLE = "5\n10\n4\n16\n17\n31\n"
LETTERS = "manku"
LIMIT = 10 ** 18

sequence = []
frontier = [letter for letter in LETTERS]
sequence.extend(frontier)
while len(sequence) < 5000:
    frontier = [word + letter for word in frontier for letter in LETTERS]
    sequence.extend(frontier)


def formula(n):
    block = 5
    length = 1
    while n > block:
        n -= block
        block *= 5
        length += 1
    index = n - 1
    digits = []
    for _ in range(length):
        digits.append(LETTERS[index % 5])
        index //= 5
    return ''.join(reversed(digits))


for n in range(1, len(sequence) + 1):
    assert formula(n) == sequence[n - 1], n


def oracle(text):
    return "\n".join(formula(int(token)) for token in text.split()[1:]) + "\n"


assert oracle(SAMPLE) == "mu\nk\nnm\nna\nmmm\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(100)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAY99_2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([5]),
    document([6]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([12345]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document([sum(5 ** power for power in range(1, level + 1)) for level in range(1, 20)]),
    document([5 ** power for power in range(1, 27)]),
    document([5 ** power + 1 for power in range(1, 26)]),
])
suite.add_many("05_adversarial", [
    document([LIMIT] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 501, 50):
        yield f"g{start:03d}", document(list(range(start, start + 50)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10 \n",
    "1\r\n10\r\n",
])
suite.add("12_numeric", "largest_value", document([LIMIT, LIMIT - 1, 1]))
suite.add("13_long_run", "many_values", document([LIMIT // 2] * 100))
suite.add("14_extreme", "combined_maxima", document([LIMIT - 2] * 100))
suite.add("15_envelope", "no_final_newline", "1\n10", raw=True)
suite.add("15_envelope", "tabs", "1\t10\n")
suite.skip("11_state", "each rank is an independent conversion")
suite.skip("16_recursion", "the block walk is a loop")
suite.skip("17_memory", "a few 64-bit scalars")
suite.skip("18_precision", "ranks below 10^18 are exact in 64-bit integers")
suite.skip("19_collision", "no hashing is used anywhere in this conversion")
suite.skip("20_heuristic_trap", "the base-5 decomposition is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
