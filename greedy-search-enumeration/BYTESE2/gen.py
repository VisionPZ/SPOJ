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

SAMPLE = "1\n5\n1 7\n2 4\n6 9\n3 8\n5 10\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        intervals = []
        for _ in range(count):
            intervals.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append(intervals)
    return cases


def naive(intervals):
    moments = sorted({time for interval in intervals for time in interval})
    best = 0
    for moment in moments:
        best = max(best, sum(1 for enter, leave in intervals if enter <= moment < leave))
    return best


def oracle(text):
    return "\n".join(str(naive(intervals)) for intervals in parse(text)) + "\n"


assert oracle(SAMPLE) == "4\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(intervals)}\n" + "".join(f"{a} {b}\n" for a, b in intervals)
        for intervals in cases)


def random_intervals(generator, limit):
    moments = generator.sample(range(1, 10000001), 2 * generator.randint(1, limit))
    moments.sort()
    intervals = [(moments[index], moments[index + 1])
                 for index in range(0, len(moments), 2)]
    return intervals


generator = random.Random(20261210)
MAX_CASES = [random_intervals(generator, 100) for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[(index + 1, 100001 - index) for index in range(100)]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BYTESE2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(1, 2)]]),
    document([[(1, 3), (2, 4)]]),
    document([[(1, 2), (3, 4)]]),
    document([[(1, 10), (2, 3)]]),
    document([[(5, 6)]]),
    document([[(2, 8), (3, 9)]]),
    document([[(10, 20)]]),
])
suite.add_many("03_boundary", [
    document([[(1, 10000000)]]),
    document([[(index, 10000000 - index) for index in range(100)]]),
    document([[(index * 2 + 1, index * 2 + 2) for index in range(100)]]),
])
suite.add_many("04_structured", [
    document([[(index, 200 - index) for index in range(100)]]),
    document([[(index, index + 1) for index in range(100)]]),
    document([[(index, 100 + index) for index in range(100)]]),
])
suite.add_many("05_adversarial", [
    document([[(1, 4), (2, 5), (3, 6)]]),
    document([[(1, 2), (2, 3), (3, 4)]]),
    document([[(1, 100), (2, 99), (3, 98)]]),
])

suite.random_cases(lambda rng, count: document([random_intervals(rng, 10) for _ in range(3)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[(1, 2)], [(1, 3), (2, 4)], [(1, 2), (2, 3)], [(1, 4), (2, 3), (4, 5)]]
    for start in range(0, len(cases), 2):
        yield f"g{start:03d}", document(cases[start:start + 2])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nested_hundred", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 1  3 \n 2  4 \n",
    "1\r\n2\r\n1 3\r\n2 4\r\n",
])
suite.add("12_numeric", "largest_times", document([[(1, 10000000), (2, 9999999)]]))
suite.add("13_long_run", "many_cases", document(MAX_CASES[:50]))
suite.add("14_extreme", "combined_maxima", document([[(1, 10000000)]] * 100))
suite.add("15_envelope", "no_final_newline", "1\n2\n1 3\n2 4", raw=True)
suite.add("15_envelope", "tabs", "1\n2\n1\t3\n2\t4\n")
suite.skip("11_state", "each case is independent and the event list is local")
suite.skip("16_recursion", "sorting and a sweep are iterative")
suite.skip("17_memory", "two hundred events per case")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "events are sorted exactly, never hashed")
suite.skip("20_heuristic_trap", "the sweep maximum is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
