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

SAMPLE = "3\n1 1\n3 4\n100 1\n"
SAMPLE_EXPECTED = "1.000000\n1.207384\n3.086308\n"


def root(p, c):
    target = math.log(p)
    low, high = 1.0, 100.0
    for _ in range(100):
        middle = (low + high) / 2.0
        value = (1.0 + c * middle) * math.log(middle)
        if value < target:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(count):
        p = int(tokens[position])
        c = int(tokens[position + 1])
        position += 2
        lines.append(f"{root(p, c):.6f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    for p, c in cases:
        text += f"{p} {c}\n"
    return text


MAX_P = 10**15
MAX_INPUT = document([(MAX_P, 1)] * 40000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document(
    [(MAX_P, 1) if index % 2 == 0 else (MAX_P - 1, 1) for index in range(40000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("IMMERSED", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1 1\n",
    "1\n1 5\n",
    "1\n2 1\n",
    "1\n2 5\n",
])
suite.add_many("03_boundary", [
    document([(1, c) for c in range(1, 6)]),
    document([(MAX_P, c) for c in range(1, 6)]),
    document([(MAX_P - 1, 1), (MAX_P, 5), (1, 1), (2, 5)]),
])
suite.add_many("04_structured", [
    document([(p, 1) for p in (1, 2, 10, 100, 1000, 10**6, 10**9, 10**12, MAX_P)]),
    document([(p, 1) for p in (MAX_P, 10**12, 10**9, 10**6, 1000, 100, 10, 2, 1)]),
    document([(MAX_P, c) for c in (5, 4, 3, 2, 1)]),
    document([(MAX_P, 3)] * 5),
])
suite.add_many("05_adversarial", [
    document([(8, 1), (32, 2), (81, 1), (1024, 1), (2048, 5), (15625, 1)]),
    document([(7, 1), (9, 1), (31, 2), (33, 2), (80, 1), (82, 1)]),
    document([(2, 5), (3, 5), (1023, 1), (1025, 1)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, MAX_P), rng.randint(1, 5)) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(p, c) for p in range(1, 51) for c in range(1, 6)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_growth", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_max_growth", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  1 \n 3   4\n 100 1 \n",
    "2\r\n1 1\r\n100 1\r\n",
    "2\n1\t1\n100\t1\n",
    "2\n0000000000000005 01\n0000000000000100 1\n",
])
suite.add_many("11_state", [
    document([(3, 4), (3, 4)]),
    document([(3, 4), (4, 3)]),
])
suite.add_many("12_numeric", [
    document([(10**k, 1) for k in (1, 3, 6, 9, 12, 15)]),
    document([(10**k, 5) for k in (1, 3, 6, 9, 12, 15)]),
])
suite.add("13_long_run", "max_toxicity", document([(MAX_P, 5)] * 40000))
suite.add("14_extreme", "mixed_maxima",
          document([(MAX_P, 1)] * 20000 + [(1, 5)] * 20000))
suite.add_many("15_envelope", [
    "1\n3 4   \n",
    "1\r\n3 4\r\n",
])
suite.add("15_envelope", "no_final_newline", "2\n3 4\n100 1", raw=True)
suite.add_many("18_precision", [
    document([(MAX_P, 1), (MAX_P, 5), (2, 1), (2, 5), (4, 2), (16, 2),
              (64, 2), (256, 2)]),
    document([(MAX_P - 1, 5), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3)]),
])
suite.skip("16_recursion", "the solution is a flat loop with no recursion at all")
suite.skip("17_memory", "only a few scalar variables are kept, O(1) memory")
suite.skip("19_collision", "no hashing or keyed containers occur in this arithmetic")
suite.skip("20_heuristic_trap", "the monotone equation leaves no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
