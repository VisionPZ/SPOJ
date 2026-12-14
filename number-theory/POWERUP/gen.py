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

MOD = 1000000007
LIMIT = 2**31 - 1
SENTINEL = (-1, -1, -1)


def solve(a, b, c):
    if b == 0 and c > 0:
        return 1
    reduced = a % MOD
    if reduced == 0:
        return 0
    return pow(reduced, pow(b, c, MOD - 1), MOD)


def exact(a, b, c):
    return pow(a, b**c, MOD)


for a in range(0, 6):
    for b in range(0, 6):
        for c in range(0, 7):
            assert solve(a, b, c) == exact(a, b, c), (a, b, c)
for trial in range(300):
    generator = random.Random(99100 + trial)
    a = generator.randint(0, 30)
    b = generator.randint(0, 8)
    c = generator.randint(0, 5)
    assert solve(a, b, c) == exact(a, b, c), (a, b, c)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    lines = []
    for position in range(0, len(tokens) - 2, 3):
        a, b, c = tokens[position:position + 3]
        if (a, b, c) == SENTINEL:
            break
        lines.append(str(solve(a, b, c)))
    return "".join(line + "\n" for line in lines)


SAMPLE = "2 2 2\n3 4 5\n-1 -1 -1\n"
assert oracle(SAMPLE) == "16\n763327764\n"


def document(triples, sentinel=True):
    text = "".join(f"{a} {b} {c}\n" for a, b, c in triples)
    if sentinel:
        text += "-1 -1 -1\n"
    return text


MAX_LINES = 50000
MAX_RNG = random.Random(20261214)
MAX_TRIPLES = [(MAX_RNG.randint(0, LIMIT), MAX_RNG.randint(0, LIMIT),
                MAX_RNG.randint(0, LIMIT)) for _ in range(MAX_LINES)]
MAX_INPUT = document(MAX_TRIPLES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_POOL = [(MOD - 1, 3, 1), (MOD - 1, 5, 3), (MOD - 1, 7, 2)]
OUTPUT_TRIPLES = [OUTPUT_POOL[index % len(OUTPUT_POOL)]
                  for index in range(MAX_LINES)]
MAX_OUTPUT = document(OUTPUT_TRIPLES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert all(len(line) == 10 for line in MAX_OUTPUT_EXPECTED.split())

EXTREME_POOL = [(LIMIT, LIMIT, LIMIT), (LIMIT, 0, LIMIT), (0, LIMIT, LIMIT),
                (MOD, LIMIT, LIMIT), (LIMIT, MOD - 1, LIMIT),
                (LIMIT, LIMIT, 0), (MOD - 1, MOD - 1, MOD - 1)]
EXTREME_TRIPLES = [EXTREME_POOL[index % len(EXTREME_POOL)]
                   for index in range(7000)]
EXTREME_INPUT = document(EXTREME_TRIPLES)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

suite = Suite("POWERUP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0, 0)]),
    document([(0, 0, 1)]),
    document([(0, 1, 0)]),
    document([(1, 0, 0)]),
    document([(1, 1, 1)]),
    document([(2, 2, 2)], sentinel=False),
])
suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT, LIMIT)]),
    document([(LIMIT, 0, LIMIT)]),
    document([(0, LIMIT, LIMIT)]),
    document([(LIMIT, LIMIT, 0)]),
    document([(0, 0, LIMIT)]),
    document([(LIMIT, 1, 1)]),
])
suite.add_many("04_structured", [
    document([(index, index, index) for index in range(1, 101)]),
    document([(index, 101 - index, index) for index in range(1, 101)]),
    document([(777, 777, 777)] * 100),
    document([(3, 5, 1), (5, 3, 1)] * 50),
    document([(123456789, 987654321, 12345)] * 40),
])
suite.add_many("05_adversarial", [
    document([(MOD, 2, 3), (2 * MOD, 2, 3), (MOD - 1, 2, 3), (MOD + 1, 2, 3)]),
    document([(0, 0, 5)] * 5 + [(0, 0, 0)] * 5),
    document([(2, 0, 0), (2, 0, 5), (2, 5, 0)]),
    document([(2, 2, 30), (2, 2, 31), (2, 2, 32)]),
])

