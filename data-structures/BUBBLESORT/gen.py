#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n4\n3 2 1 4\n"
MODULO = 10000007
INT_MIN = -(2 ** 31)
INT_MAX = 2 ** 31 - 1


def inversion_count(values):
    count = len(values)
    if count < 2:
        return 0
    increasing = True
    decreasing = True
    for index in range(count - 1):
        if values[index] > values[index + 1]:
            increasing = False
        if values[index] <= values[index + 1]:
            decreasing = False
    if increasing:
        return 0
    if decreasing:
        return count * (count - 1) // 2
    total = 0
    width = 1
    work = list(values)
    while width < count:
        step = 2 * width
        for low in range(0, count, step):
            middle = min(low + width, count)
            high = min(low + step, count)
            if middle >= high:
                continue
            left = work[low:middle]
            right = work[middle:high]
            for value in right:
                total += len(left) - bisect_right(left, value)
            work[low:high] = sorted(left + right)
        width = step
    return total


def brute(values):
    return sum(1 for first in range(len(values))
               for second in range(first + 1, len(values))
               if values[first] > values[second])


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(0, 9)
    values = [generator.randint(-3, 3) for _ in range(count)]
    assert inversion_count(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for case in range(1, int(tokens[0]) + 1):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(f"Case {case}: {inversion_count(values) % MODULO}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261210)
MAX_CASES = [[generator.randint(INT_MIN, INT_MAX) for _ in range(10000)]
             for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([list(range(9999, -1, -1))] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BUBBLESORT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[0]]),
    document([[INT_MIN]]),
    document([[1, 2]]),
    document([[2, 1]]),
    document([[5, 5]]),
    document([[-1, 0, 1]]),
])
suite.add_many("03_boundary", [
    document([[INT_MAX, INT_MIN]]),
    document([[INT_MIN, INT_MAX]]),
    document([[INT_MAX] * 10000]),
    document([[INT_MIN] * 10000]),
    document([list(range(10000))]),
    document([list(range(9999, -1, -1))]),
])
suite.add_many("04_structured", [
    document([[0, 1, 0, 1, 0, 1]]),
    document([[1, 0] * 500]),
    document([[0, 0, 1, 1, 2, 2, 3, 3]]),
    document([list(range(1000)) + list(range(1000, 0, -1))]),
    document([[index % 7 for index in range(1000)]]),
    document([[index // 10 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([list(range(9998, -1, -1))]),
    document([[1, 0] * 5000]),
    document([list(range(5000, 10000)) + list(range(5000))]),
    document([[0] * 9999 + [INT_MIN]]),
])
suite.random_cases(lambda rng, count: document(
    [[rng.choice([rng.randint(INT_MIN, INT_MAX), rng.randint(-5, 5)])
      for _ in range(rng.randint(1, 60))] for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    blocks = []
    for length in range(1, 5):
        blocks += [list(item) for item in itertools.product(range(3), repeat=length)]
    blocks += [list(item) for item in itertools.permutations(range(4))]
    for index in range(0, len(blocks), 10):
        yield f"g{index:03d}", document(blocks[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "reverse_max_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "2\n\n1\n7\n\n2\n9 8\n",
    "1\n5\n1\t2\t3\t4\t5\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[5, 4, 3, 2, 1]] * 20),
])
suite.add_many("12_numeric", [
    document([[INT_MAX, INT_MIN, INT_MAX, INT_MIN]]),
    document([[INT_MIN, INT_MAX, 0, -1, 1]]),
    document([[INT_MAX] * 500 + [INT_MIN] * 500]),
])
suite.add("13_long_run", "sorted_max_cases",
          document([list(range(10000))] * 100))
suite.add("14_extreme", "extreme_mixed_cases",
          document([[INT_MAX, INT_MIN, 0] * 3333 + [INT_MAX]] * 100))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.add("15_envelope", "leading_zeros", "1\n3\n007 010 -0002\n")
suite.add("15_envelope", "plus_signs", "1\n3\n+5 +4 -3\n")
suite.add("15_envelope", "crlf", "2\r\n2\r\n2 1\r\n1\r\n5\r\n")
suite.skip("16_recursion", "merge sort recurses at most 14 levels for N <= 10000")
suite.skip("17_memory", "two N-element 64-bit buffers, 160 KB at N = 10000")
suite.skip("18_precision", "the inversion total is below 5e7 and exact in 64-bit integers")
suite.skip("19_collision", "the algorithm compares values directly and never hashes a key")
suite.skip("20_heuristic_trap", "merge sort counts every inversion exactly, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
