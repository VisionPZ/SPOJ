#!/usr/bin/env python3
import random
import sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n1 2\n2 3\n3 4\n"
LIMIT = 64


def parse(text):
    tokens = text.split()
    return [(int(tokens[index]), int(tokens[index + 1]))
            for index in range(1, 2 * int(tokens[0]) + 1, 2)]


def oracle(text):
    return "\n".join(f"{identifier} {comb(length + 9, 9)}"
                     for identifier, length in parse(text)) + "\n"


assert oracle(SAMPLE) == "1 55\n2 220\n3 715\n"

table = [0] * (LIMIT + 1)
table[0] = 1
for _ in range(10):
    for length in range(1, LIMIT + 1):
        table[length] += table[length - 1]
for length in range(1, LIMIT + 1):
    assert table[length] == comb(length + 9, 9), length


def document(triples):
    return f"{len(triples)}\n" + "".join(f"{a} {b}\n" for a, b in triples)


generator = random.Random(20261210)
MAX_TRIPLES = [(index + 1, generator.randint(1, LIMIT)) for index in range(1000)]
MAX_INPUT = document(MAX_TRIPLES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(index + 1, LIMIT) for index in range(1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NY10E", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(1, 3)]),
    document([(1, 64)]),
])
suite.add_many("03_boundary", [
    document([(2, LIMIT)]),
    document([(2, 1)]),
    document([(1, 63), (2, 64)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1, 21)]),
    document([(index, 65 - index) for index in range(1, 21)]),
    document([(index, 5) for index in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(index, LIMIT) for index in range(1, 21)]),
    document([(index, 1) for index in range(1, 21)]),
])

suite.random_cases(lambda rng, count: document(
    [(index + 1, rng.randint(1, LIMIT)) for index in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    triples = [(length, length) for length in range(1, LIMIT + 1)]
    for start in range(0, len(triples), 8):
        yield f"g{start:03d}", document(triples[start:start + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  4 \n",
    "1\r\n1 4\r\n",
])
suite.add("12_numeric", "largest_length", document([(5, LIMIT)]))
suite.add("13_long_run", "many_lines", document(MAX_TRIPLES[:500]))
suite.add("14_extreme", "combined_maxima", document([(index + 1, LIMIT) for index in range(200)]))
suite.add("15_envelope", "no_final_newline", "1\n1 4", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t4\n")
suite.skip("11_state", "each data set is a fresh lookup")
suite.skip("16_recursion", "the table is filled iteratively")
suite.skip("17_memory", "one array of sixty-five 64-bit counts")
suite.skip("18_precision", "the largest count C(73,9) fits 64 bits")
suite.skip("19_collision", "the table is indexed directly by length")
suite.skip("20_heuristic_trap", "the stars-and-bars count is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
