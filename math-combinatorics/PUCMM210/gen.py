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

SAMPLE = "3\n2\n10\n3\n"
MOD = 1000000003
LIMIT = 1000000

PREFIX = [0] * (LIMIT + 1)
WRAPS = []
for k in range(1, LIMIT + 1):
    triangular = k * (k + 1) // 2
    PREFIX[k] = (PREFIX[k - 1] + (triangular % MOD) * (triangular % MOD)) % MOD
    if PREFIX[k] < PREFIX[k - 1] and len(WRAPS) < 8:
        WRAPS.append(k)


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    return "\n".join(str(PREFIX[int(tokens[1 + index])]) for index in range(count)) + "\n"


assert oracle(SAMPLE) == "10\n7942\n46\n"

MAX_INPUT = document([LIMIT] * 99999 + [LIMIT - 1])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PUCMM210", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([1, LIMIT]),
    document([LIMIT, 1]),
    document([LIMIT]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([12345] * 50),
    document([1, LIMIT, 2, LIMIT - 1, 3, LIMIT - 2]),
    document([7] * 100),
])
suite.add("05_adversarial", "wrap_points", document(WRAPS + [LIMIT]))
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "1\r\n5\r\n",
    "1\n5 \n",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([5, 3, 5]),
    document([LIMIT, LIMIT, LIMIT]),
])
suite.add_many("12_numeric", [
    document([LIMIT, LIMIT - 1, LIMIT - 2]),
    document([LIMIT - 2, LIMIT - 1, LIMIT]),
])
suite.add("13_long_run", "hundred_thousand_mid", document([500000] * 100000))
suite.add("14_extreme", "max_then_min", document([LIMIT] * 50000 + [1] * 50000))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add_many("15_envelope", [
    "1\n\t5\t\n",
    "1\n000005\n",
])
suite.add("17_memory", "prefix_table_full", document([LIMIT] * 1000))
suite.add("18_precision", "modulo_wrap_values", document(WRAPS[:4] + [k - 1 for k in WRAPS[:4]]))
suite.skip("16_recursion", "the prefix table is built with a flat loop and no recursion")
suite.skip("19_collision", "the table is indexed directly, with no hashing or keyed lookup")
suite.skip("20_heuristic_trap", "the closed-form prefix is exact, so no heuristic is applied")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
