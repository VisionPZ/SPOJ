#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n5 90\n12 25\n"
MAX_T = 9999


def probability(x, y):
    return (Fraction(x, 100) * Fraction(y, 100) +
            Fraction(100 - x, 100) * Fraction(100 - y, 100))


def format_percent(value):
    scaled = value * 100 * 100
    assert scaled.denominator == 1, (value, scaled)
    whole, fraction = divmod(scaled.numerator, 100)
    return f"{whole}.{fraction:02d}%"


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(count):
        x = int(tokens[position])
        y = int(tokens[position + 1])
        position += 2
        lines.append(format_percent(probability(x, y)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "14.00%\n69.00%\n"

for trial in range(24):
    rng = random.Random(9100 + trial)
    x = rng.randint(0, 100)
    y = rng.randint(0, 100)
    total = 10000
    hits = 0
    for _ in range(total):
        coder = rng.randrange(100) < x
        identified = rng.randrange(100) < y
        if coder == identified:
            hits += 1
    expected = float(probability(x, y)) * total
    assert abs(hits - expected) < 6 * (total ** 0.5) + 1, (x, y, hits, expected)


def document(pairs):
    text = f"{len(pairs)}\n"
    for x, y in pairs:
        text += f"{x} {y}\n"
    return text


MAX_INPUT = document([(100, 100)] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, 0)] * MAX_T)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CODECODE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n0 0\n",
    "1\n0 1\n",
    "1\n1 0\n",
    "1\n100 0\n",
    "1\n0 100\n",
    "1\n100 100\n",
    "1\n1 1\n",
])
suite.add_many("03_boundary", [
    document([(99, 99), (100, 100), (1, 1), (0, 0)]),
    document([(99, 100), (100, 99), (99, 0), (0, 99)]),
    document([(0, 100), (100, 0), (50, 50), (50, 100), (100, 50)]),
])
suite.add_many("04_structured", [
    document([(index, 50) for index in range(101)]),
    document([(50, index) for index in range(101)]),
    document([(index, index) for index in range(101)]),
    document([(index, 100 - index) for index in range(101)]),
    document([(100, 100)] * 50 + [(0, 0)] * 50),
    document([(index % 2 * 100, (index * 37) % 101) for index in range(200)]),
])
suite.add_many("05_adversarial", [
    "1\n0 2\n",
    "1\n0 50\n",
    "1\n50 0\n",
    "2\n0 100\n100 100\n",
    document([(10, 0), (0, 10), (1, 0), (0, 1)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(count)]),
    seeds=32, per_seed=400)


def exhaustive_blocks():
    pairs = [(x, y) for x in range(101) for y in range(101)]
    for index in range(0, len(pairs), 1000):
        yield f"g{index:04d}", document(pairs[index:index + 1000])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_zero_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 5  90 \n 12\t25 \n",
    "1\r\n5 90\r\n",
    "2\n\n5 90\n\n12 25\n",
    "1\n5 90 \n",
])
suite.add_many("11_state", [
    document([(5, 90), (5, 90), (5, 90)]),
    document([(5, 90), (90, 5), (5, 90), (90, 5)]),
    document([(index, (index * 13) % 101) for index in range(101)] * 2),
])
suite.add_many("12_numeric", [
    document([(100, 100), (0, 0), (100, 0), (0, 100)]),
    document([(99, 99), (1, 99), (99, 1), (1, 1)]),
    document([(50, 50), (51, 49), (49, 51)]),
])
suite.add("13_long_run", "single_pair_repeated", document([(37, 73)] * MAX_T))
suite.add("14_extreme", "mixed_extremes", document(
    [(0, 0), (100, 100), (0, 100), (100, 0), (50, 50)] * (MAX_T // 5) + [(100, 100)] * (MAX_T % 5)))
suite.add("15_envelope", "no_final_newline", "1\n5 90", raw=True)
suite.add_many("15_envelope", [
    "1\n90\t5\n",
    "1\n005 090\n",
    "2\r\n5 90\r\n12 25\r\n",
    "1 \n5 90 \n",
])
suite.skip("16_recursion", "no recursion or deep state is involved in one formula step")
suite.skip("17_memory", "the solution keeps only a few integers, with no allocation")
suite.skip("18_precision", "the percentage is an exact multiple of 0.01, nothing to round")
suite.skip("19_collision", "no hashing, sorting or keyed lookup appears in this arithmetic")
suite.add_many("20_heuristic_trap", [
    "2\n0 0\n100 100\n",
    "3\n0 50\n50 0\n1 0\n",
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
