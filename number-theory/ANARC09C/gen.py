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

SAMPLE = "168 882\n770 792\n0 0\n"

LIMIT = 1000000
SMALLEST = list(range(LIMIT))
for prime in range(2, 1000):
    if SMALLEST[prime] == prime:
        for multiple in range(prime * prime, LIMIT, prime):
            if SMALLEST[multiple] == multiple:
                SMALLEST[multiple] = prime


def factorize(value):
    factors = []
    while value > 1:
        prime = SMALLEST[value]
        exponent = 0
        while value % prime == 0:
            value //= prime
            exponent += 1
        factors.append((prime, exponent))
    return factors


def answer(first, second):
    left = factorize(first)
    right = factorize(second)
    i = 0
    j = 0
    ordinal = 0
    distance = 0
    while i < len(left) or j < len(right):
        ordinal += 1
        if j == len(right) or (i < len(left) and left[i][0] < right[j][0]):
            distance += left[i][1]
            i += 1
        elif i == len(left) or right[j][0] < left[i][0]:
            distance += right[j][1]
            j += 1
        else:
            distance += abs(left[i][1] - right[j][1])
            i += 1
            j += 1
    return ordinal, distance


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    index = 0
    lines = []
    while position + 1 < len(tokens):
        first = tokens[position]
        second = tokens[position + 1]
        position += 2
        if first == 0 and second == 0:
            break
        index += 1
        ordinal, distance = answer(first, second)
        lines.append(f"{index}. {ordinal}:{distance}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1. 3:4\n2. 5:6\n"


def document(pairs):
    return "".join(f"{first} {second}\n" for first, second in pairs) + "0 0\n"


def random_pair(rng):
    while True:
        first = rng.randint(1, 999999)
        second = rng.randint(1, 999999)
        if first * second > 1:
            return first, second


generator = random.Random(20261210)
MAX_PAIRS = [(generator.randint(2, 999999), generator.randint(2, 999999))
             for _ in range(100000)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(510510, 12673)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC09C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(2, 1)]),
    document([(2, 2)]),
    document([(1, 3)]),
    document([(4, 9)]),
    document([(2, 4)]),
])
suite.add_many("03_boundary", [
    document([(999983, 999979)]),
    document([(999999, 1)]),
    document([(2, 999983)]),
    document([(1, 999999)]),
])
suite.add_many("04_structured", [
    document([(524288, 524288)]),
    document([(524288, 262144)]),
    document([(510510, 510510)]),
    document([(720720, 510510)]),
    document([(1024, 59049)]),
])
suite.add_many("05_adversarial", [
    document([(999983, 2)]),
    document([(524288, 531441)]),
    document([(999979, 3)]),
])

suite.random_cases(lambda rng, count: document([random_pair(rng) for _ in range(count)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(first, second) for first in range(1, 11) for second in range(1, 11)
             if first * second > 1]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_output_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 168   882 \n 0 0 \n",
    "168\t882\r\n0 0\r\n",
])
suite.add_many("11_state", [
    document([(168, 882), (168, 882)]),
    document([(168, 882), (882, 168)]),
    document([(2, 3), (3, 2), (2, 3)]),
])
suite.add_many("12_numeric", [
    document([(999999, 999998)]),
    document([(999999, 524288)]),
    document([(999999, 999999)]),
])
suite.add("13_long_run", "ten_thousand_cases",
          document([(999983, 999979)] * 10000))
suite.add("14_extreme", "combined_maxima",
          document([(999999, 999983), (2, 524288)]))
suite.add("15_envelope", "no_final_newline", "168 882\n0 0", raw=True)
suite.add("15_envelope", "trailing_spaces", " 168\t882  \n0 0\n")
suite.add("15_envelope", "leading_zeros", "0168 0882\n0 0\n")
suite.add("16_recursion", "deepest_factor_chain", document([(524288, 1)]))
suite.skip("17_memory", "the only allocation is a fixed 4 MB sieve table, independent of the input")
suite.skip("18_precision", "all arithmetic is exact integer arithmetic far below the 2^31 range")
suite.skip("19_collision", "the solution indexes an array directly and never hashes anything")
suite.add("20_heuristic_trap", "overlapping_prime_sets", document([(12, 18), (36, 72)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
