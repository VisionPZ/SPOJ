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

SAMPLE = ("3\n3\n3 9\n2 8\n6 9\n4\n1 7\n5 8\n7 8\n1 8\n"
          "6\n7 9\n0 10\n4 5\n8 9\n4 10\n5 7\n")


def best_count(intervals):
    ordered = sorted((end, start) for start, end in intervals)
    count = 0
    last = -1
    for end, start in ordered:
        if start >= last:
            count += 1
            last = end
    return count


def oracle(text):
    tokens = text.split()
    position = 0
    tests = int(tokens[position])
    position += 1
    lines = []
    for _ in range(tests):
        count = int(tokens[position])
        position += 1
        intervals = []
        for _ in range(count):
            start = int(tokens[position])
            end = int(tokens[position + 1])
            position += 2
            intervals.append((start, end))
        lines.append(str(best_count(intervals)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n2\n3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for intervals in cases:
        text += f"{len(intervals)}\n"
        text += "".join(f"{start} {end}\n" for start, end in intervals)
    return text


generator = random.Random(20261212)
MAX_CASES = []
for _ in range(10):
    block = []
    for _ in range(100000):
        start = generator.randint(0, 999998)
        block.append((start, generator.randint(start + 1, 1000000)))
    MAX_CASES.append(block)
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[(index * 10, index * 10 + 1) for index in range(100000)]
                       for _ in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BUSYMAN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(0, 1)]]),
    document([[(5, 6)], [(0, 2), (1, 3)]]),
    document([[(0, 1000000)], [(1, 2), (2, 3)]]),
    document([[(0, 2), (1, 4), (3, 5)]]),
])
suite.add_many("03_boundary", [
    document([[(0, 1)], [(999999, 1000000)]]),
    document([[(999999, 1000000)], [(0, 1)]]),
    document([[(0, 1000000)] * 100000]),
    document([[(0, 1)] * 100000]),
])
suite.add_many("04_structured", [
    document([[(index, index + 1) for index in range(1000)]]),
    document([[(index, index + 1) for index in range(999, -1, -1)]]),
    document([[(0, 1000)] * 1000]),
    document([[(index % 2, index % 2 + 10) for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[(0, 1000000)] * 1000]),
    document([[(index, 1000000 - index) for index in range(500)]]),
    document([[(index, index + 2) for index in range(0, 1000, 2)]]),
])
suite.random_cases(lambda rng, count: document(
    [[(lambda start: (start, rng.randint(start + 1, 1000000)))(rng.randint(0, 999999))
      for _ in range(rng.randint(1, count))]
     for _ in range(rng.randint(1, 3))]),
    seeds=32, per_seed=200)


def exhaustive_blocks():
    intervals = [(start, end) for end in range(1, 4) for start in range(end)
                 if (start, end) != (0, 1)]
    docs = [[a] for a in intervals]
    docs += [[a, b] for a in intervals for b in intervals]
    for index in range(0, len(docs), 10):
        yield f"g{index:03d}", document(docs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_tests", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_full_schedules", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 0  1 \n 5 9 \n",
    "1\r\n2\r\n0 1\r\n5 9\r\n",
    "1\n2\n\t0\t1\n\t5\t9\n",
])
suite.add_many("11_state", [
    document([[(0, 5)], [(0, 5)]]),
    document([[(0, 5)], [(5, 9)], [(0, 5)]]),
])
suite.add("12_numeric", "largest_ends", document([[(999998, 1000000), (0, 999999)]]))
suite.add("13_long_run", "one_long_case",
          document([[(index, index + 10) for index in range(0, 1000000, 10)]]))
suite.add("14_extreme", "combined_maxima", document(
    [[(0, 1000000)] * 50000 + [(index, index + 2) for index in range(0, 100000, 2)]
     for _ in range(10)]))
suite.add("15_envelope", "no_final_newline", "1\n2\n0 1\n5 9", raw=True)
suite.add("15_envelope", "tabs", "2\n1\n\t0\t1\n1\n\t5\t9\n")
suite.skip("16_recursion", "the scan is a single iterative pass over the sorted list")
suite.skip("17_memory", "one vector of 100000 pairs is the largest allocation")
suite.skip("18_precision", "all answers are exact 32-bit counts with no arithmetic")
suite.skip("19_collision", "the algorithm sorts pairs and never hashes anything")
suite.add("20_heuristic_trap", "earliest_start_is_wrong",
          document([[(0, 10), (1, 2), (2, 3), (3, 4)]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
