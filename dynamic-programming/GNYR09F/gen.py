#!/usr/bin/env python3
import itertools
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

SAMPLE = ("10\n1 5 2\n2 20 8\n3 30 17\n4 40 24\n5 50 37\n6 60 52\n"
          "7 70 59\n8 80 73\n9 90 84\n10 100 90\n")
LIMIT = 100


def build_table():
    table = [[[0, 0] for _ in range(LIMIT + 1)] for _ in range(LIMIT + 1)]
    table[1][0][0] = 1
    table[1][0][1] = 1
    for length in range(2, LIMIT + 1):
        for pairs in range(length):
            for last in (0, 1):
                ways = table[length - 1][pairs][last]
                if not ways:
                    continue
                table[length][pairs][0] += ways
                table[length][pairs + last][1] += ways
    return table


TABLE = build_table()


def parse(text):
    tokens = text.split()
    return [tuple(int(tokens[index + offset]) for offset in range(3))
            for index in range(1, 3 * int(tokens[0]) + 1, 3)]


def oracle(text):
    return "\n".join(f"{identifier} {TABLE[length][pairs][0] + TABLE[length][pairs][1]}"
                     for identifier, length, pairs in parse(text)) + "\n"


assert oracle(SAMPLE) == ("1 6\n2 63426\n3 1861225\n4 168212501\n5 44874764\n"
                          "6 160916\n7 22937308\n8 99167\n9 15476\n10 23076518\n")

for length in range(1, 13):
    counts = {}
    for bits in itertools.product((0, 1), repeat=length):
        pairs = sum(bits[index] * bits[index + 1] for index in range(length - 1))
        counts[pairs] = counts.get(pairs, 0) + 1
    for pairs, ways in counts.items():
        assert TABLE[length][pairs][0] + TABLE[length][pairs][1] == ways, (length, pairs)


def document(triples):
    return f"{len(triples)}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in triples)


generator = random.Random(20261210)
MAX_TRIPLES = []
for index in range(1000):
    length = generator.randint(1, LIMIT)
    fitting = [pairs for pairs in range(length)
               if TABLE[length][pairs][0] + TABLE[length][pairs][1] < 2 ** 31]
    pairs = generator.choice(fitting)
    MAX_TRIPLES.append((index + 1, length, pairs))
MAX_INPUT = document(MAX_TRIPLES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(index + 1, 100, 90) for index in range(200)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GNYR09F", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 0)]),
    document([(1, 2, 0)]),
    document([(1, 2, 1)]),
    document([(1, 3, 1)]),
    document([(1, 4, 2)]),
])
suite.add_many("03_boundary", [
    document([(1, 100, 90)]),
    document([(1, 100, 99)]),
    document([(2, 1, 0)]),
])
suite.add_many("04_structured", [
    document([(1, length, length - 1) for length in range(1, 21)]),
    document([(1, length, 0) for length in range(1, 21)]),
    document([(index, 20, index % 10) for index in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(1, 100, 90), (2, 90, 84)]),
    document([(1, 60, 52)]),
    document([(1, 80, 73)]),
])

suite.random_cases(lambda rng, count: document(
    [(index + 1, rng.randint(1, 30), rng.randint(0, 10)) for index in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    triples = [(index, length, pairs) for length in range(1, 9)
               for pairs in range(length) for index in (1,)]
    for start in range(0, len(triples), 10):
        yield f"g{start:03d}", document(triples[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_hundred_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  5  2 \n",
    "1\r\n1 5 2\r\n",
])
suite.add("12_numeric", "largest_length", document([(1, 100, 90), (2, 100, 99)]))
suite.add("13_long_run", "many_lines", document(MAX_TRIPLES[:500]))
suite.add("14_extreme", "combined_maxima", document([(index + 1, 100, 90) for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n1 5 2", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t5\t2\n")
suite.skip("11_state", "every data set recomputes nothing from a shared table")
suite.skip("16_recursion", "the table is filled iteratively")
suite.skip("17_memory", "a hundred by hundred by two table")
suite.skip("18_precision", "unsigned 64-bit arithmetic is exact modulo 2^64 and queried results fit 32 bits")
suite.skip("19_collision", "the table is indexed directly by length and pairs")
suite.skip("20_heuristic_trap", "the dynamic program is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
