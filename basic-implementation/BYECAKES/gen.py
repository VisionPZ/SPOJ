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

SAMPLE = "2 3 4 5 1 1 1 1\n3 6 9 0 1 2 3 4\n-1 -1 -1 -1 -1 -1 -1 -1\n"


def parse(text):
    tokens = text.split()
    cases = []
    for index in range(0, len(tokens), 8):
        values = [int(tokens[index + offset]) for offset in range(8)]
        if values[0] == -1:
            break
        cases.append((values[:4], values[4:]))
    return cases


def oracle(text):
    lines = []
    for have, need in parse(text):
        cakes = max((have[index] + need[index] - 1) // need[index] for index in range(4))
        lines.append(" ".join(str(cakes * need[index] - have[index]) for index in range(4)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3 2 1 0\n0 0 0 12\n"


def brute(have, need):
    cakes = 0
    while any(cakes * need[index] < have[index] for index in range(4)):
        cakes += 1
    return [cakes * need[index] - have[index] for index in range(4)]


for trial in range(150):
    generator = random.Random(7100 + trial)
    have = [generator.randint(0, 20) for _ in range(4)]
    need = [generator.randint(1, 10) for _ in range(4)]
    text = " ".join(map(str, have + need)) + "\n-1 -1 -1 -1 -1 -1 -1 -1\n"
    assert [int(value) for value in oracle(text).split()] == brute(have, need), (have, need)


def document(cases):
    return "".join(" ".join(map(str, have + need)) + "\n" for have, need in cases) \
        + "-1 -1 -1 -1 -1 -1 -1 -1\n"


generator = random.Random(20261210)
MAX_CASES = [([generator.randint(0, 1000) for _ in range(4)],
              [generator.randint(1, 1000) for _ in range(4)]) for _ in range(2000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([0] * 4, [1000] * 4)] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BYECAKES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([0] * 4, [1] * 4)]),
    document([([1] * 4, [1] * 4)]),
    document([([1, 0, 0, 0], [1, 1, 1, 1])]),
    document([([0, 0, 0, 0], [2, 2, 2, 2])]),
    document([([7, 7, 7, 7], [3, 3, 3, 3])]),
    document([([1, 2, 3, 4], [4, 3, 2, 1])]),
    document([([10, 0, 10, 0], [3, 7, 3, 7])]),
    document([([4, 4, 4, 4], [1, 1, 1, 1])]),
])
suite.add_many("03_boundary", [
    document([([1000] * 4, [1000] * 4)]),
    document([([0] * 4, [1000] * 4)]),
    document([([1000] * 4, [1] * 4)]),
])
suite.add_many("04_structured", [
    document([([index] * 4, [index + 1] * 4) for index in range(20)]),
    document([([0, 1, 2, 3], [3, 2, 1, 1])]),
    document([([index, 20 - index, index, 20 - index], [5] * 4) for index in range(20)]),
])
suite.add_many("05_adversarial", [
    document([([0] * 4, [1] * 4), ([1] * 4, [1] * 4)]),
    document([([999, 0, 999, 0], [1, 1000, 1, 1000])]),
])

suite.random_cases(lambda rng, count: document([
    ([rng.randint(0, 1000) for _ in range(4)], [rng.randint(1, 1000) for _ in range(4)])
    for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for have in ([0, 0, 0, 0], [1, 2, 3, 4], [5, 0, 5, 0]):
        for need in ([1, 1, 1, 1], [2, 3, 4, 5]):
            cases.append((have, need))
    for start in range(0, len(cases), 4):
        yield f"g{start:03d}", document(cases[start:start + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "big_numbers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  3  4  5  1  1  1  1 \n -1 -1 -1 -1 -1 -1 -1 -1 \n",
    "2 3 4 5 1 1 1 1\r\n-1 -1 -1 -1 -1 -1 -1 -1\r\n",
])
suite.add("12_numeric", "maximum_values", document([([999] * 4, [1] * 4)]))
suite.add("13_long_run", "many_cases", document(MAX_CASES[:1000]))
suite.add("14_extreme", "combined_maxima", document([([0] * 4, [1] * 4)] * 500))
suite.add("15_envelope", "no_final_newline", "2 3 4 5 1 1 1 1", raw=True)
suite.add("15_envelope", "tabs", "2\t3\t4\t5\t1\t1\t1\t1\n-1 -1 -1 -1 -1 -1 -1 -1\n")
suite.skip("11_state", "each case is independent with local scalars")
suite.skip("16_recursion", "a single maximum over four values")
suite.skip("17_memory", "eight integers of state")
suite.skip("18_precision", "products stay below a million")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the ceiling maximum is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
