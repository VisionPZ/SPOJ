#!/usr/bin/env python3
"""Example hard-case generator: replace the oracle and builders with the problem's.

The suite writes in/<class>_<label>.txt, out/<class>_<label>.out and
in/MANIFEST.{tsv,json}; skills/spoj/tools/pre_submit.sh refuses a kit whose manifest is
incomplete or inconsistent.
"""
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

MAX_VALUE = 10 ** 9


def oracle(text):
    tokens = text.split()
    cursor = 0
    count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(count):
        first = int(tokens[cursor]); second = int(tokens[cursor + 1]); cursor += 2
        answers.append(str(first + second))
    return "\n".join(answers) + "\n"


def block(pairs):
    return str(len(pairs)) + "\n" + "".join(f"{first} {second}\n" for first, second in pairs)


def max_block(count):
    return block([(MAX_VALUE, MAX_VALUE)] * count)


def random_block(rng, count):
    return block([(rng.randint(0, MAX_VALUE), rng.randint(0, MAX_VALUE))
                  for _ in range(count)])


def exhaustive_blocks():
    pairs = [(first, second) for first in range(10) for second in range(10)]
    for start in range(0, len(pairs), 25):
        yield f"c{start:03d}", block(pairs[start:start + 25])


assert oracle("1\n1 2\n") == "3\n"
assert oracle("2\n0 0\n1000000000 1000000000\n") == "0\n2000000000\n"
assert oracle("1\n999999999 1\n") == "1000000000\n"

suite = Suite("TEMPLATE", oracle, ROOT, level=2,
              max_input_bytes=1800000, max_output_bytes=1100000)
suite.sample("1\n1 2\n")
suite.add_many("02_tiny", [
    "1\n0 0\n",
    "1\n0 5\n",
    "1\n5 0\n",
    "2\n0 0\n1 1\n",
    "3\n1 0\n0 1\n0 0\n",
])
suite.add_many("03_boundary", [
    block([(0, MAX_VALUE)]),
    block([(MAX_VALUE, 0)]),
    block([(MAX_VALUE - 1, 1)]),
    block([(1, MAX_VALUE - 1)]),
    block([(MAX_VALUE, MAX_VALUE)] * 1000),
])
suite.add_many("04_structured", [
    block([(7, 7)] * 64),
    block([(index, index) for index in range(64)]),
    block([(index, index) for index in range(63, -1, -1)]),
    block([(0, MAX_VALUE) if index % 2 == 0 else (MAX_VALUE, 0)
           for index in range(64)]),
    block([(3, 5), (3, 5), (3, 5), (5, 3), (0, 0), (0, 0)]),
])
suite.add_many("05_adversarial", [
    max_block(1),
    max_block(2000),
    block([(MAX_VALUE, MAX_VALUE - 1)] * 5000),
    block([(MAX_VALUE - 1, MAX_VALUE - 1)] * 5000),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", max_block(80000))
suite.add("09_max_output", "full", max_block(100000))
suite.add_many("10_format", [
    "1\n\n1 2\n",
    "1\n  1   2  \n",
    "2\n1 2\n\n3 4\n",
    "1\r\n1 2\r\n",
    "2\n1 2\n3 4\n\n",
])
suite.add_many("11_state", [
    block([(5, 7)] * 5000),
    block([(5, 7), (5, 7), (9, 11), (9, 11)] * 250),
    block([(index % 97, index % 89) for index in range(5000)]),
])
suite.add_many("12_numeric", [
    block([(MAX_VALUE, MAX_VALUE), (MAX_VALUE - 1, MAX_VALUE - 1)]),
    block([(0, MAX_VALUE), (MAX_VALUE, 0), (1, 1)]),
])
suite.add("13_long_run", "many_pairs", block([(index % MAX_VALUE, index % 997) for index in range(80000)]))
suite.add("14_extreme", "combined", block([(MAX_VALUE, MAX_VALUE - 1)] * 80000))
suite.add("15_envelope", "no_newline", "1\n1 2", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t2\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0000001 0000002\n", raw=True)
suite.add("17_memory", "max_block", block([(MAX_VALUE, MAX_VALUE)] * 80000))
suite.skip("16_recursion", "The template sums independent pairs in a loop; the statement has no recursive structure.")
suite.skip("18_precision", "The template adds integers exactly; the statement has no floating-point values.")
suite.skip("19_collision", "The template reads scalars and uses no hash container, so collisions cannot occur.")
suite.skip("20_heuristic_trap", "The template computes an exact sum; there is no heuristic choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
