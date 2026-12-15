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

MOD = 1000000007
LIMIT = 1000000
SAMPLE = "1\n4 5\n"


def compositions(total):
    if total < 3:
        return 0
    return total * (total - 1) * (total - 2) // 6


def formula(x, y):
    return (compositions(y) - compositions(x - 1)) % MOD


def brute(x, y):
    count = 0
    for first in range(1, y + 1):
        for second in range(1, y + 1):
            for third in range(1, y + 1):
                if x <= first + second + third <= y:
                    count += 1
    return count


for left in range(1, 9):
    for right in range(left, 9):
        assert formula(left, right) == brute(left, right), (left, right)


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{x} {y}\n" for x, y in pairs)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        x = int(tokens[position])
        y = int(tokens[position + 1])
        position += 2
        lines.append(str(formula(x, y)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n"

MAX_INPUT = document([(LIMIT, LIMIT)] * 1000000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT)] * 1000000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANTP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(1, 3)]),
    document([(3, 3)]),
])
suite.add_many("03_boundary", [
    document([(2, 3), (3, 4)]),
    document([(1, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(LIMIT, LIMIT)]),
])
suite.add_many("04_structured", [
    document([(x, LIMIT) for x in range(1, 1001)]),
    document([(LIMIT - index, LIMIT) for index in range(1000)]),
    document([(500000, 500000)] * 1000),
    document([(index % 2 + 1, LIMIT) for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([(1, LIMIT), (2, LIMIT), (3, LIMIT)] * 1000),
    document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT)] * 1000),
    document([(1, 3), (3, 3), (4, 4)] * 1000),
])


def random_block(rng, count):
    pairs = []
    for _ in range(rng.randint(1, count)):
        x = rng.randint(1, LIMIT)
        y = rng.randint(x, LIMIT)
        pairs.append((x, y))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(x, y) for x in range(1, 9) for y in range(x, 9)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("10_format", "spare_spaces", " 1 \n 4  5 \n")
suite.add("10_format", "crlf", "1\r\n4 5\r\n", raw=True)
suite.add("10_format", "leading_zeros", "1\n0004 0005\n", raw=True)
suite.add_many("11_state", [
    document([(4, 5), (4, 5)]),
    document([(1, LIMIT), (4, 5)]),
    document([(4, 5), (1, LIMIT)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT - 1)]),
    document([(500000, LIMIT), (999999, 999999)]),
])
suite.add("13_long_run", "hundred_thousand",
          document([(index % 100000 + 1, LIMIT) for index in range(100000)]))
suite.add("14_extreme", "combined_maxima",
          document([(LIMIT, LIMIT)] * 50000 + [(1, LIMIT)] * 50000))
suite.add("15_envelope", "no_final_newline", "1\n4 5", raw=True)
suite.add("15_envelope", "tabs", "1\n4\t5\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n4 5 \n", raw=True)
suite.skip("16_recursion", "no recursion or deep chain exists in this closed-form solution")
suite.skip("17_memory", "two fixed 1 MiB I/O buffers, nothing grows with the input")
suite.skip("18_precision", "exact modular arithmetic with a fixed inverse of six")
suite.skip("19_collision", "no hash table or hashed key appears anywhere")
suite.skip("20_heuristic_trap", "the hockey-stick identity is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
