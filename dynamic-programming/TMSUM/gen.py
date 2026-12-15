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

SAMPLE = "2\n6\n1 2 3 4 5 6\n3\n1 2 3\n"


def formula(values):
    ordered = sorted(values)
    best = [0] * len(ordered)
    best[0] = ordered[0]
    for index in range(1, len(ordered)):
        single = best[index - 1] + ordered[index]
        pair = ordered[index - 1] * ordered[index]
        if index >= 2:
            pair += best[index - 2]
        best[index] = max(single, pair)
    return best[-1]


def brute(values):
    values = tuple(values)

    def best(rest):
        if not rest:
            return 0
        first = rest[0]
        tail = rest[1:]
        answer = first + best(tail)
        for index in range(len(tail)):
            pair = first * tail[index]
            remaining = tail[:index] + tail[index + 1:]
            answer = max(answer, pair + best(remaining))
        return answer

    return best(values)


for trial in range(300):
    generator = random.Random(4100 + trial)
    count = generator.randint(1, 7)
    values = [generator.randint(-9, 9) for _ in range(count)]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(formula(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "45\n7\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


MAX_INPUT = document([[-10000] * 100 for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[10000] * 100 for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TMSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[-1]]),
    document([[0]]),
    document([[1, 2]]),
    document([[-1, -2]]),
    document([[5, -5]]),
])
suite.add_many("03_boundary", [
    document([[10000]]),
    document([[-10000]]),
    document([[10000, -10000]]),
    document([[10000] * 100]),
    document([[-10000] * 100]),
    document([[10000, -10000] * 50]),
])
suite.add_many("04_structured", [
    document([list(range(1, 101))]),
    document([list(range(100, 0, -1))]),
    document([[7] * 100]),
    document([[index % 5 - 2 for index in range(100)]]),
    document([[(index + 1) * (-1 if index % 2 else 1) for index in range(100)]]),
])
suite.add_many("05_adversarial", [
    document([[10, -5, -4]]),
    document([[10, -1, -1]]),
    document([[2, 3, 4]]),
    document([[100, 1, 1]]),
    document([[-10000, -10000, 10000]]),
])
suite.random_cases(lambda rng, count: document(
    [[rng.randint(-10000, 10000)
      for _ in range(rng.randint(1, 100))] for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(-2, 3):
        cases.append([first])
    for first in range(-2, 3):
        for second in range(-2, 3):
            cases.append([first, second])
    for first in range(-2, 3):
        for second in range(-2, 3):
            for third in range(-2, 3):
                cases.append([first, second, third])
    for index in range(0, len(cases), 25):
        yield f"g{index:04d}", document(cases[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max_positive", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 \n 1  2  3 \n 1 \n 4 \n",
    "2\r\n3\r\n1 2 3\r\n1\r\n-4\r\n",
    "\t1\n\t2\n\t-3\t5\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[-3, 4], [4, -3]]),
])
suite.add_many("12_numeric", [
    document([[10000] * 99 + [9999]]),
    document([[-10000] * 99 + [-9999]]),
    document([[10000, 10000, -10000, -10000]]),
    document([[-1] * 100]),
])
suite.add("13_long_run", "hundred_cases", document(
    [[index - 50 for index in range(100)] for _ in range(100)]))
suite.add("14_extreme", "combined_maxima", document(
    [[10000] * 99 + [-10000], [-10000] * 99 + [10000]] + [[10000, -10000]] * 98))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "1\n4\n\t1\t2   3\t-4\n")
suite.skip("16_recursion", "the dynamic program is an iterative loop over at most 100 elements")
suite.skip("17_memory", "two arrays of at most 100 64-bit values are the whole state")
suite.skip("18_precision", "all sums are exact integers below 5e9 in signed 64-bit arithmetic")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the algorithm")
suite.add("20_heuristic_trap", "greedy_largest_pair", document(
    [[10, -5, -4], [10, -1, -1], [5, 4, -3, -2]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
