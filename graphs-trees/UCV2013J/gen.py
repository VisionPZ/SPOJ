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

SAMPLE = "6 4 3 2 6 0 3\n7 1 1 1 2 1 2 1\n0\n"


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        node_count = int(tokens[position])
        position += 1
        if node_count == 0:
            break
        total = 0
        for index in range(1, node_count + 1):
            value = int(tokens[position])
            position += 1
            if index * 2 > node_count:
                total += value
        lines.append(str(total))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n6\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)} " + " ".join(map(str, values)) + "\n"
    return text + "0\n"


generator = random.Random(20261210)
MAX_INPUT = document([[100] * 1000000])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[100]] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("UCV2013J", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[100]]),
    document([[1, 2]]),
    document([[10, 20, 30]]),
])
suite.add_many("03_boundary", [
    document([[5]]),
    document([[5, 5]]),
    document([[5, 5, 5]]),
    document([[5] * 1023]),
    document([[5] * 1024]),
    document([[5] * 1025]),
])
suite.add_many("04_structured", [
    document([list(range(101))]),
    document([list(range(100, -1, -1))]),
    document([[7] * 100]),
    document([[100 if index % 2 else 0 for index in range(100)]]),
    document([[index % 3 * 50 for index in range(101)]]),
])
suite.add_many("05_adversarial", [
    document([[0] * 100]),
    document([[100] * 100]),
    document([[100 if index % 2 else 0 for index in range(999)]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 3)):
        size = rng.choice([rng.randint(1, 20), rng.randint(1, 200),
                           rng.randint(1, 2000)])
        cases.append([rng.randint(0, 100) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in range(1, 6):
        for values in itertools.product(range(3), repeat=size):
            cases.append(list(values))
    for index in range(0, len(cases), 25):
        yield f"g{index:04d}", document(cases[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_nodes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_single_leaves", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 6  4 3 2 6 0 3 \n 0 \n",
    "6 4 3 2 6 0 3\r\n7 1 1 1 2 1 2 1\r\n0\r\n",
    "6 4 3\n2 6 0 3\n0\n",
])
suite.add_many("11_state", [
    document([[1, 2, 3], [1, 2, 3]]),
    document([[9, 8, 7, 6, 5], [5]]),
    document([[100] * 7, [0] * 7]),
])
suite.add("12_numeric", "max_valence_even", document([[100] * 100000]))
suite.add("13_long_run", "many_cases",
          document([[index % 101 for index in range(1000)] for _ in range(100)]))
suite.add("14_extreme", "max_nodes_mixed",
          document([[100 if index % 2 == 0 else 0 for index in range(1000000)]]))
suite.add("15_envelope", "no_final_newline", "6 4 3 2 6 0 3\n0", raw=True)
suite.add("15_envelope", "tabs", "6\t4\t3\t2\t6\t0\t3\n0\n")
suite.skip("16_recursion", "the complete tree is read as a flat array, so no recursion occurs")
suite.skip("17_memory", "values are summed while streaming, so memory stays a fixed buffer")
suite.skip("18_precision", "every valence and leaf total is an exact integer")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the leaf test 2i > N is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
