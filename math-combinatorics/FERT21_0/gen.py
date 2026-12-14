#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n2\n"

POWER_CACHE = {0: "1"}


def power_of_five(exponent):
    if exponent not in POWER_CACHE:
        POWER_CACHE[exponent] = str(5 ** exponent)
    return POWER_CACHE[exponent]


def answer(n):
    if n == 1:
        return "1"
    digits = power_of_five(n - 1)
    return "0." + "0" * (n - 1 - len(digits)) + digits


for check in range(1, 13):
    assert Fraction(answer(check)) == Fraction(2, 2 ** check), check
assert answer(20) == "0.0000019073486328125"


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = [answer(int(tokens[1 + index])) for index in range(count)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0.5\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def inline_document(values):
    return f"{len(values)}\n" + " ".join(map(str, values)) + "\n"


MAX_VALUES = [1000] * 1000
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = inline_document(MAX_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FERT21_0", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([4]),
    document([3]),
    document([1, 1]),
])
suite.add_many("03_boundary", [
    document([1000]),
    document([999]),
    document([1, 1000]),
    document([1000, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 11))),
    document(list(range(10, 0, -1))),
    document([7] * 10),
    document([index % 3 + 1 for index in range(30)]),
])
suite.add_many("05_adversarial", [
    document([1000] * 100),
    document([2] * 1000),
    document([999, 1000] * 3),
])
suite.add_many("10_format", [
    " 1 \n 2 \n",
    "2\n1 2\n",
    "1\n\t2\t\n",
])
suite.add_many("11_state", [
    document([2, 2]),
    document([2, 3, 2]),
])
suite.add_many("12_numeric", [
    document([1000, 1, 999]),
    document([2, 1]),
])
suite.add_many("13_long_run", [
    document([999] * 1000),
    document([500] * 1000),
])
suite.add_many("14_extreme", [
    document([1000, 1] * 500),
])
for label, text in [
    ("no_final_newline", "1\n2"),
    ("crlf", "1\r\n2\r\n"),
    ("spaces", "  2\n 1  2 \n"),
    ("blank_line", "1\n2\n\n"),
]:
    suite.add("15_envelope", label, text, raw=True)
suite.add_many("18_precision", [
    document([1000, 999, 998]),
    document([997]),
])
suite.add_many("20_heuristic_trap", [
    document([2, 1, 2]),
    document([10, 100]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000) for _ in range(rng.randint(1, 60))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(41, 81, 10):
        values = list(range(start, start + 10))
        yield f"g{start:03d}", document(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max_inline", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.skip("16_recursion", "the solution is a flat loop over a digit string")
suite.skip("17_memory", "the largest state is a 700-digit decimal string")
suite.skip("19_collision", "no hashing or associative container is used")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
