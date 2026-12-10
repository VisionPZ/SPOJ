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

SAMPLE = "1 10\n100 777\n-1 -1\n"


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
    lines = []
    position = 0
    while position + 1 < len(tokens):
        first, second = int(tokens[position]), int(tokens[position + 1])
        position += 2
        if first == -1 and second == -1:
            break
        lines.append(str(prefix_stats(second) - prefix_stats(first - 1)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "46\n8655\n"

for limit in range(0, 500):
    assert prefix_stats(limit) == sum(sum(map(int, str(value))) for value in range(1, limit + 1))


def document(pairs):
    return "".join(f"{first} {second}\n" for first, second in pairs) + "-1 -1\n"


generator = random.Random(20261210)
MAX_PAIRS = [(min(a, b), max(a, b)) for a, b in
             ((generator.randint(0, 10 ** 9), generator.randint(0, 10 ** 9)) for _ in range(2000))]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, 10 ** 9)] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CPCRC1C", oracle, ROOT, level=2,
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
    document([(0, 10 ** 9)]),
    document([(10 ** 9, 10 ** 9)]),
    document([(999999999, 10 ** 9)]),
    document([(1, 9)]),
])
suite.add_many("04_structured", [
    document([(1, 100)]),
    document([(1, 1000)]),
    document([(1, 10000)]),
    document([(0, 9), (10, 99), (100, 999), (1000, 9999)]),
])
suite.add_many("05_adversarial", [
    document([(1, 10 ** 9)]),
    document([(5 * 10 ** 8, 10 ** 9)]),
    document([(123456789, 987654321)]),
])

suite.random_cases(lambda rng, count: document(
    [tuple(sorted((rng.randint(0, 10 ** 9), rng.randint(0, 10 ** 9)))) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(first, second) for first in range(0, 20) for second in range(first, 20)]
    for start in range(0, len(pairs), 10):
        yield f"g{start:03d}", document(pairs[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_hundred_full_ranges", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  10 \n -1 -1 \n",
    "1 10\r\n-1 -1\r\n",
])
suite.add_many("11_state", [
    document([(1, 10), (1, 10)]),
    document([(1, 10), (100, 200), (1, 10)]),
])
suite.add("12_numeric", "billion_edge", document([(0, 10 ** 9), (10 ** 9 - 1, 10 ** 9)]))
suite.add("13_long_run", "many_pairs", document(MAX_PAIRS[:1000]))
suite.add("14_extreme", "combined_maxima", document([(0, 10 ** 9)] * 200))
suite.add("15_envelope", "no_final_newline", "1 10\n-1 -1", raw=True)
suite.add("15_envelope", "tabs", "1\t10\n-1\t-1\n")
suite.skip("16_recursion", "the formula is an iterative loop over decimal positions")
suite.skip("17_memory", "a few 64-bit scalars")
suite.skip("18_precision", "the running sums fit comfortably in 64 bits")
suite.skip("19_collision", "no hashing is used, only decimal position arithmetic")
suite.skip("20_heuristic_trap", "the positional formula is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
