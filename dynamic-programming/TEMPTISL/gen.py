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

SAMPLE = "8 5\n1 4\n-1 -1\n"


def solve(n, k, a, b):
    dp = [0] * n
    dp[a] = 1
    for _ in range(k):
        dp = [dp[v - 1] + dp[(v + 1) % n] for v in range(n)]
    return dp[b]


def brute(n, k, a, b):
    count = 0
    for mask in range(1 << k):
        v = a
        for step in range(k):
            v = (v + (1 if (mask >> step) & 1 else -1)) % n
        if v == b:
            count += 1
    return count


for trial in range(200):
    generator = random.Random(7700 + trial)
    n = generator.randint(1, 6)
    k = generator.randint(0, 9)
    a = generator.randrange(n)
    b = generator.randrange(n)
    assert solve(n, k, a, b) == brute(n, k, a, b), (n, k, a, b)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    lines = []
    while position + 1 < len(tokens):
        n, k = tokens[position], tokens[position + 1]
        position += 2
        if n == -1 or k == -1:
            break
        if position + 1 >= len(tokens):
            break
        a, b = tokens[position], tokens[position + 1]
        position += 2
        if a == -1 or b == -1:
            break
        lines.append(str(solve(n, k, a - 1, b - 1)))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "6\n"
assert oracle("1 3\n1 1\n-1 -1\n") == "8\n"
assert oracle("10 8\n1 9\n-1 -1\n") == "57\n"


def document(cases):
    text = ""
    for n, k, a, b in cases:
        text += f"{n} {k}\n{a} {b}\n"
    return text + "-1 -1\n"


generator = random.Random(20261214)
MAX_CASES = [(50, 50, generator.randint(1, 50), generator.randint(1, 50))
             for _ in range(5000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [(2, 50, 1, 1)] * 5000
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED.count("\n") == 5000
assert MAX_OUTPUT_EXPECTED.split()[0] == str(1 << 50)

suite = Suite("TEMPTISL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(3, 0, 1, 1)]),
    document([(3, 0, 1, 2)]),
    document([(3, 1, 1, 2)]),
    document([(3, 1, 1, 1)]),
    document([(2, 1, 1, 2)]),
    document([(1, 3, 1, 1)]),
    document([(50, 0, 50, 50)]),
    document([(50, 0, 1, 50)]),
])
suite.add_many("03_boundary", [
    document([(50, 1, 1, 2)]),
    document([(50, 1, 1, 50)]),
    document([(50, 1, 1, 1)]),
    document([(50, 49, 1, 50)]),
    document([(50, 50, 1, 50)]),
    document([(3, 50, 1, 1)]),
    document([(2, 50, 1, 2)]),
    document([(2, 49, 1, 2)]),
])
suite.add_many("04_structured", [
    document([(50, 50, index, index) for index in range(1, 11)]),
    document([(50, 50, 11 - index, index) for index in range(1, 11)]),
    document([(8, 5, 1, 4)] * 20),
    document([(n, 7, 1, 2) for n in range(3, 23)]),
    document([(7, 9, 1 + (index % 7), 1 + ((index * 3) % 7)) for index in range(20)]),
])
suite.add_many("05_adversarial", [
    document([(50, 50, 1, 1)]),
    document([(50, 50, 25, 26)]),
    document([(50, 50, 49, 2)]),
    document([(2, 50, 1, 1)]),
    document([(1, 50, 1, 1)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        n = rng.randint(1, 50)
        cases.append((n, rng.randint(0, 50), rng.randint(1, n), rng.randint(1, n)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in range(2, 5):
        for k in range(4):
            for a in range(1, n + 1):
                for b in range(1, n + 1):
                    cases.append((n, k, a, b))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_thousand_widest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "8 5\n\n1 4\n-1 -1\n",
    "  8   5  \n 1  4 \n -1  -1 \n",
    "8 5 1 4 -1 -1\n",
])
suite.add_many("11_state", [
    document([(8, 5, 1, 4), (8, 5, 1, 4)]),
    document([(8, 5, 1, 4), (8, 5, 1, 5)]),
    document([(50, 50, 1, 1), (50, 50, 1, 2)]),
    document([(2, 50, 1, 1), (8, 5, 1, 4)]),
])
suite.add_many("12_numeric", [
    document([(2, 50, 1, 1), (2, 50, 2, 2)]),
    document([(1, 50, 1, 1), (1, 49, 1, 1)]),
    document([(50, 50, 1, 1), (50, 50, 50, 50)]),
])
suite.add("13_long_run", "four_hundred_max_cases", document(
    [(50, 50, 1 + (index % 50), 1 + ((index * 7) % 50)) for index in range(400)]))
suite.add("14_extreme", "combined_maxima", document(
    [(2, 50, 1, 1)] * 300
    + [(50, 50, index % 50 + 1, (index * 3) % 50 + 1) for index in range(200)]))
suite.add("15_envelope", "no_final_newline", "8 5\n1 4\n-1 -1", raw=True)
suite.add("15_envelope", "tabs", "8\t5\n1\t4\n-1 -1\n")
suite.add("15_envelope", "crlf", "8 5\r\n1 4\r\n-1 -1\r\n")
suite.add("15_envelope", "trailing_spaces", "8 5 \n1 4 \n-1 -1 \n")
suite.add("15_envelope", "only_terminator", "-1 -1\n", raw=True)
suite.add("15_envelope", "leading_zeros", "08 05\n01 04\n-1 -1\n")
suite.add("15_envelope", "split_terminator", "8 5\n1 4\n-1\n-1\n")
suite.add_many("20_heuristic_trap", [
    document([(10, 8, 1, 9)]),
    document([(12, 10, 1, 3)]),
])
suite.skip("16_recursion", "the walk count is a flat iterative DP with no recursion")
suite.skip("17_memory", "two arrays of at most 50 64-bit counters")
suite.skip("18_precision", "counts are integers below 2^50 kept in exact 64-bit arithmetic")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
