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

SAMPLE = "3\n1\n2\n3\n"
LIMIT = 10 ** 6


def count_by_sides(level):
    total = 0
    for side in range(1, level + 1):
        total += (level - side + 1) * (level - side + 2) // 2
    for side in range(1, level // 2 + 1):
        total += (level - 2 * side + 1) * (level - 2 * side + 2) // 2
    return total


counts = [0] * (LIMIT + 1)
for level in range(1, LIMIT + 1):
    half = level // 2
    counts[level] = (counts[level - 1] + level * (level + 1) // 2
                     + half * (level + 1) - half * (half + 1))

for level in range(1, 101):
    assert counts[level] == count_by_sides(level), level
    assert counts[level] == level * (level + 2) * (2 * level + 1) // 8, level


def parse(text):
    tokens = text.split()
    return [int(tokens[index + 1]) for index in range(int(tokens[0]))]


def oracle(text):
    return "\n".join(str(counts[level]) for level in parse(text)) + "\n"


assert oracle(SAMPLE) == "1\n5\n13\n"


def document(levels):
    return f"{len(levels)}\n" + "".join(f"{level}\n" for level in levels)


generator = random.Random(20261210)
MAX_LEVELS = [generator.randint(1, LIMIT) for _ in range(10000)]
MAX_INPUT = document(MAX_LEVELS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_LEVELS = [LIMIT - index for index in range(10000)]
MAX_OUTPUT = document(MANY_LEVELS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TRICOUNT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
    document([1, 1, 1]),
])
suite.add_many("03_boundary", [
    document([3]),
    document([LIMIT]),
    document([LIMIT, 1]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(20)]),
    document([100] * 50),
    document(list(range(1, 101))),
])
suite.add_many("05_adversarial", [
    document([LIMIT] * 100),
    document([LIMIT - index for index in range(100)]),
    document([999999, 1000000, 999998, 1000000]),
])


def random_block(generator, count):
    return document([generator.randint(1, LIMIT) for _ in range(5)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 201, 20):
        yield f"g{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_levels", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_large", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 3 \n",
    "3\r\n1\r\n2\r\n3\r\n",
    "2\n4\n5",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([6, 5, 6]),
    document([1] * 10),
])
suite.add("12_numeric", "largest_level", document([LIMIT, LIMIT]))
suite.add("13_long_run", "ten_thousand_max", document([LIMIT] * 10000))
suite.add("14_extreme", "combined_maxima",
          document([1, LIMIT] * 5000))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t3\n")
suite.skip("16_recursion", "a direct formula with no recursion")
suite.skip("17_memory", "one lookup table of a million 64-bit entries")
suite.skip("18_precision", "the product fits a 64-bit integer and the division by 8 is exact at the floor")
suite.skip("19_collision", "no hashing is used, only exact integer arithmetic")
suite.skip("20_heuristic_trap", "the closed formula is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
