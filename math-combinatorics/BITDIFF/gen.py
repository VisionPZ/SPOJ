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

MOD = 10000007
MASK32 = 0xFFFFFFFF
SAMPLE = "1\n4\n3 2 1 4\n"


def answer(values):
    count = len(values)
    if count < 2:
        return 0
    if min(values) == max(values):
        return 0
    total = 0
    for bit in range(32):
        mask = 1 << bit
        ones = 0
        for value in values:
            if value & mask:
                ones += 1
        total += 2 * ones * (count - ones)
    return total % MOD


def brute(values):
    total = 0
    for first in range(len(values)):
        for second in range(len(values)):
            if first != second:
                total += ((values[first] ^ values[second]) & MASK32).bit_count()
    return total % MOD


for trial in range(200):
    generator = random.Random(7300 + trial)
    size = generator.randint(1, 6)
    values = [generator.randint(-2**31, 2**31 - 1) for _ in range(size)]
    assert answer(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for index in range(1, case_count + 1):
        count = int(tokens[position])
        position += 1
        values = [int(token) for token in tokens[position:position + count]]
        position += count
        lines.append(f"Case {index}: {answer(values)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 22\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261214)
MAX_INPUT = document([[-2147483648] * 10000] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

output_cases = []
while len(output_cases) < 100:
    values = [generator.getrandbits(32) - 2**31 for _ in range(1000)]
    if 1000000 <= answer(values) < 10000000:
        output_cases.append(values)
MAX_OUTPUT = document(output_cases)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 1692

suite = Suite("BITDIFF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[-2147483648]]),
    document([[2147483647]]),
    document([[1, 1]]),
    document([[0, 2147483647]]),
])
suite.add_many("03_boundary", [
    document([[0] * 10000]),
    document([[-1] * 10000]),
    document([[2147483647] * 10000]),
    document([[-2147483648, 2147483647, 0]]),
])
suite.add_many("04_structured", [
    document([list(range(1000))]),
    document([list(range(999, -1, -1))]),
    document([[index % 7 for index in range(1000)]]),
    document([[5] * 1000]),
    document([[index % 2 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[0] * 5000 + [-1] * 5000]),
    document([[0, -1] * 5000]),
    document([[0] * 5000 + [2147483647] * 5000]),
    document([list(range(10000))]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, count)):
        size = rng.randint(1, 200)
        cases.append([rng.randint(-2**31, 2**31 - 1) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in (1, 2, 3):
        block = [[]]
        for _ in range(size):
            block = [prefix + [value] for prefix in block for value in range(4)]
        cases.extend(block)
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_long_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n3 2 1\r\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[0, -1], [-1, 0]]),
    document([[7], [7], [7]]),
])
suite.add_many("12_numeric", [
    document([[-2147483648, 2147483647]]),
    document([[2147483647] * 5000 + [-2147483648] * 5000]),
    document([[46341, -46341, 10000007, -10000007]]),
])
LONG_RUN = document([
    [generator.randint(-2**31, 2**31 - 1) for _ in range(10000)]
    for _ in range(100)
])
suite.add("13_long_run", "hundred_random_max_cases", LONG_RUN)
EXTREME = document([[1000000 + index] * 10000 for index in range(100)])
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.add("15_envelope", "leading_zeros", "1\n2\n007 -007\n")
suite.skip("16_recursion", "the algorithm is a flat bit loop with no recursive calls")
suite.skip("17_memory", "only 32 counters and one value are stored, so memory is constant")
precision_values = [value for index in range(5000) for value in (index, -1 - index)]
assert answer(precision_values) == 1600000000 % MOD
suite.add("18_precision", "just_below_modulus", document([precision_values]))
suite.skip("19_collision", "no hash table or keyed structure is used at all")
suite.skip("20_heuristic_trap", "the per-bit counting formula is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
