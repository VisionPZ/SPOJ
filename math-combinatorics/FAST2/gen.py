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

MOD = 1298074214633706835075030044377087
SAMPLE = "3\n0\n1\n2\n"


def formula(n):
    return (pow(2, n + 1, MOD) - 1) % MOD


def brute(n):
    return sum(1 << k for k in range(n + 1)) % MOD


for exponent in range(0, 201):
    assert formula(exponent) == brute(exponent), exponent


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    lines = [str(formula(int(tokens[1 + index]))) for index in range(count)]
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "1\n3\n7\n"


def document(values):
    if not values:
        return "0\n"
    return f"{len(values)}\n" + "\n".join(str(value) for value in values) + "\n"


MAX_INPUT = document([500 if index % 2 == 0 else 499 for index in range(100000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([500] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FAST2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    "1\n0\n",
])
suite.add_many("03_boundary", [
    document([500, 499]),
    document([0, 500]),
    document([1]),
])
suite.add_many("04_structured", [
    document(list(range(501))),
    document([500] * 100),
    document([0, 500] * 50),
    document([250] * 200),
])
suite.add_many("05_adversarial", [
    document([500] * 1000),
    document([499] * 1000),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 500) for _ in range(rng.randint(1, 1000))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(0, 501, 50):
        yield f"g{start:03d}", document(list(range(start, min(start + 50, 501))))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "alternating", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 0 \n 1 \n 2 \n",
    "3\r\n0\r\n1\r\n2\r\n",
    "3\n\n0\n\n1\n\n2\n\n",
    "3\t0\t1\t2\n",
])
suite.add_many("11_state", [
    document([1, 2]),
    document([2, 1]),
    document([500, 0, 500, 0]),
])
suite.add_many("12_numeric", [
    document([500, 500]),
    document([0, 0]),
    document([498, 499, 500]),
])
suite.add("13_long_run", "cycles", document([index % 501 for index in range(20000)]))
suite.add("14_extreme", "combined_maxima", document([500] * 99999 + [0]))
suite.add("15_envelope", "no_final_newline", "2\n0\n1", raw=True)
suite.add_many("15_envelope", [
    "2\n0\t1\n",
    "2\r\n0\r\n1\r\n",
    "2\n0 \n1 \n",
    "2\n000\n001\n",
])
suite.skip("16_recursion", "the solution is a bounded loop over 501 table entries, with no recursion")
suite.skip("17_memory", "the largest allocation is a 502-entry table of 128-bit values")
suite.add("18_precision", "beyond_double", document([53, 54, 100, 200, 500]))
suite.skip("19_collision", "no hashing or key comparison is used anywhere in the solution")
suite.skip("20_heuristic_trap", "each step is an exact modular doubling, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
