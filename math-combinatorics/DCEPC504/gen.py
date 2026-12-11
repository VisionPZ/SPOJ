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

SAMPLE = "4\n1 1\n2 1\n2 2\n4 5\n"


def parity_answer(generation, position):
    flips = 0
    for _ in range(generation - 1, 0, -1):
        if position % 2 == 0:
            flips += 1
        position = (position + 1) // 2
    return "Female" if flips % 2 else "Male"


def expand(generation):
    row = ['M']
    for _ in range(generation - 1):
        following = []
        for gender in row:
            following.extend(['M', 'F'] if gender == 'M' else ['F', 'M'])
        row = following
    return row


def oracle(text):
    tokens = text.split()
    return "\n".join(parity_answer(int(tokens[2 * index + 1]), int(tokens[2 * index + 2]))
                     for index in range(int(tokens[0]))) + "\n"


assert oracle(SAMPLE) == "Male\nMale\nFemale\nFemale\n"

for generation in range(1, 13):
    row = expand(generation)
    for position in range(1, len(row) + 1):
        expected = "Male" if row[position - 1] == 'M' else "Female"
        assert parity_answer(generation, position) == expected, (generation, position)


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{n} {k}\n" for n, k in pairs)


generator = random.Random(20261210)
MAX_PAIRS = [(generator.randint(1, 10000), generator.randint(1, 2 ** 15))
             for _ in range(100)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10000, 2 ** 15)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DCEPC504", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(2, 1)]),
    document([(3, 1)]),
    document([(3, 2)]),
])
suite.add_many("03_boundary", [
    document([(10000, 2 ** 15)]),
    document([(7, 7)]),
    document([(10000, 1)]),
])
suite.add_many("04_structured", [
    document([(10, position) for position in range(1, 513)]),
    document([(generation, 2 ** (generation - 1)) for generation in range(1, 16)]),
    document([(generation, 1) for generation in range(1, 16)]),
])
suite.add_many("05_adversarial", [
    document([(10000, 2 ** 15), (9999, 2 ** 15), (10000, 2 ** 14 + 1)]),
    document([(2, 2), (3, 4), (4, 8)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 30), rng.randint(1, 2 ** min(10, rng.randint(0, 10)) + 1))
     for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = []
    for generation in range(1, 7):
        for position in range(1, 2 ** (generation - 1) + 1):
            pairs.append((generation, position))
    for index in range(0, len(pairs), 12):
        yield f"g{index:03d}", document(pairs[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "deepest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4  5 \n",
    "1\r\n4 5\r\n",
])
suite.add_many("11_state", [
    document([(4, 5), (4, 5)]),
    document([(4, 5), (5, 5), (4, 5)]),
])
suite.add("12_numeric", "largest_position", document([(10000, 32767)]))
suite.add("13_long_run", "many_generations", document([(10000, 1)] * 100))
suite.add("14_extreme", "combined_maxima", document([(10000, 32768)] * 50))
suite.add("15_envelope", "no_final_newline", "1\n4 5", raw=True)
suite.add("15_envelope", "tabs", "1\t4\t5\n")
suite.skip("16_recursion", "the parent walk is a loop of at most ten thousand steps")
suite.skip("17_memory", "no storage beyond the counters")
suite.skip("18_precision", "positions stay below 2^31 and are exact")
suite.skip("19_collision", "positions are halved directly, never hashed")
suite.skip("20_heuristic_trap", "the flip parity is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
