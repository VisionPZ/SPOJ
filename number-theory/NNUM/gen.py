#!/usr/bin/env python3
import random
import sys
from itertools import combinations_with_replacement
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n"
COUNTS = {}


def formula(n):
    if n not in COUNTS:
        total = 0
        for digits in combinations_with_replacement(range(10), n):
            value = sum(digit ** n for digit in digits)
            if 10 ** (n - 1) <= value <= 10 ** n - 1:
                if tuple(sorted(int(char) for char in str(value))) == digits:
                    total += 1
        COUNTS[n] = total
    return COUNTS[n]


def brute(n):
    low = 1 if n == 1 else 10 ** (n - 1)
    return sum(1 for value in range(low, 10 ** n)
               if value == sum(int(char) ** n for char in str(value)))


for size in range(1, 7):
    assert formula(size) == brute(size), size


def oracle(text):
    return "".join(f"{formula(int(token))}\n" for token in text.split())


assert oracle(SAMPLE) == "9\n"


def document(values):
    return "".join(f"{value}\n" for value in values)


MAX_INPUT = document([8])
MAX_OUTPUT = document([1])

suite = Suite("NNUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(oracle(MAX_OUTPUT).encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
])
suite.add_many("03_boundary", [
    document([7]),
])
suite.add_many("04_structured", [
    document(range(1, 9)),
    document(range(8, 0, -1)),
])
suite.add_many("05_adversarial", [
    document([8] * 512),
])
for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    values = [1 + seed % 8] * (1 + seed // 8)
    values += [rng.randint(1, 8) for _ in range(rng.randint(0, 4))]
    suite.add("06_random", f"s{seed:02d}", document(values), seed=seed)


def exhaustive_pairs():
    cases = [document([first, second])
             for first in range(1, 9) for second in range(1, 9)]
    for index in range(0, len(cases), 8):
        yield f"p{index:03d}", "".join(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_pairs)
suite.add("08_max_input", "max_n", MAX_INPUT)
suite.add("09_max_output", "triple_one", document([1, 1, 1]))
suite.add_many("10_format", [
    " 1 \n",
    "1\r\n",
    "\t1\n",
    "01\n",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([5, 6, 5, 6]),
])
suite.add("12_numeric", "max_repeated", document([8] * 100))
suite.add("13_long_run", "long_run", document([8] * 1024 + [1] * 3072))
suite.add("14_extreme", "combined", document([8, 7] * 400 + [1]))
suite.add("15_envelope", "no_final_newline", "8", raw=True)
suite.add("15_envelope", "no_final_newline_one", "1", raw=True)
suite.add_many("15_envelope", [
    "7\r\n",
    "7\t\n",
    "7 \n",
])
suite.skip("16_recursion", "the digit enumeration recursion is bounded by N <= 8, so it is at most eight levels deep")
suite.skip("17_memory", "the whole state is three fixed arrays and does not grow with the input")
suite.skip("18_precision", "every value is an integer below 10^9, so there is no rounding anywhere")
suite.skip("19_collision", "the solution uses no hashing or keyed containers, so nothing can collide")
suite.skip("20_heuristic_trap", "the solution enumerates every digit multiset exactly, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
