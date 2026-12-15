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

SAMPLE = "5\n1 2 3 4 5\n5\n7 8 9 11 10\n0\n"

FIB = [0, 1]
while FIB[-1] <= 4000000000:
    FIB.append(FIB[-1] + FIB[-2])


def nearest(value):
    position = bisect.bisect_left(FIB, value)
    if position == len(FIB):
        return FIB[-1]
    best = FIB[position]
    if position > 0:
        lower = FIB[position - 1]
        if value - lower < best - value:
            best = lower
    return best


def nearest_slow(value):
    best = FIB[0]
    for item in FIB:
        if abs(item - value) <= abs(best - value):
            best = item
    return best


for trial in range(2000):
    probe = random.Random(97500 + trial).randint(0, 10000000)
    assert nearest(probe) == nearest_slow(probe), probe
for probe in range(0, 1000):
    assert nearest(probe) == nearest_slow(probe), probe


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        mapped = sorted(nearest(value) for value in values)
        lines.append(" ".join(str(value) for value in mapped))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "1 2 3 5 5\n8 8 8 8 13\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(str(value) for value in values) + "\n"
    return text + "0\n"


generator = random.Random(20261215)
MAX_CASES = [[generator.randint(1, 10000000) for _ in range(100000)] for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[10000000] * 100000 for _ in range(5)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("VUDBOL7", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[4]]),
    document([[0]]),
    document([[10000000]]),
    document([[1], [1]]),
])
suite.add_many("03_boundary", [
    document([[1, 2, 3, 5, 8, 13, 21]]),
    document([[4, 17, 72, 305, 1292]]),
    document([[10000000] * 100000]),
    document([[1] * 100000]),
    document([[9999999, 10000000, 9999998]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 100001))]),
    document([list(range(100000, 0, -1))]),
    document([[7] * 777]),
    document([[1, 10000000] * 50000]),
    document([[9227465, 9227465, 8, 8, 8, 13]]),
])
suite.add_many("05_adversarial", [
    document([[value + delta
               for value in (4, 17, 72, 305, 1292, 5473, 23184)
               for delta in (-1, 0, 1)]]),
    document([[12, 20, 33, 54, 88, 143]]),
])
suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 10000000) for _ in range(rng.randint(1, 60))]
     for _ in range(rng.randint(1, 5))]), seeds=32, per_seed=20)


def exhaustive_blocks():
    yield "singles", document([[value] for value in range(0, 41)])
    yield "pairs", document([[a, b] for a in range(1, 7) for b in range(1, 7)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_maximum", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  3 \n 1  2  3 \n 0 \n",
    "3\r\n1 2 3\r\n0\r\n",
    "3\n\n1 2 3\n\n0\n",
    "3\n1     2     3\n0\n",
    "3 1 2 3\n0\n",
    "3\n1\t2\t3\n0\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[10000000], [1], [10000000]]),
])
suite.add_many("12_numeric", [
    document([[10000000] * 3]),
    document([[9999999, 9999998, 9227465, 9227466]]),
])
suite.add("13_long_run", "fibonacci_run", document([[9227465] * 100000]))
suite.add_many("14_extreme", [
    document([[10000000 if index % 2 == 0 else 9999999 for index in range(100000)]]),
    document([list(range(9900001, 10000001))]),
])
suite.add("15_envelope", "no_final_newline", "3\n1 2 3\n0", raw=True)
suite.add("15_envelope", "no_terminator", "3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "3\n1 2 3 \n0 \n",
    "02\n01 02\n00\n",
])
suite.skip("16_recursion", "the whole algorithm is iterative: a binary search and a sort")
suite.skip("17_memory", "the largest allocation is one vector of 100000 values, covered by 08")
suite.skip("18_precision", "all values are integers below 2^31 and every comparison is exact")
suite.skip("19_collision", "no hashing or keyed container is used anywhere in the solution")
suite.add("20_heuristic_trap", "ties_round_up",
          document([[4, 17, 72, 305], [9, 11, 14, 16, 19, 22]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
