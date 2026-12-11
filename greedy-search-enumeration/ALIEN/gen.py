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

SAMPLE = "1\n5 100\n20 15 30 80 100\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        limit = int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        cases.append((limit, values))
    return cases


def best_segment(limit, values):
    best_length = 0
    best_sum = 0
    for start in range(len(values)):
        total = 0
        for end in range(start, len(values)):
            total += values[end]
            if total > limit:
                break
            length = end - start + 1
            if length > best_length or (length == best_length and total < best_sum):
                best_length = length
                best_sum = total
    return best_sum, best_length


def window_best(limit, values):
    left = 0
    total = 0
    best_length = 0
    best_sum = 0
    for right in range(len(values)):
        total += values[right]
        while total > limit and left <= right:
            total -= values[left]
            left += 1
        length = right - left + 1
        if length > best_length:
            best_length, best_sum = length, total
        elif length == best_length and total < best_sum:
            best_sum = total
    return best_sum, best_length


def oracle(text):
    lines = []
    for limit, values in parse(text):
        total, length = (best_segment(limit, values) if len(values) <= 50
                         else window_best(limit, values))
        lines.append(f"{total} {length}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "65 3\n"

for trial in range(150):
    generator = random.Random(5100 + trial)
    values = [generator.randint(0, 20) for _ in range(generator.randint(1, 12))]
    limit = generator.randint(1, 60)
    left = 0
    total = 0
    best_length = 0
    best_sum = 0
    for right in range(len(values)):
        total += values[right]
        while total > limit and left <= right:
            total -= values[left]
            left += 1
        length = right - left + 1
        if length > best_length:
            best_length, best_sum = length, total
        elif length == best_length and total < best_sum:
            best_sum = total
    assert (best_sum, best_length) == best_segment(limit, values), (values, limit)


def document(cases):
    text = f"{len(cases)}\n"
    for limit, values in cases:
        text += f"{len(values)} {limit}\n" + " ".join(map(str, values)) + "\n"
    return text


def random_case(generator, limit):
    count = generator.randint(1, limit)
    values = [generator.randint(0, 100) for _ in range(count)]
    return generator.randint(1, 10 ** 7), values


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 100000) for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10 ** 7, [100] * 99999)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ALIEN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [1])]),
    document([(1, [2])]),
    document([(5, [3, 3])]),
    document([(10, [1, 2, 3])]),
    document([(5, [4, 4, 4])]),
    document([(2, [1, 1, 1, 1])]),
])
suite.add_many("03_boundary", [
    document([(10 ** 7, [100] * 100000)]),
    document([(1, [0, 0, 0])]),
    document([(1, [1] * 100000)]),
])
suite.add_many("04_structured", [
    document([(100, [index % 100 for index in range(100000)])]),
    document([(100, [100 - index % 100 for index in range(100000)])]),
    document([(1000, [1] * 500 + [100] * 500)]),
])
suite.add_many("05_adversarial", [
    document([(10, [0, 0, 10, 0, 0])]),
    document([(10, [11, 1, 1, 1])]),
    document([(100, [100] * 50 + [101] + [100] * 50)]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 40)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1], [1, 1], [1, 2], [2, 1], [0, 1], [1, 0, 1]):
        for limit in (1, 2, 3):
            cases.append((limit, values))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "one_max_case", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5  100 \n 20 15 30 80 100 \n",
    "1\r\n5 100\r\n20 15 30 80 100\r\n",
])
suite.add("12_numeric", "large_limit", document([(10 ** 7, [100] * 1000)]))
suite.add("13_long_run", "long_stations", document([(10 ** 7, [99] * 100000)]))
suite.add("14_extreme", "combined_maxima", document([(10 ** 7, [100] * 100000)] * 2))
suite.add("15_envelope", "no_final_newline", "1\n3 5\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t5\n1\t2\t3\n")
suite.skip("11_state", "each run holds one test case with fresh vectors")
suite.skip("16_recursion", "the sliding window is iterative")
suite.skip("17_memory", "an array of a hundred thousand integers")
suite.skip("18_precision", "sums fit comfortably in 64 bits")
suite.skip("19_collision", "no hashing is used, only a running sum")
suite.skip("20_heuristic_trap", "the window scan is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
