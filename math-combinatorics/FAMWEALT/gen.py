#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n11 3 1\n4 6 4\n"


def exponent(node):
    total = 0
    while node > 1:
        parent = node // 2
        total += 2 if parent % 2 == 1 and node % 2 == 1 else 1
        node = parent
    return total


def format_wealth(wealth, shift):
    if shift >= 0:
        return f"{wealth << shift}.000000"
    scale = 1 << -shift
    scaled, remainder = divmod(wealth * 10**6, scale)
    if 2 * remainder > scale or (2 * remainder == scale and scaled % 2 == 1):
        scaled += 1
    return f"{scaled // 10**6}.{scaled % 10**6:06d}"


def wealth(x, y, w):
    return format_wealth(w, exponent(x) - exponent(y))


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        x = int(tokens[position])
        y = int(tokens[position + 1])
        w = int(tokens[position + 2])
        position += 3
        lines.append(wealth(x, y, w))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4.000000\n2.000000\n"


def document(cases):
    text = f"{len(cases)}\n"
    for x, y, w in cases:
        text += f"{x} {y} {w}\n"
    return text


MAX_INPUT = document([(1000000, 1000000, 1000)] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(524287, 1, 1000)] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FAMWEALT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 2, 1)]),
    document([(2, 1, 1)]),
    document([(1, 3, 1)]),
    document([(2, 3, 1000)]),
])
suite.add_many("03_boundary", [
    document([(1, 1000000, 1)]),
    document([(1000000, 1, 1000)]),
    document([(1000000, 1000000, 1000)]),
    document([(1, 1, 1000)]),
    document([(1, 2, 1000)]),
    document([(2, 2, 1)]),
    document([(3, 1, 1)]),
])
suite.add_many("04_structured", [
    document([(7, 7, 500)]),
    document([(64, 1, 1), (1, 64, 1)]),
    document([(127, 1, 1), (1, 127, 1)]),
    document([(2, 5, 1), (5, 2, 1), (10, 21, 1), (21, 10, 1)]),
    document([(1000000, 999999, 1000), (999999, 1000000, 1000)]),
])
suite.add_many("05_adversarial", [
    document([(524287, 1, 1000)]),
    document([(1, 524287, 1000)]),
    document([(524287, 524287, 1)]),
    document([(524287, 2, 1)]),
    document([(999999, 1, 999)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000000), rng.randint(1, 1000000), rng.randint(1, 1000))
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(itertools.product(range(1, 5), range(1, 5), range(1, 5)))
    for index in range(0, len(cases), 16):
        yield f"g{index:03d}", document(cases[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_wide_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 11  3  1 \n 4 6 4 \n",
    "2\n11\t3\t1\n4\t6\t4\n",
])
suite.add_many("11_state", [
    document([(11, 3, 1), (4, 6, 4), (11, 3, 1)]),
    document([(4, 6, 4), (11, 3, 1)]),
    document([(255, 1, 7), (255, 1, 7), (255, 1, 7)]),
])
suite.add_many("12_numeric", [
    document([(524287, 1, 999)]),
    document([(1, 524287, 999)]),
    document([(524288, 1, 1000)]),
    document([(1, 524288, 1000)]),
    document([(524287, 524288, 1000)]),
])
suite.add("13_long_run", "deep_pair_repeated", document([(999999, 1, 997)] * 20))
suite.add("14_extreme", "mixed_maxima", document(
    [(1000000, 1, 1000), (524287, 1, 1000), (1000000, 2, 1000),
     (524287, 2, 1000)] * 5))
suite.add_many("15_envelope", [
    "2\n0011 003 0001\n4 6 4\n",
    "2\r\n11 3 1\r\n4 6 4\r\n",
    "2 \n11 3 1 \n4 6 4 \n",
])
suite.add("15_envelope", "no_final_newline", "2\n11 3 1\n4 6 4", raw=True)
suite.add_many("16_recursion", [
    document([(524288, 1, 3)]),
    document([(1, 524288, 3)]),
])
suite.skip("17_memory", "the solution keeps only two path exponents, no allocation")
suite.add_many("18_precision", [
    document([(1, 128, 1)]),
    document([(1, 128, 3)]),
    document([(1, 1024, 1000)]),
    document([(1, 256, 1000)]),
    document([(1, 524288, 1)]),
    document([(1, 512, 999)]),
])
suite.skip("19_collision", "no hashing, maps or keyed lookup anywhere in the solution")
suite.add_many("20_heuristic_trap", [
    document([(7, 4, 1)]),
    document([(5, 6, 1)]),
    document([(15, 8, 1)]),
    document([(11, 8, 1)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
