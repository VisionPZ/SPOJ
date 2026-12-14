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
SAMPLE = "2\n1\n2\n"


def formula(n):
    if n == 1:
        return 1
    return (n + 1) * pow(2, n - 2, MOD) % MOD


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        lines.append(f"Case {index + 1}: {formula(int(tokens[index + 1]))}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 1\nCase 2: 3\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


generator = random.Random(20261214)
MAX_INPUT = document([100000] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
output_n = max(range(2, 100000), key=lambda n: len(str(formula(n))))
MAX_OUTPUT = document([output_n] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("OHANISER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 1]),
    document([2, 1, 2]),
])
suite.add_many("03_boundary", [
    document([100000]),
    document([99999]),
    document([1, 100000]),
    document([2, 3]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 500),
    document([1, 100000] * 500),
])
suite.add_many("05_adversarial", [
    document([2] * 100000),
    document([2, 1]),
    document([100000, 1, 2]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100000) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(range(1, 201))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1 \n",
    "1\r\n2\r\n",
    "2\n3\t4\n",
    "1\n00005\n",
])
suite.add_many("11_state", [
    document([7, 7]),
    document([5, 5, 5]),
])
suite.add("12_numeric", "largest_values", document([99998, 99999, 100000]))
suite.add("13_long_run", "alternating_max", document([1 if index % 2 else 100000
                                                     for index in range(100000)]))
suite.add("14_extreme", "combined_maxima", document([100000] * 99999 + [1]))
suite.add_many("15_envelope", [
    ("no_final_newline", "1\n42", ""),
    ("tabs", "2\n1\t100000\n", ""),
    ("crlf", "2\r\n1\r\n2\r\n", ""),
    ("trailing_spaces", "1\n3   \n", ""),
])
suite.skip("16_recursion", "no recursion is used; the powers are built iteratively")
suite.skip("17_memory", "the only allocation is one int per case plus a power table")
suite.skip("18_precision", "all arithmetic is exact modular integer arithmetic")
suite.skip("19_collision", "no hashing or keyed container appears in the algorithm")
suite.skip("20_heuristic_trap", "the closed form is derived exactly, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
