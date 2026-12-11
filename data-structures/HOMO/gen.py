#!/usr/bin/env python3
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = ("11\ninsert 1\ninsert 2\ninsert 1\ninsert 4\ndelete 1\ndelete 3\n"
          "delete 2\ndelete 1\ninsert 4\ndelete 4\ndelete 4\n")


def parse(text):
    tokens = text.split()
    operations = [(tokens[2 * index + 1], int(tokens[2 * index + 2]))
                  for index in range(int(tokens[0]))]
    return operations


def oracle(text):
    counts = Counter()
    distinct = 0
    repeated = 0
    lines = []
    for kind, value in parse(text):
        if kind == "insert":
            if counts[value] == 0:
                distinct += 1
            if counts[value] == 1:
                repeated += 1
            counts[value] += 1
        elif counts[value] > 0:
            if counts[value] == 1:
                distinct -= 1
            if counts[value] == 2:
                repeated -= 1
            counts[value] -= 1
            if counts[value] == 0:
                del counts[value]
        homogeneous = repeated > 0
        heterogeneous = distinct > 1
        lines.append("both" if homogeneous and heterogeneous
                     else "homo" if homogeneous
                     else "hetero" if heterogeneous else "neither")
    return "\n".join(lines) + "\n"


def brute(operations):
    values = []
    lines = []
    for kind, value in operations:
        if kind == "insert":
            values.append(value)
        elif value in values:
            values.remove(value)
        homogeneous = any(values.count(entry) >= 2 for entry in set(values))
        heterogeneous = len(set(values)) >= 2
        lines.append("both" if homogeneous and heterogeneous
                     else "homo" if homogeneous
                     else "hetero" if heterogeneous else "neither")
    return lines


assert oracle(SAMPLE) == ("neither\nhetero\nboth\nboth\nhetero\nhetero\n"
                          "hetero\nneither\nhomo\nneither\nneither\n")

for trial in range(150):
    generator = random.Random(4100 + trial)
    operations = []
    for _ in range(generator.randint(1, 20)):
        kind = generator.choice(["insert", "insert", "delete"])
        operations.append((kind, generator.randint(1, 4)))
    text = f"{len(operations)}\n" + "".join(f"{kind} {value}\n"
                                            for kind, value in operations)
    assert oracle(text).splitlines() == brute(operations), operations


def document(operations):
    return f"{len(operations)}\n" + "".join(f"{kind} {value}\n"
                                            for kind, value in operations)


generator = random.Random(20261210)
MAX_OPERATIONS = [(generator.choice(["insert", "insert", "delete"]),
                   generator.randint(-10 ** 9, 10 ** 9)) for _ in range(100000)]
MAX_INPUT = document(MAX_OPERATIONS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("insert", index % 1000) for index in range(100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HOMO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("insert", 1)]),
    document([("delete", 1)]),
    document([("insert", 1), ("insert", 1)]),
    document([("insert", 1), ("insert", 2)]),
])
suite.add_many("03_boundary", [
    document([("insert", index % 997) for index in range(100000)]),
    document([("insert", 10 ** 9), ("insert", -10 ** 9)]),
    document([("delete", 5)] * 1000),
])
suite.add_many("04_structured", [
    document([("insert", index % 10) for index in range(100)]),
    document([("insert", 5)] * 100),
    document([("insert", index) for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([("insert", 1), ("insert", 2), ("delete", 1), ("delete", 2)]),
    document([("insert", 1), ("delete", 1), ("delete", 1)]),
    document([("insert", 1), ("insert", 1), ("delete", 1)]),
])


def random_block(rng, count):
    operations = [(rng.choice(["insert", "insert", "delete"]), rng.randint(1, 10))
                  for _ in range(rng.randint(1, 30))]
    return document(operations)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    alphabet = [("insert", 2), ("insert", 3), ("delete", 2), ("delete", 3)]
    cases = []
    for length in (1, 2, 3):
        for sequence in itertools.product(alphabet, repeat=length):
            cases.append(list(sequence))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_inserts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n insert  1 \n delete  1 \n",
    "2\r\ninsert 1\r\ndelete 1\r\n",
])
suite.add_many("11_state", [
    document([("insert", 4), ("insert", 4), ("delete", 4)]),
    document([("insert", 4), ("insert", 5), ("delete", 4)]),
])
suite.add("12_numeric", "extreme_values",
          document([("insert", 10 ** 9), ("insert", -10 ** 9), ("delete", 10 ** 9)]))
suite.add("13_long_run", "long_case",
          document([("insert", index % 100) for index in range(100000)]))
suite.add("14_extreme", "combined_maxima",
          document([("insert", index % 50000) for index in range(50000)] +
                   [("delete", index % 50000) for index in range(50000)]))
suite.add("15_envelope", "no_final_newline", "1\ninsert 1", raw=True)
suite.add("15_envelope", "tabs", "1\ninsert\t1\n")
suite.skip("16_recursion", "the counting pass is iterative")
suite.skip("17_memory", "a hash map with at most one entry per distinct value")
suite.skip("18_precision", "values below 10^9 are exact and counts are small")
suite.skip("19_collision", "the standard library hash map handles collisions internally")
suite.skip("20_heuristic_trap", "the count invariants are exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
