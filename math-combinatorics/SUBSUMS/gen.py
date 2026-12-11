#!/usr/bin/env python3
import bisect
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

SAMPLE = "3 -1 2\n1\n-2\n3\n"
LIMIT = 20000000


def parse(text):
    tokens = text.split()
    count, low, high = int(tokens[0]), int(tokens[1]), int(tokens[2])
    values = [int(tokens[index + 3]) for index in range(count)]
    return values, low, high


def oracle(text):
    values, low, high = parse(text)
    count = len(values)
    first_half = count // 2
    second_half = count - first_half
    first_sums = [0]
    for value in values[:first_half]:
        first_sums += [total + value for total in first_sums]
    second_sums = [0]
    for value in values[first_half:]:
        second_sums += [total + value for total in second_sums]
    first_sums.sort()
    total = 0
    for partial in second_sums:
        total += (bisect.bisect_right(first_sums, high - partial)
                  - bisect.bisect_left(first_sums, low - partial))
    return f"{total}\n"


def brute(values, low, high):
    total = 0
    for mask in range(1 << len(values)):
        chosen = sum(values[index] for index in range(len(values)) if (mask >> index) & 1)
        if low <= chosen <= high:
            total += 1
    return total


assert oracle(SAMPLE) == "5\n"

for trial in range(120):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 12)
    values = [generator.randint(-20, 20) for _ in range(count)]
    low = generator.randint(-30, 10)
    high = generator.randint(low, 30)
    text = f"{count} {low} {high}\n" + "".join(f"{value}\n" for value in values)
    assert int(oracle(text)) == brute(values, low, high), (values, low, high)


def document(values, low, high):
    return f"{len(values)} {low} {high}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(-LIMIT, LIMIT) for _ in range(34)]
MAX_INPUT = document(MAX_VALUES, -500000000, 500000000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1] * 33 + [2], -35, 35)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SUBSUMS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0], 0, 1),
    document([1], 0, 1),
    document([1], 2, 5),
    document([-1, 1], 0, 0),
])
suite.add_many("03_boundary", [
    document([LIMIT] * 34, -500000000, 500000000),
    document([-LIMIT] * 34, -500000000, 500000000),
    document([1] * 34, -34, 34),
    document(list(range(34)), 0, 0),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(25)] + [0] * 9, 0, 2 ** 25),
    document([-1] * 17 + [1] * 17, -17, 17),
    document(list(range(34)), 100, 200),
])
suite.add_many("05_adversarial", [
    document([0] * 34, 0, 0),
    document([LIMIT, -LIMIT] * 17, 0, 0),
    document([1] * 34, 16, 18),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(-LIMIT, LIMIT) for _ in range(rng.randint(1, 34))],
    rng.randint(-500000000, 0), rng.randint(0, 500000000)),
    seeds=32, per_seed=20)


def exhaustive_documents():
    cases = []
    for values in ([1], [1, -1], [1, 2], [1, 2, -3], [0], [2, -2]):
        for low, high in ((0, 0), (-1, 1), (2, 3)):
            cases.append(document(values, low, high))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_documents)
suite.add("08_max_input", "thirty_four_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_to_34", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3  -1  2 \n 1 \n -2 \n 3 \n",
    "3 -1 2\r\n1\r\n-2\r\n3\r\n",
])
suite.add("12_numeric", "overflow_answer", document([1] * 34, -100, 100))
suite.add("13_long_run", "many_subsets", document([LIMIT] * 17 + [-LIMIT] * 17,
                                                   -500000000, 500000000))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 34, -499999999, 499999999))
suite.add("15_envelope", "no_final_newline", "3 -1 2\n1\n-2\n3", raw=True)
suite.add("15_envelope", "tabs", "3\t-1\t2\n1\n-2\n3\n")
suite.skip("11_state", "a single sequence per run with freshly allocated vectors")
suite.skip("16_recursion", "meet in the middle is iterative")
suite.skip("17_memory", "two vectors of at most 131072 sums")
suite.skip("18_precision", "sums fit 64 bits and the count fits 64 bits")
suite.skip("19_collision", "sums are sorted and searched exactly, never hashed")
suite.skip("20_heuristic_trap", "the meet-in-the-middle count is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
