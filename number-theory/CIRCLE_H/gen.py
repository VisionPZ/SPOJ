#!/usr/bin/env python3
import itertools
import random
import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_RADIUS = 10 ** 30 - 1
FRACTION_DIGITS = 50
PRECISION_DIGITS = 60


def oracle_case(radius_one, radius_two, radius_three):
    product = radius_one * radius_two * radius_three
    pairwise = radius_one * radius_two + radius_two * radius_three + radius_three * radius_one
    total = radius_one + radius_two + radius_three
    root = isqrt(product * total * 10 ** (2 * PRECISION_DIGITS))
    denominator = pairwise * 10 ** PRECISION_DIGITS + 2 * root
    numerator = product * 10 ** (FRACTION_DIGITS + PRECISION_DIGITS)
    scaled = numerator // denominator
    digits = str(scaled).rjust(FRACTION_DIGITS + 1, '0')
    return digits[:-FRACTION_DIGITS] + '.' + digits[-FRACTION_DIGITS:]


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    answers = []
    position = 1
    for _ in range(case_count):
        answers.append(oracle_case(int(tokens[position]), int(tokens[position + 1]),
                                   int(tokens[position + 2])))
        position += 3
    return "\n".join(answers) + "\n"


SAMPLE = """3
1 1 1
10 10 10
23 46 69
"""
SAMPLE_OUT = """0.15470053837925152901829756100391491129520350254025
1.54700538379251529018297561003914911295203502540253
6.00000000000000000000000000000000000000000000000000
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2 2 2\n") == "0.30940107675850305803659512200782982259040700508050\n"
assert oracle("1\n1 2 3\n") == oracle("1\n1 2 3\n")
assert oracle("1\n1 2 3\n").startswith("0.26086")
assert oracle(f"1\n{MAX_RADIUS} {MAX_RADIUS} {MAX_RADIUS}\n").startswith(
    "154700538379251529018297561003.")


def encode(cases):
    return str(len(cases)) + "\n" + "".join(
        f"{first} {second} {third}\n" for first, second, third in cases)


def random_case(rng, digits):
    return tuple(rng.randint(1, 10 ** digits - 1) for _ in range(3))


def boundary_cases():
    huge = MAX_RADIUS
    return [
        (1, 1, 1),
        (1, 1, 2),
        (1, 2, 3),
        (2, 2, 2),
        (1, 1, huge),
        (1, huge, huge),
        (huge, huge, huge),
        (huge, huge - 1, huge - 2),
        (1, 2, MAX_RADIUS),
        (2, 3, 5),
        (10 ** 29, 10 ** 20, 10 ** 10),
    ]


def structured_cases():
    return [
        (5, 5, 5),
        (10, 10, 10),
        (100, 100, 100),
        (23, 46, 69),
        (7, 14, 21),
        (999999999, 999999998, 999999997),
        (10 ** 10, 10 ** 10, 10 ** 10),
        (1, 10 ** 15, 10 ** 15),
        (2, 4, 8),
        (3, 9, 27),
        (123456789, 987654321, 555555555),
        (10 ** 29, 10 ** 29, 10 ** 29),
    ]


def near_boundary_cases(search_limit):
    found = []
    for first in range(1, search_limit):
        for second in range(first, search_limit):
            for third in range(second, search_limit):
                digits = oracle_case(first, second, third).split('.')[1]
                if digits.endswith('99999') or digits.endswith('00000'):
                    found.append((first, second, third))
                    if len(found) >= 6:
                        return found
    return found


MAX_INPUT_CASES = [random_case(random.Random(20261210 + index), 30) for index in range(100000)]
MAX_INPUT_TEXT = encode(MAX_INPUT_CASES)
MAX_OUTPUT_CASES = [random_case(random.Random(20261220 + index), 30) for index in range(100000)]
MAX_OUTPUT_TEXT = encode(MAX_OUTPUT_CASES)
MAX_OUTPUT_ANSWERS = oracle(MAX_OUTPUT_TEXT)

LONG_CASES = [random_case(random.Random(20261230 + index), 30) for index in range(100000)]
LONG_TEXT = encode(LONG_CASES)
EXTREME_CASES = [(random.Random(20261240 + index).randint(MAX_RADIUS // 2, MAX_RADIUS),
                  random.Random(20261250 + index).randint(MAX_RADIUS // 2, MAX_RADIUS),
                  random.Random(20261260 + index).randint(MAX_RADIUS // 2, MAX_RADIUS))
                 for index in range(50000)]
EXTREME_TEXT = encode(EXTREME_CASES)
MEMORY_CASES = [random_case(random.Random(20261270 + index), 30) for index in range(100000)]

suite = Suite("CIRCLE_H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT), max_output_bytes=len(MAX_OUTPUT_ANSWERS),
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    encode([(4, 4, 4)]),
    encode([(4, 4, 5)]),
    encode([(4, 5, 6)]),
    encode([(5, 5, 5)]),
    encode([(4, 4, 10)]),
    encode([(4, 10, 100)]),
    encode([(4, 4, 4), (4, 4, 5)]),
])
suite.add_many("03_boundary", [
    encode(boundary_cases()),
    encode([(MAX_RADIUS, 1, 1)]),
    encode([(1, MAX_RADIUS, MAX_RADIUS)]),
    encode([(MAX_RADIUS, MAX_RADIUS, MAX_RADIUS)]),
    encode([(10 ** 30 - 2, 10 ** 30 - 3, 10 ** 30 - 4)]),
    encode([(1, 1, MAX_RADIUS), (1, MAX_RADIUS, MAX_RADIUS)]),
])
suite.add_many("04_structured", [
    encode(structured_cases()),
    encode([(radius, radius, radius) for radius in (1, 2, 3, 7, 11, 100, 10 ** 5, 10 ** 10)]),
    encode([(index, index + 1, index + 2) for index in range(1, 40)]),
    encode([(index, 2 * index, 4 * index) for index in range(1, 40)]),
])
suite.add_many("05_adversarial", [
    encode([(MAX_RADIUS, MAX_RADIUS, MAX_RADIUS)] * 1000),
    encode([(1, MAX_RADIUS, MAX_RADIUS)] * 1000),
    encode([(MAX_RADIUS - index, MAX_RADIUS - index - 1, MAX_RADIUS - index - 2) for index in range(1000)]),
])


def random_block(rng, item_limit):
    cases = []
    for _ in range(item_limit):
        digits = rng.choice([1, 2, 5, 10, 15, 20, 25, 30])
        cases.append(random_case(rng, digits))
    return encode(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    return [(f"c{label:03d}", encode([case])) for label, case in enumerate(
        itertools.product((1, 2, 3), repeat=3))]


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full", MAX_INPUT_TEXT)
suite.add("09_max_output", "full", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_ANSWERS)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n3\n\n1 1 1\n\n10 10 10\n\n23 46 69\n\n",
    "3\n 1  1  1 \n10\t10\t10\n23 46 69\n",
    "2\n0000001 0000001 0000001\n0000010 0000010 0000010\n",
])
suite.add_many("11_state", [
    encode([(1, 1, 1)] * 200),
    encode([(1, 1, 1), (2, 2, 2), (23, 46, 69)] * 60),
    encode([(MAX_RADIUS, MAX_RADIUS, MAX_RADIUS)] * 100),
])
suite.add("12_numeric", "extremes", encode([
    (MAX_RADIUS, MAX_RADIUS, MAX_RADIUS),
    (MAX_RADIUS, MAX_RADIUS, 1),
    (MAX_RADIUS, 1, MAX_RADIUS),
    (1, 1, 1),
    (999999999999999999999999999998, 999999999999999999999999999999, 1),
]))
suite.add("13_long_run", "many_cases", LONG_TEXT)
suite.add("14_extreme", "combined", EXTREME_TEXT)
for envelope_label, envelope_text in [
    ("no_final_newline", "3\n1 1 1\n10 10 10\n23 46 69"),
    ("tabs", "2\t\n1\t1\t1\n10\t10\t10\n"),
    ("leading_zeros", "2\n000000000000000000000000000001 000000000000000000000000000001 000000000000000000000000000001\n00000001 00000002 00000003\n"),
    ("crlf", "2\r\n1 1 1\r\n2 2 2\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.skip("16_recursion", "The big-number routines are flat limb loops and Newton steps; the statement defines no recursion.")
suite.add("17_memory", "max_cases", encode(MEMORY_CASES))
suite.add("18_precision", "truncation_edges", encode(near_boundary_cases(60) + [(23, 46, 69), (1, 1, 1)]))
suite.skip("19_collision", "Radii are stored in base-10^9 limb arrays, not a hash container or key set.")
suite.skip("20_heuristic_trap", "The statement asks for the exact 50-digit truncation; no greedy or approximate choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
