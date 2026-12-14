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

SAMPLE = "2 2\n2 4\n3 5\n0 0\n"


def formula(m, n):
    g = math.gcd(m, n)
    return 4 * (m // g + n // g - 2)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        m = int(tokens[position])
        n = int(tokens[position + 1])
        position += 2
        if m == 0 and n == 0:
            break
        lines.append(str(formula(m, n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n4\n24\n"

for m in range(2, 30):
    for n in range(2, 30):
        g = math.gcd(m, n)
        assert formula(m, n) == 4 * ((m + n) // g - 2)


def document(cases):
    return "".join(f"{m} {n}\n" for m, n in cases) + "0 0\n"


MAX_CASES = 300
MAX_INPUT = document([(100000, 100000)] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100000, 99999)] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SNOOKER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2)]),
    document([(2, 3)]),
    document([(3, 2)]),
    document([(3, 3)]),
    document([(2, 4)]),
    document([(4, 2)]),
])
suite.add_many("03_boundary", [
    document([(100000, 100000)]),
    document([(100000, 99999)]),
    document([(99999, 100000)]),
    document([(2, 100000)]),
    document([(100000, 2)]),
    document([(2, 99999)]),
    document([(100000, 50000)]),
])
suite.add_many("04_structured", [
    document([(1000, 1000)]),
    document([(1000, 500), (500, 1000)]),
    document([(6, 9), (9, 6), (12, 8), (8, 12)]),
    document([(50000, 50000)]),
    document([(7 * k + 2, 7 * k + 2) for k in range(10)]),
])
suite.add_many("05_adversarial", [
    document([(99999, 33333)]),
    document([(99996, 33332)]),
    document([(65536, 32768)]),
    document([(100000, 40000)]),
    document([(99990, 33330), (99990, 49995)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(2, 100000), rng.randint(2, 100000))
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=MAX_CASES)


def exhaustive_blocks():
    cases = [(m, n) for m in range(2, 7) for n in range(2, 7)]
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", document(cases[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases_max_dims", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_ways", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2   2 \n 2 4\n3 5\n0 0\n",
    "2\r\n2\r\n2 4\r\n3 5\r\n0 0\r\n",
    "\n2 2\n\n2 4\n3 5\n\n0 0\n",
    "2 2 \n2 4 \n3 5 \n0 0 \n",
])
suite.add_many("11_state", [
    document([(6, 4)] * 3),
    document([(6, 4), (4, 6), (6, 4)]),
    document([(100, 75), (75, 100), (100, 75)]),
])
suite.add("12_numeric", "near_max_coprime", document([(99998, 99999), (99997, 99998)]))
suite.add("13_long_run", "three_hundred_large",
          document([(100000 - index, 99999 - index) for index in range(MAX_CASES)]))
suite.add("14_extreme", "combined_maxima",
          document([(100000, 100000)] * (MAX_CASES - 1) + [(99999, 100000)]))
suite.add("15_envelope", "no_final_newline", "2 2", raw=True)
suite.add("15_envelope", "tabs", "2\t2\n2\t4\n0 0\n")
suite.add("15_envelope", "leading_zeros", "0002 0002\n2 4\n0 0\n")
suite.skip("16_recursion", "no recursion: the answer is a closed-form gcd formula")
suite.skip("17_memory", "constant memory: only two integers and a gcd are stored")
suite.skip("18_precision", "exact integer arithmetic: gcd and small products, no floating point")
suite.skip("19_collision", "no hashing anywhere: the solution is a direct gcd computation")
suite.skip("20_heuristic_trap", "the closed form leaves no greedy or heuristic choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
