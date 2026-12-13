#!/usr/bin/env python3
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

SAMPLE = "3\n1000000 2\n1234567 3\n123456789 4\n"
LIMIT_N = 10 ** 15
LIMIT_T = 500
LIMIT_K = 100
LIMIT_M = (isqrt(8 * LIMIT_N + 1) - 1) // 2


def shares(n, k):
    if n <= 0:
        return [0] * k
    turns = (isqrt(8 * n + 1) - 1) // 2
    while turns * (turns + 1) // 2 > n:
        turns -= 1
    while (turns + 1) * (turns + 2) // 2 <= n:
        turns += 1
    remainder = n - turns * (turns + 1) // 2
    last = turns % k
    result = []
    for index in range(1, k + 1):
        count = (turns - index) // k + 1 if index <= turns else 0
        amount = count * index + k * count * (count - 1) // 2
        if index - 1 == last:
            amount += remainder
        result.append(amount)
    return result


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        n = int(tokens[position])
        k = int(tokens[position + 1])
        position += 2
        lines.append(" ".join(map(str, shares(n, k))))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == (
    "499849 500151\n"
    "411602 411887 411078\n"
    "30869901 30858368 30862296 30866224\n"
)


def document(cases):
    text = f"{len(cases)}\n"
    for n, k in cases:
        text += f"{n} {k}\n"
    return text


def triangular(m):
    return m * (m + 1) // 2


MAX_CASES = [(LIMIT_N, LIMIT_K) for _ in range(LIMIT_T)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
BEST_K = max(range(2, LIMIT_K + 1),
             key=lambda k: len(" ".join(map(str, shares(LIMIT_N, k)))))
MAX_OUTPUT = document([(LIMIT_N, BEST_K)] * LIMIT_T)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ROBBERY2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(2, 2)]),
    document([(3, 2)]),
    document([(1, LIMIT_K)]),
    document([(0, 2)]),
])
suite.add_many("03_boundary", [
    document([(10 ** 6, 2)]),
    document([(10 ** 6, LIMIT_K)]),
    document([(LIMIT_N, 2)]),
    document([(LIMIT_N, LIMIT_K)]),
    document([(10 ** 6 + 1, 3)]),
])
suite.add_many("04_structured", [
    document([(10 ** 9, k) for k in range(2, LIMIT_K + 1)]),
    document([(LIMIT_N, k) for k in range(2, LIMIT_K + 1)]),
    document([(LIMIT_N, 2)] * 20),
    document([(10 ** 6, k) for k in (2, 3, 4, 5, 10, 50, LIMIT_K)]),
])
suite.add_many("05_adversarial", [
    document([(triangular(m), k) for m in (2000, 100000, 1000000) for k in (2, 3, LIMIT_K)]),
    document([(triangular(m) + m, k) for m in (1414, 100000, 1000000) for k in (2, 7)]),
    document([(LIMIT_N - 1, k) for k in (2, 3, LIMIT_K)]),
    document([(triangular(LIMIT_M), LIMIT_K)] if triangular(LIMIT_M) <= LIMIT_N
             else [(LIMIT_N, LIMIT_K)]),
])

rng_low = random.Random(7)


def random_block(rng, count):
    cases = []
    for _ in range(count):
        if rng.random() < 0.3:
            m = rng.randint(1, LIMIT_M)
            n = min(LIMIT_N, max(1, triangular(m) + rng.randint(-2, 2)))
        else:
            n = rng.randint(10 ** 6, LIMIT_N)
        cases.append((n, rng.randint(2, LIMIT_K)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(n, k) for n in range(0, 31) for k in range(2, 7)]
    for index in range(0, len(cases), 40):
        yield f"g{index:03d}", document(cases[index:index + 40])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_pack", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1000000   2 \n 1234567\t3 \n",
    "1\r\n1000000 2\r\n",
    "2\n1000000 2\n\n1234567 3\n",
])
suite.add_many("11_state", [
    document([(1000000, 2), (1000000, 2)]),
    document([(1234567, 3), (1000000, 2), (1234567, 3)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT_N, LIMIT_K), (LIMIT_N, 2), (10 ** 6, LIMIT_K)]),
    document([(LIMIT_N, 3), (LIMIT_N - 1, LIMIT_K), (10 ** 6 + 1, LIMIT_K)]),
])
suite.add_many("13_long_run", [
    document([(LIMIT_N, 2)] * LIMIT_T),
    document([(10 ** 6, LIMIT_K)] * LIMIT_T),
])
suite.add("14_extreme", "combined_maxima", "1\n1000000000000000\t100\n")
suite.add("15_envelope", "no_final_newline", "1\n1000000 2", raw=True)
suite.add_many("15_envelope", [
    "1\n1000000\t2\n",
    "2\r\n1000000 2\r\n1234567 3\r\n",
    "1\n1000000 2 \n",
    "1\n0001000000 002\n",
])
suite.add_many("18_precision", [
    document([(triangular(m), k) for m in (1414, 100000, 1000000) for k in (2, LIMIT_K)]),
    document([(triangular(m) - 1, k) for m in (1414, 100000, 1000000) for k in (2, LIMIT_K)]),
    document([(triangular(m) + m, k) for m in (1414, 100000, 1000000) for k in (2, LIMIT_K)]),
])
suite.skip("16_recursion", "the turn count is a closed form found by a bounded loop, so no recursion exists")
suite.skip("17_memory", "only a few 64-bit scalars are kept per case, far below the 1536 MB limit")
suite.skip("19_collision", "the solution never hashes anything; every step is exact integer arithmetic")
suite.skip("20_heuristic_trap", "the turn count is exact integer search, leaving no greedy choice to mislead")


report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
