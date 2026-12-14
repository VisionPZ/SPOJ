#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n2 3\n"
MAXIMUM = 10 ** 18
SIGNED_MAX = 2 ** 63 - 1


def brute_p(n, m, s):
    seq = []
    value = s
    for k in range(m + 1):
        value = 3 * value + 5 * k
        seq.append(value)
    numerator = 2 * (m - n) + (2 * n + 3) + Fraction(4, 5) * seq[m]
    denominator = (2 * n + 3) + Fraction(4, 5) * seq[n]
    return Fraction(numerator, 1) / denominator


for s in range(0, 8):
    for n in range(1, 6):
        for m in range(n + 1, 8):
            assert brute_p(n, m, s) == 3 ** (m - n), (s, n, m)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        lines.append(str(pow(3, m - n, 10)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n"
assert oracle("1\n1 2\n") == "3\n"
assert oracle("1\n1 5\n") == "1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, m in cases:
        text += f"{n} {m}\n"
    return text


generator = random.Random(20261214)
MAX_CASES = [(MAXIMUM - 1, MAXIMUM)] * 10000
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1 + index % 4, 1 + index % 4 + 1 + index % 7)
                       for index in range(10000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SNGLOOP1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(1, 3)]),
    document([(1, 4)]),
    document([(1, 5)]),
])
suite.add_many("03_boundary", [
    document([(1, MAXIMUM)]),
    document([(MAXIMUM - 1, MAXIMUM)]),
    document([(1, 2), (1, MAXIMUM - 1)]),
    document([(MAXIMUM - 3, MAXIMUM)]),
])
suite.add_many("04_structured", [
    document([(index, index + 1) for index in range(1, 9)]),
    document([(9 - index, 10) for index in range(1, 9)]),
    document([(1, 1 + 4 * step) for step in range(1, 9)]),
    document([(1, 2 + 4 * step) for step in range(1, 9)]),
])
suite.add_many("05_adversarial", [
    document([(MAXIMUM - 1 - index, MAXIMUM - index) for index in range(5000)]),
    document([(1 + index, 1 + index + 4) for index in range(5000)]),
])
suite.add_many("12_numeric", [
    document([(1, SIGNED_MAX)]),
    document([(SIGNED_MAX - 1, SIGNED_MAX)]),
])

def random_pair(rng):
    scale = rng.choice([4, 10, 1000, MAXIMUM // 1000])
    n = rng.randint(1, MAXIMUM - scale - 1)
    return (n, n + rng.randint(1, scale))


suite.random_cases(lambda rng, count: document(
    [random_pair(rng) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(n, m) for n in range(1, 9) for m in range(n + 1, 9)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2   3 \n",
    "1\r\n2 3\r\n",
    "\n\n1\n\n2 3\n\n",
    "2\n2 3\n\n4 7\n",
])
suite.add_many("11_state", [
    document([(2, 3), (5, 9), (2, 3), (5, 9)]),
    document([(2, 3), (5, 9), (9, 13)]),
])
suite.add("12_numeric", "signed_limits", document(
    [(SIGNED_MAX - 1, SIGNED_MAX), (1, SIGNED_MAX)]))
suite.add("13_long_run", "ten_thousand_mixed",
          document([(1 + index, 2 + index + index % 4) for index in range(10000)]))
suite.add("14_extreme", "combined_maxima",
          document([(MAXIMUM - 1 - index, MAXIMUM) for index in range(10000)]))
suite.add("15_envelope", "no_final_newline", "1\n2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t3\n")
suite.add("15_envelope", "leading_zeros", "1\n0002 0003\n")
suite.skip("16_recursion", "the program has no recursion, only one subtraction and a table lookup")
suite.skip("17_memory", "the program keeps four constant bytes and two 64-bit variables")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer arithmetic, no floating point")
suite.skip("19_collision", "no hash container is used, the answer comes from a fixed four-entry table")
suite.skip("20_heuristic_trap", "the unit digit comes from an exact closed form, so no heuristic is involved")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
