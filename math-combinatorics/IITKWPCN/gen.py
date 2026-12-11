#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n1 1\n1 2\n"


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        white, black = int(tokens[2 * index + 1]), int(tokens[2 * index + 2])
        lines.append(f"{1.0 if black % 2 else 0.0:.6f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1.000000\n0.000000\n"


@lru_cache(maxsize=None)
def probability(white, black):
    if white + black == 1:
        return Fraction(1) if black == 1 else Fraction(0)
    total = Fraction(0)
    weight = Fraction(0)
    pairs = [(white * (white - 1) // 2, 'ww'), (white * black, 'wb'),
             (black * (black - 1) // 2, 'bb')]
    combinations = sum(count for count, _ in pairs)
    for count, kind in pairs:
        if count == 0:
            continue
        weight += Fraction(count, combinations)
        if kind == 'ww':
            total += Fraction(count, combinations) * probability(white - 1, black)
        elif kind == 'wb':
            total += Fraction(count, combinations) * probability(white - 1, black)
        else:
            total += Fraction(count, combinations) * probability(white + 1, black - 2)
    return total


for white in range(0, 7):
    for black in range(0, 7):
        if white + black == 0:
            continue
        expected = Fraction(1) if black % 2 else Fraction(0)
        assert probability(white, black) == expected, (white, black, probability(white, black))


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{w} {b}\n" for w, b in pairs)


generator = random.Random(20261210)
MAX_PAIRS = [(generator.randint(0, 10 ** 8), generator.randint(0, 10 ** 8))
             for _ in range(10 ** 4)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10 ** 8, 10 ** 8)] * 10 ** 3)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITKWPCN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 0)]),
    document([(0, 1)]),
    document([(1, 1)]),
    document([(2, 1)]),
    document([(3, 1)]),
    document([(4, 1)]),
])
suite.add_many("03_boundary", [
    document([(0, 10 ** 8)]),
    document([(10 ** 8, 0)]),
    document([(10 ** 8, 10 ** 8)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1, 51)]),
    document([(index, 2 * index) for index in range(1, 51)]),
    document([(0, index) for index in range(1, 51)]),
])
suite.add_many("05_adversarial", [
    document([(0, 1), (0, 2), (0, 3)]),
    document([(5, 1), (5, 2), (5, 3)]),
])


def random_block(rng, count):
    pairs = []
    for _ in range(5):
        white = rng.randint(0, 10 ** 8)
        black = rng.randint(0, 10 ** 8)
        if white + black == 0:
            white = 1
        pairs.append((white, black))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(white, black) for white in range(0, 7) for black in range(0, 7)
             if white + black]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  1 \n",
    "1\r\n1 1\r\n",
])
suite.add("12_numeric", "maximum_values", document([(10 ** 8, 10 ** 8), (10 ** 8, 10 ** 8 - 1)]))
suite.add("13_long_run", "many_pairs", document([(99999999, 99999999)] * 100))
suite.add("14_extreme", "combined_maxima", document([(10 ** 8 - 2, 10 ** 8 - 2)] * 100))
suite.add("15_envelope", "no_final_newline", "2\n1 1\n1 2", raw=True)
suite.add("15_envelope", "tabs", "2\t1\t1\t1\t2\n")
suite.skip("11_state", "each pair is independent arithmetic")
suite.skip("16_recursion", "the closed form has no recursion; the oracle recursion is shallow")
suite.skip("17_memory", "two 64-bit scalars are the whole state")
suite.skip("18_precision", "the probability is exactly 0 or 1")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the parity invariant is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
