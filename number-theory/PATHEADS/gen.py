#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

LIMIT = 1000000
SIZE = 100000
SAMPLE = "5\n2\n1\n2\n3\n4\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + n]]
    top = max(values) if values else 0
    frequency = [0] * (top + 1)
    for value in values:
        frequency[value] += 1
    pats = [0] * (top + 1)
    for divisor in range(1, top + 1):
        many = frequency[divisor]
        if many:
            for multiple in range(divisor, top + 1, divisor):
                pats[multiple] += many
    return "".join(f"{pats[value] - 1}\n" for value in values)


assert oracle(SAMPLE) == "2\n0\n2\n1\n3\n"

MAX_INPUT = document([LIMIT] * SIZE)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1] * SIZE)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED.count("\n") == SIZE
assert len(MAX_OUTPUT_EXPECTED.splitlines()[0]) == len(str(SIZE - 1))

suite = Suite("PATHEADS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([LIMIT]),
    document([1, 1]),
    document([1, 2]),
])
suite.add_many("03_boundary", [
    document([1, LIMIT]),
    document([LIMIT, 1]),
    document([2] * SIZE),
    document([LIMIT - 1, LIMIT]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 1000),
    document([1, 2] * 500),
    document([index % 3 + 1 for index in range(1000)]),
])
suite.add("05_adversarial", "all_small_distinct", document(list(range(1, SIZE + 1))))
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 200))]),
    seeds=32, per_seed=20)


def exhaustive_documents():
    for length in (1, 2, 3):
        for values in itertools.product((2, 3, 5), repeat=length):
            yield f"l{length}_{''.join(map(str, values))}", document(list(values))


suite.exhaustive_cases(exhaustive_documents)
suite.add("08_max_input", "all_max_value", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_one", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("10_format", "spare_spaces", " 5 \n 2 \n 1 \n 2 \n 3 \n 4 \n", raw=True)
suite.add("10_format", "blank_lines", "5\n\n2\n\n1\n2\n3\n4\n", raw=True)
suite.add("10_format", "one_line", "5\n2 1 2 3 4\n", raw=True)
suite.add("10_format", "no_final_newline", "5\n2\n1\n2\n3\n4", raw=True)
suite.add_many("11_state", [
    document([2, 3] * 500),
    document([3, 2] * 500),
    document([6, 2, 3] * 100),
])
suite.add_many("12_numeric", [
    document([LIMIT, LIMIT - 1, LIMIT, LIMIT - 1]),
    document([999983, 999979]),
    document([720720, 360360, 720720]),
])
suite.add("13_long_run", "cycle_ten", document([index % 10 + 1 for index in range(SIZE)]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * (SIZE - 1) + [1]))
suite.add("15_envelope", "leading_zeros", "1\n0000001\n", raw=True)
suite.add("15_envelope", "tabs", "5\n2\t1\t2\t3\t4\n", raw=True)
suite.add("15_envelope", "crlf", "5\r\n2\r\n1\r\n2\r\n3\r\n4\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "5\n2 \n1 \n2 \n3 \n4 \n", raw=True)
suite.add("16_recursion", "power_chain", document([1 << power for power in range(20)]))
suite.add("17_memory", "spread_distinct", document([1 + index * 10 for index in range(SIZE)]))
suite.add("18_precision", "all_max_minus_one", document([LIMIT - 1] * SIZE))
suite.add_many("19_collision", [
    document([6, 12, 18, 24, 30, 36] * 100),
    document([2] * 500 + [4] * 500 + [8] * 500),
])
suite.add("20_heuristic_trap", "nested_chain", document([1, 1, 2, 2, 4, 4, 8, 8, 16, 16]))
suite.add("20_heuristic_trap", "many_divisors", document([840, 720, 360, 180, 90, 45, 15, 5, 1]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
