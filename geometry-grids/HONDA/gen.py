#!/usr/bin/env python3
import itertools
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

SAMPLE = "5\n1 1 2 2\n2 1 1 2\n1 1 1 3\n4 5 10 12\n1345 123 123 2\n"


def distance(hx, hy, kx, ky):
    sx = hx + kx
    sy = hy + ky
    return math.sqrt(sx * sx + sy * sy)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for index in range(1, count + 1):
        hx, hy, kx, ky = (int(tokens[position + offset]) for offset in range(4))
        position += 4
        lines.append("Case %d: %.6f" % (index, distance(hx, hy, kx, ky)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == (
    "Case 1: 4.242641\n"
    "Case 2: 4.242641\n"
    "Case 3: 4.472136\n"
    "Case 4: 22.022716\n"
    "Case 5: 1473.312255\n"
)


def document(cases):
    text = f"{len(cases)}\n"
    for hx, hy, kx, ky in cases:
        text += f"{hx} {hy} {kx} {ky}\n"
    return text


MAX_INPUT = document([[9999, 9999, 9999, 9999] for _ in range(9999)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[9999, 9998, 9999, 9998] for _ in range(9999)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == len(MAX_INPUT_EXPECTED)

suite = Suite("HONDA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1, 1)]),
    document([(1, 1, 1, 2)]),
    document([(1, 2, 1, 1)]),
    document([(1, 1, 2, 1)]),
])
suite.add_many("03_boundary", [
    document([(1, 1, 1, 1), (9999, 9999, 9999, 9999)]),
    document([(9999, 1, 1, 9999)]),
    document([(1, 9999, 9999, 1)]),
    document([(1, 1, 9999, 9999)]),
    document([(9998, 1, 1, 9998)]),
])
suite.add_many("04_structured", [
    document([(index, index, index + 1, index + 1) for index in range(1, 21)]),
    document([(index + 1, index + 1, index, index) for index in range(20, 0, -1)]),
    document([(7, 7, 7, 7)] * 5),
    document([(1, 9999, 1, 9999), (9999, 1, 9999, 1)] * 4),
    document([(index % 5 + 1, index % 7 + 1, index % 11 + 1, index % 13 + 1)
              for index in range(30)]),
])
suite.add_many("05_adversarial", [
    document([(2, 1, 1, 2)]),
    document([(1, 2, 2, 1)]),
    document([(7, 9, 13, 17)]),
    document([(13, 17, 7, 9)]),
    document([(9999, 9999, 1, 1)]),
    document([(9999, 9998, 9998, 9999)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 9999), rng.randint(1, 9999),
      rng.randint(1, 9999), rng.randint(1, 9999)) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    combos = list(itertools.product(range(1, 4), repeat=4))
    for index in range(0, len(combos), 27):
        yield f"g{index:03d}", document(combos[index:index + 27])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  2  3  4 \n",
    "1\r\n1 2 3 4\r\n",
    "3\n1\t2\t3\t4\n5 6 7 8\n\n9 10 11 12\n",
    "2\n0001 0002 0003 0004\n 5 6 7 8 \n",
])
suite.add_many("11_state", [
    document([(3, 4, 5, 6), (3, 4, 5, 6)]),
    document([(3, 4, 5, 6), (6, 5, 4, 3)]),
    document([(6, 5, 4, 3), (3, 4, 5, 6)]),
])
suite.add_many("12_numeric", [
    document([(9999, 9999, 9999, 9999)]),
    document([(9999, 1, 9999, 1)]),
    document([(1, 9999, 1, 9999)]),
    document([(1, 1, 9999, 9999), (9999, 9999, 1, 1)]),
])
suite.add("13_long_run", "repeated_middle",
          document([(1234, 5678, 8765, 4321)] * 9999))
suite.add("14_extreme", "alternating_extremes", document(
    [(9999, 9999, 9999, 9999) if index % 2 == 0 else (1, 1, 1, 1)
     for index in range(9999)]))
suite.add("15_envelope", "no_final_newline", "2\n1 2 3 4\n5 6 7 8", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t2\t3\t4\n")
suite.add("15_envelope", "trailing_spaces", "1\n1 2 3 4   \n")
suite.add("15_envelope", "leading_zeros", "1\n0001 0002 0003 0004\n")
suite.skip("16_recursion", "the answer needs no recursion: it is one square root of two sums")
suite.skip("17_memory", "only four integers and one double are held per case, whatever the input size")


def precision_cases():
    rng = random.Random(18002)
    picked = []
    while len(picked) < 6:
        hx, hy, kx, ky = (rng.randint(1, 9999) for _ in range(4))
        scaled = distance(hx, hy, kx, ky) * 1e6
        fraction = scaled - math.floor(scaled)
        margin = min(fraction, 1.0 - fraction, abs(fraction - 0.5))
        if 1e-4 < margin < 2e-3:
            picked.append((hx, hy, kx, ky))
    return picked


suite.add("18_precision", "rounding_edges", document(precision_cases()))
suite.skip("19_collision", "no hashing or keyed container is used; the answer is a closed-form distance")
suite.add_many("20_heuristic_trap", [
    document([(4, 5, 10, 12)]),
    document([(5, 4, 12, 10)]),
    document([(3, 3, 5, 5)]),
    document([(1, 1, 2, 2)]),
    document([(1000, 1, 1, 1000)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
