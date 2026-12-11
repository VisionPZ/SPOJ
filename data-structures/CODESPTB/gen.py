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

SAMPLE = "2\n5\n1 1 1 2 2\n5\n2 1 3 1 2\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        cases.append([int(tokens[position + offset]) for offset in range(count)])
        position += count
    return cases


def merge_count(values):
    if len(values) <= 1:
        return values, 0
    middle = len(values) // 2
    left, left_count = merge_count(values[:middle])
    right, right_count = merge_count(values[middle:])
    merged = []
    inversions = left_count + right_count
    first = second = 0
    while first < len(left) and second < len(right):
        if left[first] <= right[second]:
            merged.append(left[first])
            first += 1
        else:
            merged.append(right[second])
            second += 1
            inversions += len(left) - first
    merged.extend(left[first:])
    merged.extend(right[second:])
    return merged, inversions


def oracle(text):
    return "\n".join(str(merge_count(values)[1]) for values in parse(text)) + "\n"


assert oracle(SAMPLE) == "0\n4\n"


def brute(values):
    return sum(1 for first in range(len(values)) for second in range(first + 1, len(values))
               if values[first] > values[second])


for trial in range(120):
    generator = random.Random(6400 + trial)
    values = [generator.randint(1, 8) for _ in range(generator.randint(1, 15))]
    text = f"1\n{len(values)}\n" + " ".join(map(str, values)) + "\n"
    assert int(oracle(text)) == brute(values), values


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(values)}\n" + " ".join(map(str, values)) + "\n" for values in cases)


generator = random.Random(20261210)
MAX_CASES = [[generator.randint(1, 1000000) for _ in range(100000)] for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([list(range(100000, 0, -2))])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CODESPTB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 1]]),
    document([[2, 1]]),
    document([[1, 2]]),
    document([[3, 2, 1]]),
    document([[4, 6, 5]]),
])
suite.add_many("03_boundary", [
    document([list(range(1, 100001))]),
    document([list(range(100000, 0, -1))]),
    document([[7] * 100000]),
    document([[1, 1000000]]),
])
suite.add_many("04_structured", [
    document([[index % 10 + 1 for index in range(1000)]]),
    document([[11 - index % 10 for index in range(1000)]]),
    document([[(index * 7919) % 1000000 + 1 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[1000000 - index for index in range(1000)]]),
    document([[index for index in range(1, 1001)]]),
    document([[5, 4, 3, 2, 1] * 200]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 1000000) for _ in range(50)]]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1, 2], [2, 1], [1, 1], [2, 1, 1], [3, 2, 1], [1, 3, 2]):
        cases.append(values)
    for start in range(0, len(cases), 3):
        yield f"g{start:03d}", document(cases[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "reverse_sorted", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 3  2  1 \n",
    "1\r\n3\r\n3 2 1\r\n",
])
suite.add("12_numeric", "large_values", document([[1000000, 1, 1000000, 1]]))
suite.add("13_long_run", "many_elements", document([[(index * 37) % 1000000 + 1 for index in range(50000)]]))
suite.add("14_extreme", "combined_maxima", document([list(range(100000, 0, -1))] * 2))
suite.add("15_envelope", "no_final_newline", "1\n3\n3 2 1", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n3\t2\t1\n")
suite.skip("11_state", "each case clears the tree before it starts")
suite.skip("16_recursion", "the Fenwick tree is iterative; the oracle merge sort is shallow")
suite.skip("17_memory", "one array of a million counters")
suite.skip("18_precision", "the inversion count can reach 5e9 and is kept in 64 bits")
suite.skip("19_collision", "values index the tree directly, never hashed")
suite.skip("20_heuristic_trap", "the exact inversion count has no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
