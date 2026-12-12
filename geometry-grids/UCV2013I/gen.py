#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1 4\n2 4\n1 8\n0 0\n"


def radius(r, n):
    return r / math.sin(math.pi / (2.0 * n))


def oracle(text):
    tokens = text.split()
    lines = []
    index = 0
    while index + 1 < len(tokens):
        r = int(tokens[index])
        n = int(tokens[index + 1])
        index += 2
        if r == 0 and n == 0:
            break
        lines.append(f"{radius(r, n):.2f}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2.61\n5.23\n5.13\n"

for r, n in ((1, 4), (2, 4), (1, 8), (100, 2), (37, 1234), (100, 10000)):
    via_sin = radius(r, n)
    via_cos = 2.0 * r / math.sqrt(2.0 - 2.0 * math.cos(math.pi / n))
    assert abs(via_sin - via_cos) <= 1e-9 * via_sin, (r, n, via_sin, via_cos)


def document(pairs):
    return "".join(f"{r} {n}\n" for r, n in pairs) + "0 0\n"


MAX_INPUT = document([(100, 10000)] * 30000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100, 9999)] * 30000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("UCV2013I", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(1, 10000)]),
    document([(100, 2)]),
    document([(2, 2)]),
    document([]),
])
suite.add_many("03_boundary", [
    document([(100, 10000)]),
    document([(100, 9999)]),
    document([(99, 10000)]),
    document([(1, 9999)]),
    document([(1, 2), (100, 10000)]),
    document([(100, 2), (1, 10000)]),
])
ascending = [(r, n) for n in range(2, 8) for r in (1, 2, 50, 100)]
suite.add_many("04_structured", [
    document(ascending),
    document(list(reversed(ascending))),
    document([(7, 7)] * 10),
    document([(1, 2), (100, 10000)] * 4),
    document([(r, r) for r in range(2, 101)]),
])
suite.add_many("05_adversarial", [
    document([(100, 10000)] * 500),
    document([(1, 10000)] * 500),
    document([(1, 2)] * 500),
    document([(100, 2)] * 500),
    document([(100, 10000)] * 300 + [(1, 2)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 100), rng.randint(2, 10000))
     for _ in range(rng.randint(3, 12))]),
    seeds=32, per_seed=8)


def exhaustive_blocks():
    pairs = [(r, n) for r in range(1, 5) for n in range(2, 7)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thirty_thousand_long", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  4 \n 2 4 \n 1 8 \n 0 0 \n",
    "\n\n1 4\n\n2 4\n\n0 0\n\n",
    "1 4\n\n\n2 4\n0 0\n",
    "  100  10000  \n 1 2 \n 0 0 \n",
])
suite.add_many("11_state", [
    document([(1, 4), (1, 4), (1, 4)]),
    document([(1, 4), (100, 10000), (1, 4)]),
    document([(100, 10000), (1, 4), (100, 10000)]),
    document([(2, 4), (1, 8), (2, 4)]),
])
suite.add_many("12_numeric", [
    document([(100, 10000), (100, 9998)]),
    document([(100, 3)]),
    document([(100, 6)]),
    document([(100, 4)]),
    document([(1, 10000), (1, 9999)]),
    document([(100, 10000), (99, 10000), (98, 10000)]),
])
suite.add("13_long_run", "five_thousand_mid", document([(37, 1234)] * 5000))
suite.add("14_extreme", "combined_maxima",
          document([(100, 10000), (100, 9999), (99, 10000), (1, 2)]))
suite.add("15_envelope", "no_terminator_no_newline", "1 4\n2 4", raw=True)
suite.add("15_envelope", "no_terminator_newline", "1 4\n2 4\n", raw=True)
suite.add("15_envelope", "tabs", "1\t4\n2\t4\n0\t0\n")
suite.add("15_envelope", "crlf", "1 4\r\n2 4\r\n0 0\r\n")
suite.add("15_envelope", "leading_zeros", "0001 0004\n0002 0004\n0 0\n")
suite.add("15_envelope", "spaces", "  1   4  \n 2 4 \n 0 0 \n")
suite.add("15_envelope", "terminator_no_newline", "1 4\n0 0", raw=True)
suite.skip("16_recursion", "the answer is one closed-form trigonometric evaluation, with no recursion")
suite.skip("17_memory", "two integers and one double are the whole state, whatever the input size")
suite.add_many("18_precision", [
    document([(100, 3), (100, 6), (100, 12)]),
    document([(82, 3693)]),
    document([(82, 3693), (82, 3694)]),
])
suite.skip("19_collision", "no hashing, map or set appears anywhere in the arithmetic")
suite.add_many("20_heuristic_trap", [
    document([(100, 2), (100, 3), (100, 4), (100, 5)]),
    document([(1, 2), (1, 3), (1, 4)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
