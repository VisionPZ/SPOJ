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

SAMPLE = """5
1 2
2 3
3 4
2 5
2
6 9
-1
"""


def formula(pairs):
    numerator = 1
    denominator = 1
    for a, b in pairs:
        numerator *= a
        denominator *= b
        common = math.gcd(numerator, denominator)
        numerator //= common
        denominator //= common
    return numerator, denominator


def brute(pairs):
    product_a = 1
    product_b = 1
    for a, b in pairs:
        product_a *= a
        product_b *= b
    c = 1
    while (c * product_b) % product_a != 0:
        c += 1
    return c, c * product_b // product_a


for trial in range(200):
    generator = random.Random(7100 + trial)
    pairs = []
    for _ in range(generator.randint(1, 3)):
        b = generator.randint(2, 8)
        a = generator.randint(1, b - 1)
        pairs.append((a, b))
    assert formula(pairs) == brute(pairs), pairs


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        units = int(tokens[position])
        position += 1
        if units == -1:
            break
        pairs = []
        for _ in range(units - 1):
            pairs.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        c, d = formula(pairs)
        lines.append(f"{c} {d}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "1 10\n2 3\n"


def document(cases):
    text = ""
    for pairs in cases:
        text += f"{len(pairs) + 1}\n"
        for a, b in pairs:
            text += f"{a} {b}\n"
    return text + "-1\n"


MAX_INPUT = document([[(99, 100)] * 9 for _ in range(60000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[(99, 100)] * 9 for _ in range(30000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IMPUNITS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(1, 2)]]),
    document([[(1, 3)]]),
    document([[(2, 3)]]),
    document([[(1, 100)]]),
])
suite.add_many("03_boundary", [
    document([[(99, 100)] * 9]),
    document([[(1, 2)] * 9]),
    document([[(1, 100)], [(99, 100)]]),
    document([[(2, 100)]]),
    document([[(1, 99)]]),
])
suite.add_many("04_structured", [
    document([[(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10)]]),
    document([[(9, 10), (8, 9), (7, 8), (6, 7), (5, 6), (4, 5), (3, 4), (2, 3), (1, 2)]]),
    document([[(2, 4)] * 9]),
    document([[(6, 9)] * 3]),
    document([[(1, 2), (2, 3)] * 4 + [(1, 2)]]),
])
suite.add_many("05_adversarial", [
    document([[(97, 99), (98, 100), (89, 97), (83, 89), (79, 83), (73, 79), (71, 73), (67, 71), (61, 67)]]),
    document([[(99, 100)] * 8 + [(1, 2)]]),
])


def random_document(rng, count):
    cases = []
    for _ in range(count):
        pairs = []
        for _ in range(rng.randint(1, 9)):
            b = rng.randint(2, 100)
            a = rng.randint(1, b - 1)
            pairs.append((a, b))
        cases.append(pairs)
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [[(a, b)] for a in range(1, 6) for b in range(a + 1, 6)]
    for index in range(0, len(singles), 5):
        yield f"g{index:03d}", document(singles[index:index + 5])
    triples = [
        ((1, 2), (2, 3)),
        ((2, 3), (1, 2)),
        ((1, 3), (3, 5)),
        ((3, 5), (1, 3)),
        ((1, 5), (5, 6)),
        ((5, 6), (1, 5)),
    ]
    for index, pairs in enumerate(triples):
        yield f"t{index:03d}", document([list(pairs)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "sixty_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thirty_thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 6   9 \n -1 \n",
    "2\n\n6 9\n\n-1\n",
])
suite.add_many("11_state", [
    document([[(6, 9)], [(6, 9)]]),
    document([[(6, 9)], [(9, 10)]]),
    document([[(2, 4)], [(4, 8)], [(2, 4)]]),
])
suite.add_many("12_numeric", [
    document([[(99, 100)] * 8 + [(98, 99)]]),
    document([[(1, 100)] * 9]),
])
suite.add("13_long_run", "ten_thousand_cases",
          document([[(99, 100)] * 9 for _ in range(10000)]))
suite.add_many("14_extreme", [
    document([[(99, 100)] * 8 + [(1, 100)]]),
    document([[(99, 100)] * 9, [(1, 100)] * 9]),
])
suite.add_many("15_envelope", [
    "2\n6 9\n-1",
    "2\n6\t9\n-1\n",
    "2\r\n6 9\r\n-1\r\n",
    "2\n6 9   \n-1\n",
    "2\n006 009\n-1\n",
])
suite.skip("16_recursion", "the input is a flat list of unit pairs, so no recursion or chain depth exists")
suite.skip("17_memory", "the solution keeps one pair of 64-bit integers, so no large allocation exists")
suite.add("18_precision", "long_arithmetic_chain", document([[(97, 100)] * 9]))
suite.skip("19_collision", "no hashing or keyed container is used anywhere in the exact gcd arithmetic")
suite.add_many("20_heuristic_trap", [
    document([[(3, 7), (7, 10)]]),
    document([[(2, 6), (6, 9)]]),
    document([[(9, 10), (1, 2), (8, 9), (2, 3), (7, 8), (3, 4), (6, 7), (4, 5), (5, 6)]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
