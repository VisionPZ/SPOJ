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

SAMPLE = "1\n3 1\n-1 -1 1\n"
NEG_INF = -10**15


def exact(values, operations):
    previous = [NEG_INF] * (operations + 1)
    previous[0] = 0
    for value in values:
        current = [NEG_INF] * (operations + 1)
        for used in range(operations + 1):
            for flips in range(used + 1):
                if previous[used - flips] == NEG_INF:
                    continue
                contribution = value if flips % 2 == 0 else -value
                candidate = previous[used - flips] + contribution
                if candidate > current[used]:
                    current[used] = candidate
        previous = current
    return previous[operations]


def formula(values, operations):
    ordered = sorted(values)
    total = sum(ordered)
    gain = 0
    negatives = 0
    zeros = 0
    smallest = None
    for value in ordered:
        if value < 0:
            if negatives < operations:
                gain -= value
            negatives += 1
        elif value == 0:
            zeros += 1
        if value != 0 and (smallest is None or abs(value) < smallest):
            smallest = abs(value)
    flipped = min(negatives, operations)
    leftover = operations - flipped
    penalty = 0
    if zeros == 0 and leftover % 2 == 1:
        penalty = 2 * smallest
    return total + 2 * gain - penalty


for element_count in (1, 2, 3):
    for values in itertools.combinations_with_replacement(range(-2, 3), element_count):
        for operations in range(1, 6):
            assert formula(list(values), operations) == exact(list(values), operations), (
                values, operations)
for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 5)
    values = sorted(generator.randint(-100000, 100000) for _ in range(count))
    operations = generator.randint(1, 8)
    assert formula(values, operations) == exact(values, operations), (values, operations)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    case_count = tokens[position]
    position += 1
    answers = []
    for _ in range(case_count):
        element_count = tokens[position]
        operations = tokens[position + 1]
        position += 2
        values = tokens[position:position + element_count]
        position += element_count
        answers.append(str(formula(values, operations)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "1\n"
assert oracle("1\n2 1\n0 5\n") == "5\n"
assert oracle("1\n2 1\n1 2\n") == "1\n"
assert oracle("1\n2 3\n-5 -1\n") == "4\n"
assert oracle("1\n3 2\n-3 -2 4\n") == "9\n"
assert oracle("1\n1 2\n-10\n") == "-10\n"


def document(cases):
    lines = [str(len(cases))]
    for values, operations in cases:
        ordered = sorted(values)
        lines.append(f"{len(ordered)} {operations}")
        lines.append(" ".join(str(value) for value in ordered))
    return "\n".join(lines) + "\n"


generator = random.Random(20261213)
MAX_CASES = [(sorted(generator.randint(-100000, 100000) for _ in range(100)), 100)
             for _ in range(10)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([100000] * 100, 100) for _ in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GSHOP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([0], 1)]),
    document([([5], 1)]),
    document([([-5], 1)]),
    document([([0], 100)]),
    document([([-100000], 100)]),
])
suite.add_many("03_boundary", [
    document([([100000] * 100, 100)]),
    document([([-100000] * 100, 1)]),
    document([([100000] * 100, 1)]),
    document([(list(range(-50, 50)), 100)]),
    document([(list(range(-50, 50)), 99)]),
])
suite.add_many("04_structured", [
    document([(list(range(100)), 100)]),
    document([([0] * 100, 99)]),
    document([([7] * 100, 3)]),
    document([([index % 5 for index in range(100)], 100)]),
    document([([index // 10 for index in range(100)], 7)]),
])
suite.add_many("05_adversarial", [
    document([([-99999] * 100, 1)]),
    document([([-100000] * 50 + [-1] * 50, 50)]),
    document([([0] + [100000] * 99, 99)]),
    document([([-100000] + [1] * 99, 100)]),
    document([([1] * 100, 100)]),
])

suite.random_cases(lambda rng, count: document(
    [(sorted(rng.randint(-100000, 100000) for _ in range(rng.randint(1, 100))),
      rng.randint(1, 100)) for _ in range(count)]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = []
    for element_count in (1, 2, 3):
        for values in itertools.combinations_with_replacement(range(-2, 3), element_count):
            for operations in (1, 2, 3):
                cases.append((list(values), operations))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_maximum", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  1 \n -1  -1  1 \n",
    "1\r\n3 1\r\n-1 -1 1\r\n",
    "1\n3\t1\n-1\t-1\t1\n",
    "1\n\n2 1\n-0005 0005\n",
])
suite.add_many("11_state", [
    document([([-3, -1, 5], 2), ([-3, -1, 5], 2)]),
    document([([-3, -1, 5], 2), ([-1, 3, 5], 4)]),
    document([([0], 1), ([0], 1), ([0], 1)]),
])
suite.add_many("12_numeric", [
    document([([-100000] * 99 + [100000], 100)]),
    document([([-100000] + [100000] * 99, 100)]),
    document([([-100000, 100000], 2)]),
])
suite.add("13_long_run", "ten_full_cases", document(
    [(sorted(generator.randint(-100000, 100000) for _ in range(100)), 100)
     for _ in range(10)]))
suite.add("14_extreme", "combined_maxima",
           document([([-100000] * 50 + [100000] * 50, 100)]))
suite.add("15_envelope", "no_final_newline", "1\n3 1\n-1 -1 1", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n3 1\n-1 -1 1   \n")
suite.skip("16_recursion", "there is no recursion: the solution is one pass over the array")
suite.skip("17_memory", "the array holds at most 100 integers, a few hundred bytes")
suite.skip("18_precision", "the sum is at most 10^7, exact in a 64-bit integer")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.add_many("20_heuristic_trap", [
    document([([-5, 1], 1)]),
    document([([-2, 3], 2)]),
    document([([0, 5], 1)]),
    document([([-1, 0], 3)]),
    document([([-4, -1, 2], 2)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
