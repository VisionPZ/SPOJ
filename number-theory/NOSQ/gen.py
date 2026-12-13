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

LIMIT = 100000
SAMPLE = "3\n10 40 3\n1 100 4\n1 100000 7\n"

SQUARE_FREE = [True] * (LIMIT + 1)
SQUARE_FREE[0] = False
for base in range(2, int(LIMIT ** 0.5) + 1):
    square = base * base
    for multiple in range(square, LIMIT + 1, square):
        SQUARE_FREE[multiple] = False

MASKS = [0] * (LIMIT + 1)
PREFIX = [[0] * (LIMIT + 1) for _ in range(10)]
for value in range(1, LIMIT + 1):
    rest = value
    mask = 0
    while rest > 0:
        mask |= 1 << (rest % 10)
        rest //= 10
    MASKS[value] = mask
    for digit in range(10):
        PREFIX[digit][value] = PREFIX[digit][value - 1] + (
            1 if SQUARE_FREE[value] and ((mask >> digit) & 1) else 0)


def count(low, high, digit):
    return PREFIX[digit][high] - PREFIX[digit][low - 1]


def oracle(text):
    tokens = text.split()
    cases = int(tokens[0])
    position = 1
    lines = []
    for _ in range(cases):
        low = int(tokens[position])
        high = int(tokens[position + 1])
        digit = int(tokens[position + 2])
        position += 3
        lines.append(str(count(low, high, digit)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "10\n9\n26318\n"


def document(cases):
    text = f"{len(cases)}\n"
    for low, high, digit in cases:
        text += f"{low} {high} {digit}\n"
    return text


for _low, _high, _digit in [(1, 1, 1), (4, 4, 4), (25, 25, 5), (100000, 100000, 9)]:
    assert 0 <= count(_low, _high, _digit) <= _high - _low + 1

BEST_DIGIT = max(range(10), key=lambda digit: PREFIX[digit][LIMIT])
MAX_INPUT = document([(LIMIT, LIMIT, 9)] * 20000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT, BEST_DIGIT)] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NOSQ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 1, 0)]),
    document([(1, 2, 0)]),
    document([(2, 2, 2)]),
])
suite.add_many("03_boundary", [
    document([(1, LIMIT, 0)]),
    document([(LIMIT, LIMIT, 9)]),
    document([(99999, 99999, 9)]),
    document([(1, 4, 4)]),
    document([(LIMIT - 1, LIMIT, 0)]),
])
suite.add_many("04_structured", [
    document([(1, bound, digit) for bound in (10, 100, 1000, 10000, LIMIT) for digit in (0, 1, 9)]),
    document([(1, LIMIT, digit) for digit in range(9, -1, -1)]),
    document([(value, value, value % 10) for value in (9, 10, 99, 100, 999, 1000, 9999, 10000)]),
])
suite.add_many("05_adversarial", [
    document([(4, 4, 4), (8, 8, 8), (9, 9, 9), (16, 16, 6), (25, 25, 5), (36, 36, 6)]),
    document([(2, 3, 0), (1, 9, 0), (1, 9, 1), (10, 10, 0)]),
    document([(1, LIMIT, 0), (1, LIMIT, 1), (1, LIMIT, BEST_DIGIT)]),
])

suite.random_cases(lambda rng, count_: document([
    (lambda low: (low, rng.randint(low, LIMIT), rng.randint(0, 9)))(rng.randint(1, LIMIT))
    for _ in range(count_)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(low, high, digit)
             for low in range(1, 9)
             for high in range(low, 9)
             for digit in range(4)]
    for index in range(0, len(cases), 24):
        yield f"g{index:03d}", document(cases[index:index + 24])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_max_ranges", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 10  40  3 \n 1 100 4 \n 1 100000 7 \n",
    "3\r\n10 40 3\r\n1 100 4\r\n1 100000 7\r\n",
    "3\n10\t40\t3\n1\t100\t4\n1\t100000\t7\n",
])
suite.add_many("11_state", [
    document([(10, 40, 3), (10, 40, 3)]),
    document([(10, 40, 3), (40, 10 + 30, 3)]),
    document([(1, LIMIT, 7), (1, LIMIT, 7), (1, LIMIT, 9)]),
])
suite.add("12_numeric", "largest_values", document([
    (LIMIT, LIMIT, 0), (1, 1, 1), (99999, LIMIT, 9), (1, LIMIT, 0)]))
suite.add("13_long_run", "twenty_thousand_repeats", document([(LIMIT, LIMIT, 8)] * 20000))
suite.add("14_extreme", "combined_maxima", document(
    [(1, LIMIT, 9), (1, LIMIT, 0), (LIMIT, LIMIT, 9), (LIMIT, LIMIT, 0)] * 100))
suite.add("15_envelope", "no_final_newline", "3\n10 40 3\n1 100 4\n1 100000 7", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n010 040 3\n001 100 4\n0001 100000 7\n")
suite.skip("16_recursion", "the solution is a flat loop over at most 100000 values, with no recursion")
suite.skip("17_memory", "the only allocation is one fixed 4 MB prefix table, independent of input")
suite.skip("18_precision", "all counts are at most 100000 and fit exactly in 32-bit integers")
suite.skip("19_collision", "no hashing or keyed container is used, only direct indexing by digit")
suite.skip("20_heuristic_trap", "the digit and square-free filters are combined by exact prefix sums")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
