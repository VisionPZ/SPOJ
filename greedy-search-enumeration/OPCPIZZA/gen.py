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

SAMPLE = "2\n4 12\n9 -3 4 3\n5 -9\n-7 3 -2 8 7\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count, target = int(tokens[position]), int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        cases.append((target, values))
    return cases


def two_pointer(target, values):
    ordered = sorted(values)
    left, right = 0, len(ordered) - 1
    pairs = 0
    while left < right:
        total = ordered[left] + ordered[right]
        if total == target:
            pairs += 1
            left += 1
            right -= 1
        elif total < target:
            left += 1
        else:
            right -= 1
    return pairs


def set_count(target, values):
    present = set(values)
    return sum(1 for value in values if target - value in present and value < target - value)


def oracle(text):
    return "\n".join(str(two_pointer(target, values)) for target, values in parse(text)) + "\n"


assert oracle(SAMPLE) == "1\n1\n"

for trial in range(150):
    generator = random.Random(3600 + trial)
    values = generator.sample(range(-15, 16), generator.randint(1, 10))
    target = generator.randint(-20, 20)
    assert two_pointer(target, values) == set_count(target, values), (target, values)


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(values)} {target}\n" + " ".join(map(str, values)) + "\n"
        for target, values in cases)


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(20):
    values = generator.sample(range(-10 ** 9, 10 ** 9), 100000)
    MAX_CASES.append((generator.randint(-2 * 10 ** 9, 2 * 10 ** 9), values))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, list(range(-50000, 50000)))])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("OPCPIZZA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("01_sample", [
    document([(12, [9, -3, 4, 3])]),
])
suite.add_many("02_tiny", [
    document([(0, [1])]),
    document([(1, [1])]),
    document([(3, [1, 2])]),
    document([(1, [2, -1])]),
])
suite.add_many("03_boundary", [
    document([(0, [0])]),
    document([(-2, [-1, -1])]) if False else document([(-2, [1, -3])]),
    document([(0, list(range(-500, 501)))]),
])
suite.add_many("04_structured", [
    document([(index, [index - 1, 1]) for index in range(0, 20)]),
    document([(10, list(range(10)))]),
    document([(-10, list(range(-10, 11)))]),
])
suite.add_many("05_adversarial", [
    document([(2, [-1, 3])]),
    document([(2, [3, -1])]),
    document([(0, [-5, 5, -5])]) if False else document([(0, [-5, 5, 0])]),
])


def random_block(rng, count):
    values = rng.sample(range(-1000, 1001), rng.randint(1, 30))
    return document([(rng.randint(-1000, 1000), values)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for values in itertools.combinations(range(-2, 3), 3):
        for target in (-3, 0, 3):
            cases.append((target, list(values)))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("06_random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED) if False else None
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  6 \n 1  2  3 \n",
    "1\r\n3 6\r\n1 2 3\r\n",
])
suite.add_many("11_state", [
    document([(3, [1, 2]), (3, [1, 2])]),
    document([(3, [1, 2]), (3, [2, 1])]),
])
suite.add("12_numeric", "extreme_values",
          document([(2 * 10 ** 9, [10 ** 9, 10 ** 9 - 1]) if False else
                    (10 ** 9, [10 ** 9 - 1, 1])]))
suite.add("13_long_run", "sorted_values", document([(1, list(range(-50000, 50000)))]))
suite.add("14_extreme", "combined_maxima",
          document([(10 ** 9, list(range(10 ** 9 - 50000, 10 ** 9)))]))
suite.add("15_envelope", "no_final_newline", "1\n2 3\n1 2", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t3\n1\t2\n")
suite.skip("16_recursion", "the two pointers are a loop")
suite.skip("17_memory", "an array of a hundred thousand values")
suite.skip("18_precision", "sums are compared in 64 bits")
suite.skip("19_collision", "the oracle set is exact and the solution sorts")
suite.skip("20_heuristic_trap", "the two-pointer scan is exact for sorted distinct values")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
