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

SAMPLE = "3\n10 19\n1 9\n20 29\n"
LIMIT = 10 ** 8


def prime(value):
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
    digits = list(map(int, str(limit)))

    @lru_cache(maxsize=None)
    def solve(position, total, tight):
        if position == len(digits):
            return 1 if prime(total) else 0
        bound = digits[position] if tight else 9
        return sum(solve(position + 1, total + digit, tight and digit == bound)
                   for digit in range(bound + 1))

    result = solve(0, 0, True)
    solve.cache_clear()
    return result


def oracle(text):
    tokens = text.split()
    return "\n".join(str(count_up_to(int(tokens[2 * index + 2]))
                        - count_up_to(int(tokens[2 * index + 1]) - 1))
                     for index in range(int(tokens[0]))) + "\n"


assert oracle(SAMPLE) == "4\n4\n5\n"

for trial in range(100):
    generator = random.Random(6900 + trial)
    low = generator.randint(0, 5000)
    high = generator.randint(low, 5000)
    brute = sum(1 for value in range(low, high + 1) if prime(sum(map(int, str(value)))))
    assert count_up_to(high) - count_up_to(low - 1) == brute, (low, high)


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{low} {high}\n" for low, high in pairs)


generator = random.Random(20261210)
MAX_PAIRS = [tuple(sorted((generator.randint(0, LIMIT - 1), generator.randint(0, LIMIT - 1))))
             for _ in range(100)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, LIMIT - 2)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GONE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(1, 1)]),
    document([(2, 2)]),
    document([(1, 9)]),
    document([(7, 7)]),
])
suite.add_many("03_boundary", [
    document([(0, LIMIT - 1)]),
    document([(LIMIT - 1, LIMIT - 1)]),
    document([(0, 9)]),
])
suite.add_many("04_structured", [
    document([(10 ** power, 10 ** power) for power in range(0, 8)]),
    document([(0, 10 ** power - 1) for power in range(1, 8)]),
    document([(index * 1000, index * 1000 + 999) for index in range(1, 100)]),
])
suite.add_many("05_adversarial", [
    document([(LIMIT - 2, LIMIT - 1)]),
    document([(50000000, 50000000)]),
    document([(1, LIMIT - 1)]),
])

suite.random_cases(lambda rng, count: document(
    [tuple(sorted((rng.randint(0, LIMIT - 1), rng.randint(0, LIMIT - 1)))) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(low, high) for low in range(0, 6) for high in range(low, 6)]
    for start in range(0, len(pairs), 6):
        yield f"g{start:03d}", document(pairs[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_range", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10  19 \n",
    "1\r\n10 19\r\n",
])
suite.add("12_numeric", "nearly_limit", document([(99999998, 99999999), (99999999, 99999999)]))
suite.add("13_long_run", "many_ranges", document([(0, LIMIT - 1)] * 50))
suite.add("14_extreme", "combined_maxima", document([(0, LIMIT - 1)] * 100))
suite.add("15_envelope", "no_final_newline", "1\n10 19", raw=True)
suite.add("15_envelope", "tabs", "1\t10\t19\n")
suite.skip("11_state", "each range is independent")
suite.skip("16_recursion", "the digit recursion depth is at most eight")
suite.skip("17_memory", "a small memo table of at most nine by eighty by two")
suite.skip("18_precision", "counts are below 10^8 and exact in 64 bits")
suite.skip("19_collision", "the memo is indexed by exact position and sum")
suite.skip("20_heuristic_trap", "the digit DP is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
