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

SAMPLE = "1\n-6 11 -6\n"


def coefficients(roots):
    first, second, third = roots
    return (-(first + second + third),
            first * second + first * third + second * third,
            -first * second * third)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        first, second, third = (int(tokens[3 * index + offset]) for offset in range(1, 4))
        lines.append(str(first * first - 2 * second))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "14\n"

for trial in range(200):
    generator = random.Random(5500 + trial)
    roots = [generator.randint(-50, 50) for _ in range(3)]
    first, second, third = coefficients(roots)
    text = f"1\n{first} {second} {third}\n"
    assert int(oracle(text)) == sum(root * root for root in roots), roots


def document(triples):
    return f"{len(triples)}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in triples)


generator = random.Random(20261210)
MAX_TRIPLES = [coefficients([generator.randint(-10 ** 8, 10 ** 8) for _ in range(3)])
               for _ in range(1000)]
MAX_INPUT = document(MAX_TRIPLES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([coefficients([10 ** 8, 10 ** 8, 10 ** 8])] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ROOTCIPH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0, 0)]),
    document([(-1, 0, 0)]),
    document([(-6, 11, -5)]),
    document([(0, -1, 0)]),
    document([(1, -2, 0)]),
    document([(2, -3, 0)]),
    document([(3, -4, 0)]),
    document([(4, -5, 0)]),
])
suite.add_many("03_boundary", [
    document([(10 ** 8, 10 ** 8, 10 ** 8)]),
    document([(-10 ** 8, -10 ** 8, -10 ** 8)]),
    document([(10 ** 8, -10 ** 8, 0)]),
])
suite.add_many("04_structured", [
    document([coefficients([value, value, value]) for value in range(-5, 6)]),
    document([coefficients([index, 0, -index]) for index in range(1, 20)]),
    document([(-index, index, 0) for index in range(10)]),
])
suite.add_many("05_adversarial", [
    document([coefficients([10 ** 8, 10 ** 8, -10 ** 8])]),
    document([coefficients([-10 ** 8, -10 ** 8, -10 ** 8])]),
])

suite.random_cases(lambda rng, count: document(
    [coefficients([rng.randint(-10 ** 4, 10 ** 4) for _ in range(3)]) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [coefficients(roots) for roots in
             ([0, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 1], [-1, 1, 2], [2, -2, 3])]
    for start in range(0, len(cases), 3):
        yield f"g{start:03d}", document(cases[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_triples", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n -6  11  -6 \n",
    "1\r\n-6 11 -6\r\n",
])
suite.add("12_numeric", "largest_coefficients", document([(10 ** 8, 10 ** 8, 0)]))
suite.add("13_long_run", "many_triples", document(MAX_TRIPLES[:500]))
suite.add("14_extreme", "combined_maxima", document([(10 ** 8, 10 ** 8, 10 ** 8)] * 500))
suite.add("15_envelope", "no_final_newline", "1\n-6 11 -6", raw=True)
suite.add("15_envelope", "tabs", "1\n-6\t11\t-6\n")
suite.skip("11_state", "one run resets nothing but local scalars")
suite.skip("16_recursion", "a closed formula with no recursion")
suite.skip("17_memory", "three 64-bit scalars")
suite.skip("18_precision", "the square of a 10^8 coefficient fits 64 bits exactly")
suite.skip("19_collision", "no hashing is used anywhere in this formula")
suite.skip("20_heuristic_trap", "the Vieta identity is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
