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

SAMPLE = ("2\n2 4\n1 6102\n1 6103\n2 6102\n2 6103\n"
          "2 4\n1 6102\n1 6102\n2 6102\n2 6103\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        students, records = int(tokens[position]), int(tokens[position + 1])
        position += 2
        pairs = []
        for _ in range(records):
            pairs.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((students, pairs))
    return cases


def oracle(text):
    lines = []
    for index, (students, pairs) in enumerate(parse(text), 1):
        seen = set()
        duplicated = False
        for pair in pairs:
            if pair in seen:
                duplicated = True
                break
            seen.add(pair)
        lines.append(f"Scenario #{index}: {'impossible' if duplicated else 'possible'}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Scenario #1: possible\nScenario #2: impossible\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{students} {len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)
        for students, pairs in cases)


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(20):
    students = generator.randint(1, 10000)
    pairs = [(generator.randint(1, students), generator.randint(1000, 9999))
             for _ in range(5000)]
    MAX_CASES.append((students, pairs))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10000, [(index % 10000 + 1, 1000 + index % 9000)
                               for index in range(100000)])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RPLD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(1, [(1, 1000)])]),
    document([(2, [(1, 1000), (1, 1000)])]),
    document([(2, [(1, 1000), (2, 1000)])]),
    document([(3, [(1, 1000), (1, 1001)])]),
])
suite.add_many("03_boundary", [
    document([(10000, [])]),
    document([(1, [(1, 1000)] * 2)]),
    document([(10000, [(index, 1000) for index in range(1, 10001)])]),
])
suite.add_many("04_structured", [
    document([(3, [(index % 3 + 1, 1000 + index % 5) for index in range(15)])]),
    document([(3, [(index % 3 + 1, 1000 + index) for index in range(15)])]),
    document([(2, [(1, 1000)] * 5)]),
])
suite.add_many("05_adversarial", [
    document([(2, [(1, 1000), (2, 1000), (1, 1000)])]),
    document([(2, [(1, 1000), (1, 1001), (2, 1000), (2, 1001)])]),
])

suite.random_cases(lambda rng, count: document([
    (rng.randint(1, 20), [(rng.randint(1, 20), rng.randint(1000, 1005))
                         for _ in range(rng.randint(0, 30))])]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for pairs in itertools.product([(1, 1000), (1, 1001), (2, 1000)], repeat=3):
        cases.append((2, list(pairs)))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_unique", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  2 \n 1  1000 \n 2  1000 \n",
    "1\r\n2 2\r\n1 1000\r\n2 1000\r\n",
])
suite.add("12_numeric", "code_edges", document([(1, [(1, 1000), (1, 9999)])]))
suite.add("13_long_run", "many_records", document([(100, [(index % 100 + 1, 1000 + index % 9000)
                                                           for index in range(20000)])]))
suite.add("14_extreme", "combined_maxima",
          document([(10000, [(index % 10000 + 1, 1000 + index % 9000) for index in range(99999)] +
                     [(1, 1000)])]))
suite.add("15_envelope", "no_final_newline", "1\n10 1\n10 1000", raw=True)
suite.add("15_envelope", "tabs", "1\n10\t1\n10\t1000\n")
suite.skip("11_state", "each scenario uses a fresh set")
suite.skip("16_recursion", "sorting is iterative")
suite.skip("17_memory", "one array of a hundred thousand keys")
suite.skip("18_precision", "keys are small exact integers")
suite.skip("19_collision", "keys are compared exactly after sorting")
suite.skip("20_heuristic_trap", "the duplicate check is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
