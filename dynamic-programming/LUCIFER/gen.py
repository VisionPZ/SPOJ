#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

LIMIT = 1000000000
SAMPLE = "5\n200 250\n150 200\n100 150\n50 100\n0 50\n"


def is_prime(value):
    if value < 2:
        return False
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 1
    return True


def count_up_to(limit):
    if limit < 0:
        return 0
    digits = [int(character) for character in str(limit)]
    length = len(digits)

    @lru_cache(maxsize=None)
    def walk(index, difference, tight, started):
        if index == length:
            return 1 if started and is_prime(difference) else 0
        bound = digits[index] if tight else 9
        total = 0
        for digit in range(bound + 1):
            next_tight = tight and digit == bound
            next_started = started or digit != 0
            next_difference = difference
            if started or digit != 0:
                next_difference += digit if (length - index) % 2 == 0 else -digit
            total += walk(index + 1, next_difference, next_tight, next_started)
        return total

    return walk(0, 0, True, False)


def lucifer(number):
    digits = [int(character) for character in str(number)]
    length = len(digits)
    difference = 0
    for index, digit in enumerate(digits):
        difference += digit if (length - index) % 2 == 0 else -digit
    return is_prime(difference)


for probe in range(0, 2000):
    assert count_up_to(probe) == sum(1 for value in range(probe + 1) if lucifer(value)), probe


def oracle(text):
    tokens = [int(token) for token in text.split()]
    lines = []
    for index in range(tokens[0]):
        low = tokens[1 + 2 * index]
        high = tokens[2 + 2 * index]
        lines.append(str(count_up_to(high) - count_up_to(low - 1)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n16\n3\n18\n6\n"


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{low} {high}\n" for low, high in pairs)


generator = random.Random(20261212)
MAX_INPUT = document([(LIMIT, LIMIT)] * 99)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
WIDE_INPUT = document([(0, LIMIT)] * 99)
WIDE_EXPECTED = oracle(WIDE_INPUT)

suite = Suite("LUCIFER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(WIDE_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(0, 9)]),
    document([(10, 10)]),
    document([(9, 10)]),
])
suite.add_many("03_boundary", [
    document([(0, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(1, 1)]),
    document([(998244353, 998244353)]),
])
suite.add_many("04_structured", [
    document([(0, 9)] * 10),
    document([(0, 99)] * 10),
    document([(0, 999)] * 10),
    document([(123456789, 987654321)]),
])
suite.add_many("05_adversarial", [
    document([(999999999, LIMIT)]),
    document([(111111111, 999999999)]),
    document([(500000000, 500000000)]),
])
suite.random_cases(lambda rng, count: document(
    [(lambda low: (low, rng.randint(low, LIMIT)))(rng.randint(0, LIMIT))
     for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(low, high) for low in range(0, 31) for high in range(low, 31)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_pairs", WIDE_INPUT, expected=WIDE_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 100  200 \n",
    "1\r\n100 200\r\n",
])
suite.add_many("11_state", [
    document([(100, 200), (100, 200)]),
    document([(100, 200), (200, 100)]),
])
suite.add("12_numeric", "single_max_pair", document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT)]))
suite.add("13_long_run", "repeat_near_max", document([(1, LIMIT - 1)] * 99))
suite.add("14_extreme", "combined_maxima", document(
    [(0, LIMIT)] + [(generator.randint(0, LIMIT), LIMIT)] * 98))
suite.add("15_envelope", "no_final_newline", "1\n100 200", raw=True)
suite.add("15_envelope", "tabs", "1\n100\t200\n")
suite.add("15_envelope", "leading_zeros", "2\n000 050\n0100 0200\n")
suite.skip("16_recursion", "the digit table is at most ten positions deep")
suite.skip("17_memory", "the table holds ten positions times two hundred differences")
suite.add("18_precision", "nine_digit_count", document([(0, LIMIT), (0, LIMIT)]))
suite.skip("19_collision", "the solution indexes a fixed array by digit difference")
suite.add("20_heuristic_trap", "zeros_inside", document([(1000, 100000)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
