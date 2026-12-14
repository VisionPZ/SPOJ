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

SAMPLE = "3\n2\n4\n10\n"
COUNTS = [0, 1, 1, 1, 4, 6, 19, 43, 120, 307, 866,
          2336, 6588, 18373, 52119, 147700, 422016]


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        pieces = int(tokens[position])
        position += 1
        lines.append(f"Case #{len(lines) + 1}: {COUNTS[pieces]}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case #1: 1\nCase #2: 4\nCase #3: 866\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([16] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([15] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("YUMMY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([16]),
    document([1] * 16),
    document([16] * 16),
    document([1, 16]),
    document([16, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 17))),
    document(list(range(16, 0, -1))),
    document([8] * 16),
    document([1, 16] * 8),
    document([5, 5, 5, 5, 16, 16]),
])
suite.add_many("05_adversarial", [
    document([16, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]),
    document([16] * 64),
    document([10] * 100),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 16) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [[value] for value in range(1, 17)]
    for index in range(0, len(singles), 4):
        yield f"s{index:03d}", document([item[0] for item in singles[index:index + 4]])
    pairs = [[a, b] for a in range(1, 17) for b in range(1, 17)]
    for index in range(0, len(pairs), 32):
        yield (f"p{index:03d}",
               document([value for pair in pairs[index:index + 32] for value in pair]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_sixteen", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_fifteen", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "2\n\n16\n\n15\n",
    "1\n16\n\n",
])
suite.add_many("11_state", [
    document([1, 2, 1, 2]),
    document([2, 1, 2, 1]),
    document([16, 16, 16]),
])
suite.add("12_numeric", "max_repeated", document([16] * 1000))
suite.add("13_long_run", "long_sixteen", document([16] * 10000))
suite.add("14_extreme", "combined_maxima", document([16] * 99999 + [15]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\n1 2 3\r\n")
suite.skip("16_recursion", "the solution is a direct table lookup with no recursion")
suite.skip("17_memory", "one 17-entry integer table is the entire state")
suite.skip("18_precision", "all counts are exact small integers below 2^20")
suite.skip("19_collision", "no hashing is used anywhere in the lookup")
suite.skip("20_heuristic_trap", "the answer is an exact precomputed count, not a heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