EDGE = [0, 1, 2, MOD - 2, MOD - 1, MOD, MOD + 1, 2 * MOD, LIMIT - 1, LIMIT]


def random_triple(generator):
    values = []
    for _ in range(3):
        if generator.random() < 0.4:
            values.append(generator.choice(EDGE))
        else:
            values.append(generator.randint(0, LIMIT))
    return tuple(values)


suite.random_cases(lambda generator, count: document(
    [random_triple(generator) for _ in range(count)]), seeds=32, per_seed=40)


def exhaustive_blocks():
    cases = [(a, b, c) for a in range(4) for b in range(4) for c in range(4)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])
    cases = [(a, b, c) for a in range(2) for b in range(3) for c in range(5)]
    for index in range(0, len(cases), 8):
        yield f"h{index:03d}", document(cases[index:index + 8], sentinel=False)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_thousand", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digit_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  2  2 \n -1 -1 -1 \n",
    "2 2 2\r\n3 4 5\r\n-1 -1 -1\r\n",
    "2 2\n2 3 4 5\n-1 -1 -1\n",
    "\n\n2 2 2\n\n-1 -1 -1\n\n",
    "2\t2\t2\n-1\t-1\t-1\n",
    "2 2 2 3 4 5\n-1 -1 -1\n",
])
suite.add_many("11_state", [
    document([(5, 7, 3)] * 10),
    document([(5, 7, 3), (3, 7, 5)] * 10),
    document([(MOD, 2, 3), (2, MOD, 3), (2, 3, MOD)] * 10),
])
suite.add_many("12_numeric", [
    document([(MOD - 1, 2, 1), (MOD, 2, 1), (MOD + 1, 2, 1)]),
    document([(2 * MOD, 2, 1), (2 * MOD + 1, 2, 1)]),
    document([(2, MOD - 1, 1), (2, MOD, 1), (2, MOD + 1, 1)]),
    document([(2, 2, 62), (2, 2, 63), (2, 2, 64)]),
    document([(0, 0, 0), (0, 0, 1), (0, 0, 2), (0, 1, 0), (0, 1, 1)]),
    document([(LIMIT, LIMIT, LIMIT), (LIMIT, LIMIT, 0), (LIMIT, 0, LIMIT),
              (LIMIT, 0, 0)]),
])
suite.add("13_long_run", "max_value_run",
          document([(LIMIT, LIMIT, LIMIT)] * 20000))
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT,
          expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "2 2 2", raw=True)
suite.add_many("15_envelope", [
    "7\t8\t9\n-1 -1 -1",
    "3\r\n4\r\n5\r\n-1 -1 -1\r\n",
    "0002 0002 0002\n-1 -1 -1\n",
    "2 2 2\n-1 -1 -1\n   \n",
])
suite.add_many("18_precision", [
    document([(MOD - 1, 2, MOD - 1)]),
    document([(MOD - 1, MOD - 1, MOD - 1)]),
    document([(MOD - 1, 2, MOD - 2)]),
    document([(2, 2, MOD - 1)]),
    document([(2, MOD - 1, MOD - 1)]),
])
suite.add_many("20_heuristic_trap", [
    document([(0, 0, 5), (1000000007, 0, 5), (1000000007, 0, 0)]),
    document([(0, 5, 0), (2, 0, 0), (2, 0, 3)]),
    document([(1, 123456789, 123456789)]),
    document([(MOD - 1, 3, 1), (MOD - 1, 2, 1), (5, MOD - 1, 1)]),
])
suite.skip("16_recursion", "the solution uses binary exponentiation loops with no recursion")
suite.skip("17_memory", "the solution stores only a few scalars, so memory is constant")
suite.skip("19_collision", "no hashing or keyed containers appear in this arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
