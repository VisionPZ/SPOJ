#!/usr/bin/env python3
import math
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

MAX = 2**64 - 1
FIB = [0, 1]
while FIB[-1] + FIB[-2] < 2**64:
    FIB.append(FIB[-1] + FIB[-2])
DEEP_A, DEEP_B, DEEP_C = FIB[-1], FIB[-2], FIB[-3]

SAMPLE = "426\n132\n120\n"


def document(*triples):
    return "".join(f"{first}\n{second}\n{third}\n" for first, second, third in triples)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    assert len(tokens) % 3 == 0, tokens
    lines = []
    for position in range(0, len(tokens), 3):
        first, second, third = tokens[position:position + 3]
        lines.append(str(math.gcd(math.gcd(first, second), third)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n"
assert oracle("100\n60\n120\n") == "20\n"
assert oracle("4\n8\n12\n") == "4\n"

MAX_INPUT = document((MAX, MAX, MAX - 1))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document((MAX, MAX, MAX))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GDCOFTI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("01_sample", [
    document((100, 60, 120)),
    document((4, 8, 12)),
])
suite.add_many("02_tiny", [
    document((0, 0, 4)),
    document((5, 0, 0)),
    document((0, 9, 0)),
    document((7, 7, 7)),
    document((1, 1, 5)),
    document((2, 4, 8)),
])
suite.add_many("03_boundary", [
    document((MAX, 0, 0)),
    document((0, MAX, 0)),
    document((1, MAX, MAX)),
    document((2**63, 2**63, 2**63)),
    document((2**63 - 1, 2**63, MAX)),
])
suite.add_many("04_structured", [
    document((12, 18, 24)),
    document((2**60, 2**50, 2**40)),
    document((123456789, 123456789, 123456789)),
    document((999999999999999999, 333333333333333333, 111111111111111111)),
    document((6000000, 9000000, 12000000)),
])
suite.add_many("05_adversarial", [
    document((MAX, MAX - 2, MAX - 4)),
    document((MAX - 1, MAX - 3, MAX - 5)),
    document((2**64 - 2, 2**63 - 1, 2**63 + 1)),
])
suite.add_many("08_max_input", [MAX_INPUT])
suite.add_many("09_max_output", [MAX_OUTPUT])
suite.add_many("10_format", [
    " 426 \n 132 \n 120 \n",
    "\n\n426\n\n132\n\n120\n\n",
    "426 132 120\n",
])
suite.add_many("11_state", [
    document((6, 4, 2), (6, 4, 2), (6, 4, 2)),
    document((6, 4, 2), (2, 4, 6), (4, 2, 6)),
])
suite.add_many("12_numeric", [
    document((2**63 - 1, 2**63, 2**63 + 1)),
    document((10**19, 10**19 - 1, 10**19 + 1)),
    document((MAX, 2**63, 2**63 + 1)),
    document((0, 0, MAX)),
])
suite.add_many("13_long_run", [document(*([(DEEP_A, DEEP_B, DEEP_C)] * 1000))])
suite.add_many("14_extreme", [document((MAX - 1, MAX - 2, MAX - 3))])
suite.add("15_envelope", "eof_no_newline", "4\n8\n12", raw=True)
suite.add_many("15_envelope", [
    "4\t8\t12\n",
    "4\r\n8\r\n12\r\n",
    "0004\n0008\n0012\n",
    "4 \n8 \n12 \n",
])
suite.add_many("16_recursion", [document((DEEP_A, DEEP_B, DEEP_C))])
suite.skip("17_memory", "three 64-bit registers are the entire state, so no allocation exists")
suite.add_many("18_precision", [
    document((MAX, 2**32 - 1, 2**16 - 1)),
    document((2**63 - 1, 2**21 - 1, 2**7 - 1)),
])
suite.skip("19_collision", "no hashing, table or keyed structure appears anywhere in the program")
suite.add_many("20_heuristic_trap", [document((MAX, 1, MAX - 1))])


def random_block(rng, count):
    triples = []
    for _ in range(count):
        mode = rng.randrange(3)
        if mode == 0:
            bound = 1000
        elif mode == 1:
            bound = 2**32
        else:
            bound = 2**64
        triples.append(tuple(rng.randrange(0, bound) for _ in range(3)))
    return document(*triples)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    for first in range(4):
        for second in range(4):
            for third in range(4):
                yield f"t{first}{second}{third}", document((first, second, third))


suite.exhaustive_cases(exhaustive_blocks)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
