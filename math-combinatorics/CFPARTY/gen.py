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

SAMPLE = "1\n3\n"


def formula(people):
    return max(0, people - 2)


def brute(people):
    pairs = list(itertools.combinations(range(people), 2))
    best = 0
    for mask in range(1 << len(pairs)):
        neighbours = [set() for _ in range(people)]
        for index, (first, second) in enumerate(pairs):
            if mask >> index & 1:
                neighbours[first].add(second)
                neighbours[second].add(first)
        alive = set(range(people))
        for stage in range(people):
            doomed = [vertex for vertex in alive
                      if len(neighbours[vertex] & alive) == stage]
            for vertex in doomed:
                alive.discard(vertex)
        best = max(best, len(alive))
    return best


for trial in range(1, 7):
    assert formula(trial) == brute(trial), trial


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        lines.append(str(formula(int(tokens[position]))))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for people in cases:
        text += f"{people}\n"
    return text


MAX_INPUT = document([100000] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([100000] * 99999 + [99999])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CFPARTY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3, 1]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([100000]),
    document([1, 100000]),
    document([2, 100000]),
    document([3, 100000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([7] * 50),
    document([index % 5 + 1 for index in range(200)]),
    document(sorted(index % 7 + 1 for index in range(150))),
])
suite.add_many("05_adversarial", [
    document([1, 2, 3, 4, 5]),
    document([100000, 1, 100000, 2]),
    document([99999, 100000]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100000) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    yield "n1_64", document(list(range(1, 65)))
    yield "n1_256", document(list(range(1, 257)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n",
    "1\n\n\n3\n\n",
    "2    \n   5    9   \n",
])
suite.add_many("11_state", [
    document([3, 3, 3]),
    document([100000, 1, 100000]),
    document([5, 4, 3, 2, 1, 2, 3, 4, 5]),
])
suite.add_many("12_numeric", [
    document([100000, 100000]),
    document([99998, 99999, 100000]),
    document([3, 2, 1]),
])
suite.add("13_long_run", "half_max", document([100000] * 50000))
suite.add("14_extreme", "max_tests_near_max", document([99999] * 100000))
suite.add("15_envelope", "no_final_newline", "1\n3", raw=True)
suite.add("15_envelope", "tabs", "1\n\t3\t\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\n")
suite.add("15_envelope", "leading_zeros", "1\n0000003\n")
suite.add("15_envelope", "trailing_spaces", "1\n3    \n")
suite.skip("16_recursion", "the answer is a closed-form subtraction, so there is no recursion depth to test")
suite.skip("17_memory", "a single 32-bit counter is the whole state, so no allocation can grow")
suite.skip("18_precision", "every value is an integer below 100000, exact in 32-bit arithmetic")
suite.skip("19_collision", "no hashing, map or keyed lookup appears anywhere in the solution")
suite.add("20_heuristic_trap", "clamp_trap", document([1, 1, 2, 3, 4]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
