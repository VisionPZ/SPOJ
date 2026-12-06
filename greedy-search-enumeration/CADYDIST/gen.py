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

MAX_VALUE = 100000


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    answers = []
    while cursor < len(tokens):
        count = tokens[cursor]
        cursor += 1
        if count == 0:
            break
        sizes = tokens[cursor:cursor + count]
        cursor += count
        prices = tokens[cursor:cursor + count]
        cursor += count
        total = sum(size * price for size, price in zip(sorted(sizes), sorted(prices, reverse=True)))
        answers.append(str(total))
    return "\n".join(answers) + "\n"


def block(cases):
    parts = []
    for sizes, prices in cases:
        parts.append(str(len(sizes)))
        parts.append(" ".join(str(value) for value in sizes))
        parts.append(" ".join(str(value) for value in prices))
    parts.append("0")
    return "\n".join(parts) + "\n"


def random_block(rng, count):
    cases = []
    for _ in range(max(1, count // 20)):
        size = rng.randint(1, 30)
        cases.append(([rng.randint(1, MAX_VALUE) for _ in range(size)],
                      [rng.randint(1, MAX_VALUE) for _ in range(size)]))
    return block(cases)


def exhaustive_blocks():
    cases = []
    values = [1, 2, 3]
    for sizes in itertools.permutations(values):
        for prices in itertools.permutations(values):
            cases.append((list(sizes), list(prices)))
    for start in range(0, len(cases), 10):
        yield f"g{start:02d}", block(cases[start:start + 10])


assert oracle("4\n1 1 1 1\n2 2 2 2\n5\n10 80 37 22 109\n6 8 8 20 15\n0\n") == "8\n2120\n"
assert oracle("1\n100000\n100000\n0\n") == "10000000000\n"
assert oracle("2\n1 5\n2 9\n0\n") == "19\n"

sample = "4\n1 1 1 1\n2 2 2 2\n5\n10 80 37 22 109\n6 8 8 20 15\n0\n"
suite = Suite("CADYDIST", oracle, ROOT, level=2,
              max_input_bytes=12000000, max_output_bytes=200000)
suite.sample(sample)
suite.add_many("02_tiny", [
    block([([1], [1])]),
    block([([1], [MAX_VALUE])]),
    block([([MAX_VALUE], [MAX_VALUE])]),
    block([([5, 5], [7, 9])]),
    block([([1, 2, 3], [6, 5, 4])]),
])
suite.add_many("03_boundary", [
    block([([MAX_VALUE] * 100000, [MAX_VALUE] * 100000)]),
    block([([1] * 100000, [MAX_VALUE] * 100000)]),
    block([([MAX_VALUE] * 100000, [1] * 100000)]),
])
suite.add_many("04_structured", [
    block([([1, 2, 3, 4, 5], [5, 4, 3, 2, 1])]),
    block([([5, 4, 3, 2, 1], [1, 2, 3, 4, 5])]),
    block([([7] * 100, [7] * 100)]),
    block([([1, 2] * 50, [2, 1] * 50)]),
])
suite.add_many("05_adversarial", [
    block([([random.Random(seed).randint(1, MAX_VALUE) for _ in range(100000)],
            [random.Random(seed + 100).randint(1, MAX_VALUE) for _ in range(100000)]) for seed in range(5)]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "cases", block([([random.Random(seed + 200).randint(1, MAX_VALUE) for _ in range(100000)],
                                           [random.Random(seed + 300).randint(1, MAX_VALUE) for _ in range(100000)]) for seed in range(10)]))
suite.add("09_max_output", "lines", block([([MAX_VALUE], [MAX_VALUE]) for _ in range(20000)]))
suite.add_many("10_format", [
    sample.replace("\n", "\r\n"),
    " 4   1 1 1 1   2 2 2 2 \n5 10 80 37 22 109 6 8 8 20 15 0\n",
])
suite.add_many("11_state", [
    block([([1, 2, 3], [6, 5, 4]), ([4, 5], [1, 2]), ([1, 2, 3], [6, 5, 4])] * 10),
    block([([MAX_VALUE] * 100, [1] * 100), ([1] * 100, [MAX_VALUE] * 100)] * 10),
])
suite.add_many("12_numeric", [
    block([([MAX_VALUE - 1] * 100000, [MAX_VALUE] * 100000)]),
    block([([MAX_VALUE - 2] * 100000, [1] * 100000)]),
    block([([1, MAX_VALUE], [MAX_VALUE, 1])]),
])
suite.add("13_long_run", "many_small", block([([random.Random(seed).randint(1, MAX_VALUE)],
                                               [random.Random(seed + 1).randint(1, MAX_VALUE)]) for seed in range(30000)]))
suite.add("14_extreme", "max_cases", block([([MAX_VALUE] * 100000, [MAX_VALUE] * 100000) for _ in range(5)]))
suite.add("15_envelope", "crlf", "1\r\n2\r\n3\r\n0\r\n", raw=True)
suite.add("15_envelope", "no_newline", "1\n1\n1", raw=True)
suite.add("15_envelope", "tabs", "1\t1\n1\t1\n0\n", raw=True)
suite.add("15_envelope", "zeros", "0001\n000001\n000001\n0000\n", raw=True)
suite.add("17_memory", "max_table", block([([MAX_VALUE - 1] * 100000, [MAX_VALUE - 2] * 100000)]))
suite.skip("16_recursion", "The solution is an iterative counting pass; the statement has no nested structure to recurse over.")
suite.skip("18_precision", "All costs are integers held in int64; the statement has no fractional values or ties.")
suite.skip("19_collision", "Values are counted in arrays indexed by value, not stored in a hash container, so collisions cannot occur.")
suite.skip("20_heuristic_trap", "Pairing sorted sizes with reverse-sorted prices is exact by an exchange argument; there is no heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
