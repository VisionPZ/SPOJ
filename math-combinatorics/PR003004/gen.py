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

SAMPLE = "3\n0 10\n28 31\n1234 56789\n"
LIMIT = 10 ** 15


def prefix_stats(limit):
    if limit < 0:
        return 0
    digits = list(map(int, str(limit)))

    @lru_cache(maxsize=None)
    def solve(position, tight):
        if position == len(digits):
            return 1, 0
        bound = digits[position] if tight else 9
        count = 0
        total = 0
        for digit in range(bound + 1):
            sub_count, sub_total = solve(position + 1, tight and digit == bound)
            count += sub_count
            total += sub_total + digit * sub_count
        return count, total

    result = solve(0, True)[1]
    solve.cache_clear()
    return result


def oracle(text):
    tokens = text.split()
    return "\n".join(str(prefix_stats(int(tokens[index + 2]))
                        - prefix_stats(int(tokens[index + 1]) - 1))
                     for index in range(0, 2 * int(tokens[0]), 2)) + "\n"


assert oracle(SAMPLE) == "46\n28\n1128600\n"

for limit in range(0, 500):
    assert prefix_stats(limit) == sum(sum(map(int, str(value))) for value in range(1, limit + 1))


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{first} {second}\n" for first, second in pairs)


generator = random.Random(20261210)
MAX_PAIRS = [tuple(sorted((generator.randint(0, LIMIT), generator.randint(0, LIMIT))))
             for _ in range(100)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, LIMIT)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PR003004", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(0, 1)]),
    document([(5, 5)]),
    document([(9, 10)]),
])
suite.add_many("03_boundary", [
    document([(0, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(1, 9)]),
])
suite.add_many("04_structured", [
    document([(1, 100)]),
    document([(1, 1000)]),
    document([(0, 9), (10, 99), (100, 999)]),
])
suite.add_many("05_adversarial", [
    document([(1, LIMIT)]),
    document([(5 * 10 ** 14, LIMIT)]),
    document([(123456789012345, 987654321098765)]),
])

suite.random_cases(lambda rng, count: document(
    [tuple(sorted((rng.randint(0, LIMIT), rng.randint(0, LIMIT)))) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(first, second) for first in range(0, 20) for second in range(first, 20)]
    for start in range(0, len(pairs), 10):
        yield f"g{start:03d}", document(pairs[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_full_ranges", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 0  10 \n",
    "1\r\n0 10\r\n",
])
suite.add_many("11_state", [
    document([(1, 10), (1, 10)]),
    document([(1, 10), (100, 200), (1, 10)]),
])
suite.add("12_numeric", "largest_limit", document([(0, LIMIT), (LIMIT - 1, LIMIT)]))
suite.add("13_long_run", "many_pairs", document(MAX_PAIRS[:50]))
suite.add("14_extreme", "combined_maxima", document([(0, LIMIT)] * 50))
suite.add("15_envelope", "no_final_newline", "1\n0 10", raw=True)
suite.add("15_envelope", "tabs", "1\n0\t10\n")
suite.skip("16_recursion", "the formula loops over decimal positions")
suite.skip("17_memory", "a few 64-bit scalars")
suite.skip("18_precision", "each term stays below 2^63 even at 10^15; the oracle uses exact integers")
suite.skip("19_collision", "no hashing is used, only decimal position arithmetic")
suite.skip("20_heuristic_trap", "the positional formula is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
