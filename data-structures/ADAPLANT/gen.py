#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = (
    "3\n"
    "5 0\n1 2 3 5 6\n"
    "4 6\n1 10 2 9\n"
    "10 1\n1 7 8 9 19 11 21 8 11 0\n"
)
SAMPLE_EXPECTED = "2\n9\n13\n"


def window_best(gap, values):
    span = gap + 1
    high = deque()
    low = deque()
    best = 0
    for index, value in enumerate(values):
        while high and high[-1][0] <= value:
            high.pop()
        high.append((value, index))
        while low and low[-1][0] >= value:
            low.pop()
        low.append((value, index))
        while high[0][1] < index - span:
            high.popleft()
        while low[0][1] < index - span:
            low.popleft()
        best = max(best, high[0][0] - low[0][0])
    return best


def brute(gap, values):
    best = 0
    for first in range(len(values)):
        for second in range(first + 1, min(len(values), first + gap + 2)):
            best = max(best, abs(values[first] - values[second]))
    return best


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        gap = int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(window_best(gap, values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED

for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(2, 7)
    values = [generator.randint(0, 9) for _ in range(count)]
    gap = generator.randint(0, 6)
    assert window_best(gap, values) == brute(gap, values), (gap, values)


def document(cases):
    text = f"{len(cases)}\n"
    for gap, values in cases:
        text += f"{len(values)} {gap}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261214)
MAX_CASES = [
    (generator.randint(0, 100000), [generator.randint(0, 10**9) for _ in range(100000)])
    for _ in range(30)
]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, [0, 10**9])] * 300000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADAPLANT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(0, [1, 2])]),
    document([(0, [5, 5])]),
    document([(1, [1, 2])]),
    document([(100000, [3, 1])]),
    document([(0, [3, 4, 5])]),
])

suite.add_many("03_boundary", [
    document([(0, [0, 999999999])]),
    document([(100000, [10**9, 0])]),
    document([(0, [10**9, 0, 0])]),
    document([(1, [0, 10**9, 0])]),
])

suite.add_many("04_structured", [
    document([(0, list(range(1000)))]),
    document([(0, list(range(999, -1, -1)))]),
    document([(1000, [7] * 1000)]),
    document([(3, [index % 2 * 10**9 for index in range(1000)])]),
    document([(500, [index % 7 for index in range(1000)])]),
])

suite.add_many("05_adversarial", [
    document([(0, list(range(1000, 0, -1)))]),
    document([(0, [0, 1000] * 500)]),
    document([(2, [5, 0, 0, 0, 9])]),
    document([(0, [10, 0, 9, 0, 8, 0, 7])]),
])

suite.random_cases(lambda rng, count: document([
    (rng.randint(0, 4), [rng.randint(0, 20) for _ in range(rng.randint(2, 10))])
    for _ in range(rng.randint(1, 3))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in (2, 3):
        for gap in range(0, 3):
            for start in range(0, 3 ** count):
                digits = []
                value = start
                for _ in range(count):
                    digits.append(value % 3)
                    value //= 3
                cases.append((gap, digits))
    for index in range(0, len(cases), 12):
        yield f"g{index:03d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_single_numbers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  0 \n 1  2  3 \n",
    "1\r\n3 0\r\n1 2 3\r\n",
    "1\n2\t0\n4\t9\n",
])
suite.add_many("11_state", [
    document([(0, [1, 2]), (0, [1, 2])]),
    document([(5, [9, 1, 8]), (0, [1, 9, 8])]),
])
suite.add("12_numeric", "both_extremes", document([(0, [10**9, 0]), (0, [0, 10**9])]))
suite.add_many("13_long_run", [
    document([(0, list(range(100000)))]),
    document([(100000, [6] * 100000)]),
])
suite.add_many("14_extreme", [
    document([(100000, [index % 2 * 10**9 for index in range(100000)])]),
    document([(0, [index % 2 * 10**9 for index in range(100000)])]),
])
suite.add("15_envelope", "no_final_newline", "1\n2 0\n5 1", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n2 0\n007 0008\n")
suite.add("15_envelope", "tabs_everywhere", "1\n2\t1\n9\t1\t5\n")
suite.add("17_memory", "full_deques", document([(100000, list(range(100000, 0, -1)))]))
suite.skip("16_recursion", "The solution scans iteratively with deques, so there is no recursion or call chain to deepen.")
suite.skip("18_precision", "Heights are integers up to 10^9 and differences stay exact in 32-bit signed arithmetic, so no rounding boundary exists.")
suite.skip("19_collision", "No hashing or keyed lookup is used; the deques compare plain integer heights and indices.")
suite.add_many("20_heuristic_trap", [
    document([(1, [0, 5, 1, 4, 10])]),
    document([(2, [9, 0, 0, 0, 8])]),
    document([(1, [1, 100, 2, 99, 3, 98])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
