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

SAMPLE = "2 3\n"
LIMIT = 10 ** 7


def first_multiple(value):
    if value <= 1:
        return 0
    remaining = value
    result = 0
    prime = 2
    while prime * prime <= remaining:
        if remaining % prime == 0:
            exponent = 0
            while remaining % prime == 0:
                remaining //= prime
                exponent += 1
            low, high = 0, prime * exponent
            while low < high:
                middle = (low + high) // 2
                valuation = 0
                power = middle // prime
                while power:
                    valuation += power
                    power //= prime
                if valuation >= exponent:
                    high = middle
                else:
                    low = middle + 1
            result = max(result, low)
        prime += 1
    if remaining > 1:
        result = max(result, remaining)
    return result


def answer(a, b):
    return max(0, first_multiple(b) - first_multiple(a))


def brute(a, b):
    count = 0
    factorial = 1
    for i in range(0, max(a, b) + 1):
        if factorial % a == 0 and factorial % b != 0:
            count += 1
        factorial *= i + 1
    return count


for a in range(1, 41):
    for b in range(a, 41):
        assert answer(a, b) == brute(a, b), (a, b)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(0, len(tokens) - 1, 2):
        lines.append(str(answer(int(tokens[index]), int(tokens[index + 1]))))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n"


def document(pairs):
    return "".join(f"{a} {b}\n" for a, b in pairs)


generator = random.Random(20261210)
MAX_INPUT = document(
    [(9999991, LIMIT) if index % 2 else (LIMIT, LIMIT) for index in range(1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 9999991)] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FCDC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 2)]),
    document([(1, 3)]),
    document([(2, 4)]),
    document([(3, 6)]),
])
suite.add_many("03_boundary", [
    document([(1, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(9999991, 9999991)]),
    document([(9999999, LIMIT)]),
    document([(2, LIMIT)]),
    document([(9999989, 9999991)]),
])
suite.add_many("04_structured", [
    document([(1 << 23, 1 << 23)]),
    document([(1 << 10, 1 << 23)]),
    document([(3 ** 14, 3 ** 14)]),
    document([(720720, 720720)]),
    document([(2, 4), (4, 8), (8, 16), (16, 32)]),
    document([(123456, 654321)]),
])
suite.add_many("05_adversarial", [
    document([(10, 12)]),
    document([(14, 16)]),
    document([(20, 24)]),
    document([(9999991, LIMIT)]),
    document([(6, 9999991)]),
])


def random_block(rng, count):
    pairs = []
    for _ in range(count):
        first = rng.randint(1, LIMIT)
        second = rng.randint(1, LIMIT)
        pairs.append((min(first, second), max(first, second)))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(a, b) for a in range(1, 21) for b in range(a, 21)]
    for index in range(0, len(pairs), 25):
        yield f"g{index:03d}", document(pairs[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_hundred_max_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2   3 \n",
    "\n\n2 3\n\n",
    "2\r\n3\r\n",
])
suite.add_many("11_state", [
    document([(10, 12), (10, 12)]),
    document([(9999991, LIMIT), (9999991, LIMIT)]),
    document([(1, LIMIT), (LIMIT, LIMIT), (1, LIMIT)]),
])
suite.add("12_numeric", "largest_values",
          document([(LIMIT - 1, LIMIT), (LIMIT, LIMIT)]))
suite.add("13_long_run", "max_pair_repeated", document([(9999991, LIMIT)] * 400))
suite.add("14_extreme", "combined_maxima",
          document([(1, LIMIT), (9999991, 9999991), (LIMIT, LIMIT), (2, 9999991)]))
suite.add("15_envelope", "no_final_newline", "2 3", raw=True)
suite.add("15_envelope", "tabs", "2\t3\n")
suite.add("15_envelope", "leading_zeros", "0002 0003\n")
suite.add("15_envelope", "trailing_spaces", "2 3   \n")
suite.skip("16_recursion", "trial division and Legendre search are iterative, no recursion")
suite.skip("17_memory", "only a handful of scalar values are stored, no allocation")
suite.skip("18_precision", "values stay below 10^8 and are exact in 32-bit integers")
suite.skip("19_collision", "no hashing or key clustering appears in this arithmetic")
suite.skip("20_heuristic_trap", "the boundary is computed exactly from prime valuations")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
