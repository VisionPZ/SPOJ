#!/usr/bin/env python3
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

SAMPLE = ("13 3 5 7 9 20 25 30 40 55 56 57 60 62\n"
          "11 1 4 7 11 14 25 44 47 55 57 100\n"
          "4 -5 100 1000 1005\n3 -12 1000 1001\n0\n")


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        first_count = int(tokens[position])
        position += 1
        if first_count == 0:
            break
        first = [int(tokens[position + offset]) for offset in range(first_count)]
        position += first_count
        second_count = int(tokens[position])
        position += 1
        second = [int(tokens[position + offset]) for offset in range(second_count)]
        position += second_count
        cases.append((first, second))
    return cases


def oracle_one(first, second):
    total = 0
    first_sum = 0
    second_sum = 0
    first_index = 0
    second_index = 0
    while first_index < len(first) and second_index < len(second):
        if first[first_index] < second[second_index]:
            first_sum += first[first_index]
            first_index += 1
        elif second[second_index] < first[first_index]:
            second_sum += second[second_index]
            second_index += 1
        else:
            total += max(first_sum, second_sum) + first[first_index]
            first_sum = second_sum = 0
            first_index += 1
            second_index += 1
    total += max(first_sum + sum(first[first_index:]),
                 second_sum + sum(second[second_index:]))
    return total


def brute_one(first, second):
    common = sorted(set(first) & set(second))
    first_index = {value: index for index, value in enumerate(first)}
    second_index = {value: index for index, value in enumerate(second)}
    best = -10 ** 18
    for choice in itertools.product((0, 1), repeat=len(common)):
        total = 0
        first_position = 0
        second_position = 0
        sequence = 0
        for point, side in zip(common, choice):
            if side == 0:
                total += sum(first[first_position:first_index[point] + 1])
                first_position = first_index[point] + 1
                second_position = second_index[point] + 1
            else:
                total += sum(second[second_position:second_index[point] + 1])
                first_position = first_index[point] + 1
                second_position = second_index[point] + 1
        total += max(sum(first[first_position:]), sum(second[second_position:]))
        best = max(best, total)
    return best


def oracle(text):
    return "\n".join(str(oracle_one(first, second)) for first, second in parse(text)) + "\n"


assert oracle(SAMPLE) == "450\n2100\n"

for trial in range(120):
    generator = random.Random(1100 + trial)
    first = sorted(generator.sample(range(-8, 9), generator.randint(1, 6)))
    second = sorted(generator.sample(range(-8, 9), generator.randint(1, 6)))
    assert oracle_one(first, second) == brute_one(first, second), (first, second)


def document(cases):
    text = ""
    for first, second in cases:
        text += f"{len(first)} " + " ".join(map(str, first)) + "\n"
        text += f"{len(second)} " + " ".join(map(str, second)) + "\n"
    return text + "0\n"


def random_case(generator, limit):
    first = sorted(generator.sample(range(-10000, 10001), generator.randint(1, limit)))
    second = sorted(generator.sample(range(-10000, 10001), generator.randint(1, limit)))
    return first, second


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 10000) for _ in range(10)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([random_case(generator, 10) for _ in range(1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC05B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([5], [5])]),
    document([([5], [3])]),
    document([([-1], [1])]),
    document([([1, 2, 3], [2])]),
    document([([-5, -3, -1], [-4, -2])]),
])
suite.add_many("03_boundary", [
    document([(list(range(10000)), list(range(0, 20000, 2)))]),
    document([([10000] * 1, [-10000] * 1)]),
    document([(list(range(-10000, 0)), list(range(0, 10000)))]),
])
suite.add_many("04_structured", [
    document([([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])]),
    document([([1, 2, 3], [4, 5, 6])]),
    document([([index for index in range(50)], [index for index in range(50)])]),
])
suite.add_many("05_adversarial", [
    document([([-10000, -9999, 0], [-10000, 0, 9999])]),
    document([([-1, 1], [0])]),
    document([([-5, 5], [-5, 5])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 30) for _ in range(3)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in ([1, 2], [-1, 1], [1, 3], [-2, 2]):
        for second in ([1, 2], [-1, 1], [1, 3], [-2, 2]):
            cases.append((first, second))
    for start in range(0, len(cases), 8):
        yield f"g{start:03d}", document(cases[start:start + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 1 2 \n 2 3 4 \n 0 \n",
    "2 1 2\r\n2 3 4\r\n0\r\n",
    "2 1 2\n2 3 4\n0",
])
suite.add_many("11_state", [
    document([([1, 2], [1, 2])] * 3),
    document([([1, 2], [1, 2]), ([3], [4]), ([1, 2], [1, 2])]),
])
suite.add("12_numeric", "negative_extremes",
          document([([-10000, -5000, 0, 5000, 10000], [-10000, 0, 10000])]))
suite.add("13_long_run", "many_cases", document(MAX_CASES * 2))
suite.add("14_extreme", "combined_maxima", document([random_case(generator, 10000)] * 10))
suite.add("15_envelope", "no_final_newline", "1 5\n1 5\n0", raw=True)
suite.add("15_envelope", "tabs", "1\t5\n1\t5\n0\n")
suite.skip("16_recursion", "the merge is two pointers with no recursion")
suite.skip("17_memory", "two sequences of at most ten thousand integers")
suite.skip("18_precision", "prefix sums stay far below 64-bit limits")
suite.skip("19_collision", "no hashing is used, only sorted sequences")
suite.skip("20_heuristic_trap", "each segment choice is independent, so taking the larger is optimal")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
