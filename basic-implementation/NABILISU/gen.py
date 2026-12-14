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

SAMPLE = "5\n65 55 10\n75 55 20\n75 55 10\n55 75 20\n50 50 0\n"


def possible(a, b, k):
    return k >= 1 and a == b + k


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for index in range(1, count + 1):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        k = int(tokens[position + 2])
        position += 3
        verdict = "YES" if possible(a, b, k) else "NO"
        lines.append(f"Case {index}: {verdict}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == ("Case 1: YES\nCase 2: YES\nCase 3: NO\n"
                          "Case 4: NO\nCase 5: NO\n")
for a in range(1, 40):
    for b in range(1, 40):
        for k in range(0, 51):
            text = f"1\n{a} {b} {k}\n"
            expected = "Case 1: YES\n" if (k >= 1 and a == b + k) else "Case 1: NO\n"
            assert oracle(text) == expected, (a, b, k)


def document(cases):
    text = f"{len(cases)}\n"
    for a, b, k in cases:
        text += f"{a} {b} {k}\n"
    return text


MAX_INPUT = document([(1000, 1000, 50)] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000, 950, 50)] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 121

suite = Suite("NABILISU", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 0)]),
    document([(2, 1, 1)]),
    document([(1, 1, 1)]),
    document([(2, 1, 0)]),
])
suite.add_many("03_boundary", [
    document([(1000, 1000, 0)]),
    document([(1000, 1000, 50)]),
    document([(1000, 950, 50)]),
    document([(1000, 999, 1)]),
    document([(1, 1, 50)]),
])
suite.add_many("04_structured", [
    document([(value, value, 0) for value in range(1, 11)]),
    document([(value, value - 1, 1) for value in range(2, 12)]),
    document([(11 - value, value, value) for value in range(1, 11)]),
    document([(value, value - index % 2, index % 2) for index, value in enumerate(range(1, 11))]),
])
suite.add_many("05_adversarial", [
    document([(100, 99, 1), (100, 101, 1), (100, 100, 1), (100, 99, 2), (100, 98, 2)]),
    document([(5, 5, 0), (5, 4, 1), (5, 4, 0), (5, 6, 1), (4, 5, 1)]),
    document([(999, 1, 50), (1, 999, 50), (1000, 2, 50), (2, 1000, 50)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000), rng.randint(1, 1000), rng.randint(0, 50))
     for _ in range(count)]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    cases = list(itertools.product(range(1, 6), range(1, 6), range(0, 6)))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_extreme_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_yes_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  2  1 \n",
    "2\r\n2 1 1\r\n3 1 2\r\n",
])
suite.add_many("11_state", [
    document([(5, 4, 1), (5, 4, 1)]),
    document([(5, 4, 1), (4, 5, 1)]),
])
suite.add("12_numeric", "large_mix",
          document([(1000, 1000, 50), (1000, 1, 50), (1, 1000, 50),
                    (1000, 950, 50), (950, 900, 50)]))
suite.add("13_long_run", "ten_legal_yes",
          document([(1000 - step, 950 - step, 50) for step in range(10)]))
suite.add("14_extreme", "combined_maxima",
          document([(1000, 950, 50), (1000, 1000, 50), (999, 949, 50),
                    (1000, 949, 50), (998, 948, 50), (1000, 951, 49),
                    (997, 947, 50), (1000, 952, 48), (996, 946, 50),
                    (1000, 953, 47)]))
suite.add("15_envelope", "no_final_newline", "1\n2 1 1", raw=True)
suite.add("15_envelope", "tabs", "2\n5\t4\t1\n3\t2\t1\n")
suite.skip("16_recursion", "the decision is one comparison, with no recursion or chain")
suite.skip("17_memory", "the whole input is at most 132 bytes, so nothing is allocated by size")
suite.skip("18_precision", "only small integer addition is used, far below any 32-bit limit")
suite.skip("19_collision", "no hashing, set or map is used anywhere in the solution")
suite.skip("20_heuristic_trap", "the equality test is exact, so there is no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
