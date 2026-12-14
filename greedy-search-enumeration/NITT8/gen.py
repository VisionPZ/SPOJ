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

SAMPLE = "2\n4\n3 2 1 3\n5\n4 2 3 1 4\n"


def solve(values):
    best = 0
    left = 0
    right = len(values) - 1
    while left < right:
        best = max(best, (right - left) * min(values[left], values[right]))
        if values[left] <= values[right]:
            left += 1
        else:
            right -= 1
    return best


def brute(values):
    best = 0
    for first in range(len(values)):
        for second in range(first + 1, len(values)):
            best = max(best, (second - first) * min(values[first], values[second]))
    return best


for trial in range(500):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 7)
    values = [generator.randint(0, 20) for _ in range(count)]
    assert solve(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(solve(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n16\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def extreme_case(n, value):
    return [value] + [0] * (n - 2) + [value]


generator = random.Random(20261214)
MAX_CASES = [[1000000000] * 100000 for _ in range(20)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([extreme_case(100000, 1000000000) for _ in range(20)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NITT8", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[5]]),
    document([[1, 2]]),
    document([[2, 2]]),
    document([[1, 1000000000]]),
    document([[1000000000, 1]]),
])
suite.add_many("03_boundary", [
    document([[1000000000] * 100000]),
    document([[0] * 100000]),
])
suite.add_many("04_structured", [
    document([list(range(100000))]),
    document([list(range(99999, -1, -1))]),
    document([[index % 2 for index in range(100000)]]),
])
suite.add_many("05_adversarial", [
    document([[1000000000, 0, 1000000000]]),
    document([[5, 1, 5, 1, 5, 1, 5]]),
    document([[1000000000] + [999999999] * 99998 + [1000000000]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(0, 1000000000) for _ in range(rng.randint(1, 200))]
     for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 4):
        for values in itertools.product(range(3), repeat=length):
            cases.append(list(values))
    for length in range(1, 5):
        for values in itertools.product(range(2), repeat=length):
            cases.append(list(values))
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", document(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "extreme_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 4 \n 3  2  1  3 \n 5 \n 4 2 3 1 4 \n",
    "2\r\n4\r\n3 2 1 3\r\n5\r\n4 2 3 1 4\r\n",
    "1\n2\n\n7 3\n",
])
suite.add_many("11_state", [
    document([[3, 1, 4, 1, 5], [3, 1, 4, 1, 5], [3, 1, 4, 1, 5]]),
    document([[1, 2, 3], [3, 2, 1], [2, 3, 1]]),
])
suite.add_many("12_numeric", [
    document([[1000000000, 1000000000]]),
    document([[999999999, 0, 999999999]]),
    document([[0, 1000000000, 0, 1000000000, 0]]),
])
suite.add("13_long_run", "ten_max_cases",
          document([[generator.randint(0, 1000000000) for _ in range(100000)]
                    for _ in range(10)]))
suite.add("14_extreme", "combined_maxima",
          document([[1000000000 if index % 3 else index for index in range(100000)]
                    for _ in range(5)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "1\n3\n1\t2\t3\n",
    "1\n3\n000000001 0002 003\n",
    "1\n3\n1 2 3   \n",
])
suite.skip("16_recursion", "the two-pointer scan is iterative, with no recursion or call chain")
suite.skip("17_memory", "the solution keeps one vector of N heights, under a megabyte at the maximum")
suite.skip("18_precision", "products are integers below 10^14, exact in 64-bit arithmetic")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere in the scan")
suite.add_many("20_heuristic_trap", [
    document([[5, 1, 5]]),
    document([[9, 1, 1, 9]]),
    document([[1000000000, 1, 1000000000]]),
    document([[1, 1000000000, 1, 1000000000, 1]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
