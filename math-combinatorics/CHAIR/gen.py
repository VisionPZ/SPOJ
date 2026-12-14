#!/usr/bin/env python3
import math
import random
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 1000000003
SAMPLE = "4\n2\n"


def formula(n, k):
    total = 0
    available = n - k
    if 0 <= k <= available:
        total += math.comb(available, k)
    if k >= 1 and 0 <= k - 1 <= available - 1:
        total += math.comb(available - 1, k - 1)
    return total % MOD


def brute(n, k):
    if k == 0:
        return 1
    count = 0
    for chosen in combinations(range(n), k):
        spaced = all(chosen[index + 1] - chosen[index] >= 2
                     for index in range(len(chosen) - 1))
        wrap = chosen[0] + n - chosen[-1] >= 2
        if spaced and wrap:
            count += 1
    return count % MOD


for n in range(4, 15):
    for k in range(0, n + 1):
        assert formula(n, k) == brute(n, k), (n, k)

assert formula(100, 48) == 520625


def oracle(text):
    tokens = text.split()
    lines = []
    for position in range(0, len(tokens) - 1, 2):
        lines.append(str(formula(int(tokens[position]), int(tokens[position + 1]))))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "2\n"


def document(n, k):
    return f"{n}\n{k}\n"


PLANNED = {
    "02_tiny": [(4, 1), (4, 3), (4, 4)],
    "03_boundary": [(1000, 1), (1000, 2), (1000, 3), (1000, 501), (1000, 999),
                    (999, 500), (998, 499), (9, 9)],
    "04_structured": [(1000, 4), (1000, 250), (1000, 333), (1000, 251),
                      (997, 498), (999, 499)],
    "05_adversarial": [(1000, 502), (999, 501), (998, 500), (1000, 998),
                       (997, 500)],
    "08_max_input": [(1000, 1000)],
    "12_numeric": [(1000, 332), (999, 333), (998, 334), (1000, 335)],
    "13_long_run": [(1000, 499)],
    "14_extreme": [(1000, 500)],
    "18_precision": [(997, 331)],
    "20_heuristic_trap": [(9, 2)],
}

EXHAUSTIVE_PAIRS = [(n, k) for n in range(5, 9) for k in range(1, n + 1)]
reserved = {pair for pairs in PLANNED.values() for pair in pairs}
reserved |= set(EXHAUSTIVE_PAIRS) | {(4, 2)}

PASCAL = [[0] * 1001 for _ in range(1001)]
for row in range(1001):
    PASCAL[row][0] = 1
    for column in range(1, row + 1):
        PASCAL[row][column] = (PASCAL[row - 1][column - 1] + PASCAL[row - 1][column]) % MOD


def fast(n, k):
    total = 0
    available = n - k
    if 0 <= k <= available:
        total += PASCAL[available][k]
    if k >= 1 and 0 <= k - 1 <= available - 1:
        total += PASCAL[available - 1][k - 1]
    return total % MOD


MAX_OUTPUT_PAIR = None
MAX_OUTPUT_VALUE = -1
for n in range(4, 1001):
    for k in range(1, n + 1):
        if (n, k) in reserved:
            continue
        value = fast(n, k)
        if value > MAX_OUTPUT_VALUE:
            MAX_OUTPUT_VALUE = value
            MAX_OUTPUT_PAIR = (n, k)
assert MAX_OUTPUT_PAIR is not None
assert fast(*MAX_OUTPUT_PAIR) == formula(*MAX_OUTPUT_PAIR)

MAX_INPUT = document(1000, 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(*MAX_OUTPUT_PAIR)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CHAIR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

USED = {(4, 2)}


def add_pair(cls, n, k):
    assert (n, k) not in USED, (cls, n, k)
    USED.add((n, k))
    suite.add(cls, f"n{n}_k{k}", document(n, k))


suite.sample(SAMPLE)
for cls in ("02_tiny", "03_boundary", "04_structured", "05_adversarial"):
    for n, k in PLANNED[cls]:
        add_pair(cls, n, k)

suite.add("08_max_input", "max_pair", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 4 \n 2 \n",
    "4\r\n2\r\n",
    "4\t2\n",
    "\n\n4\n\n2\n\n",
])

for cls in ("12_numeric", "13_long_run", "14_extreme", "18_precision",
            "20_heuristic_trap"):
    for n, k in PLANNED[cls]:
        add_pair(cls, n, k)

suite.add_many("15_envelope", [
    "0004\n0002\n",
    "4 \n2 \n",
])
suite.add("15_envelope", "no_final_newline", "4\n2", raw=True)

for n, k in EXHAUSTIVE_PAIRS:
    add_pair("07_exhaustive", n, k)


def random_block(rng, count):
    pairs = []
    for _ in range(count):
        while True:
            n = rng.randint(4, 1000)
            k = rng.randint(1, n)
            if (n, k) not in USED:
                break
        USED.add((n, k))
        pairs.append((n, k))
    return "".join(document(n, k) for n, k in pairs)


suite.random_cases(random_block, seeds=32, per_seed=1)

suite.skip("11_state", "the statement defines exactly one N and one K, so no case repeats")
suite.skip("16_recursion", "the binomial product is a flat loop with no recursion")
suite.skip("17_memory", "a few 64-bit scalars are the entire state, with no arrays")
suite.skip("19_collision", "no hashing is used: the only keys are the integer pair (N, K)")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
