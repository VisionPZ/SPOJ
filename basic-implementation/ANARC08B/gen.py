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

SAMPLE = "010079010+010079=\n106010+010=\nBYE\n"
CODES = ["063", "010", "093", "079", "106", "103", "119", "011", "127", "107"]


def encode(value):
    return "".join(CODES[int(digit)] for digit in str(value))


def decode(text):
    value = 0
    for index in range(0, len(text), 3):
        value = value * 10 + CODES.index(text[index:index + 3])
    return value


for digit in range(10):
    assert decode(CODES[digit]) == digit
for value in (1, 9, 10, 42, 144, 999999998):
    assert decode(encode(value)) == value


def oracle(text):
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line == "BYE":
            continue
        first, rest = line.split("+")
        second = rest.rstrip("=")
        lines.append(f"{first}+{second}={encode(decode(first) + decode(second))}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "010079010+010079=010106106\n106010+010=106093\n"


def document(pairs, bye=True):
    text = "".join(f"{encode(a)}+{encode(b)}=\n" for a, b in pairs)
    return text + ("BYE\n" if bye else "")


MAX_COUNT = 10000
MAX_INPUT = document([(499999998, 500000000)] * MAX_COUNT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(499999999, 499999999)] * MAX_COUNT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC08B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 2)]),
    document([(1, 9)]),
])
suite.add_many("03_boundary", [
    document([(1, 1), (1, 9)]),
    document([(8, 1)]),
    document([(499999999, 499999999)]),
    document([(500000000, 499999999)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1, 10)]),
    document([(index, 10 - index) for index in range(1, 10)]),
    document([(index, 111111111) for index in range(1, 6)]),
])
suite.add_many("05_adversarial", [
    document([(499999998, 500000000)]),
    document([(111111111, 888888888)]),
    document([(99999999, 900000000)]),
])
suite.random_cases(lambda rng, count: document([
    (rng.randint(1, 500000000), rng.randint(1, 499999999)) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(a, b) for a in range(1, 10) for b in range(1, 10)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_result", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  010+010=  \n\n  079+079= \nBYE\n",
    "010+010=\r\n079+079=\r\nBYE\r\n",
    "\n010+010=\n\n079+079=\n\nBYE\n\n",
])
suite.add_many("11_state", [
    document([(42, 42), (42, 42), (42, 42)]),
    document([(42, 42), (144, 144), (42, 42)]),
])
suite.add("12_numeric", "nine_displays",
         document([(123456789, 876543210), (999999998, 1)]))
suite.add("13_long_run", "repeat_sum", document([(106, 106)] * 1000))
suite.add("14_extreme", "combined_maxima",
         document([(499999999, 499999999)] * 5000 + [(1, 1)] * 5000))
suite.add("15_envelope", "no_final_newline", "010+010=\nBYE", raw=True)
suite.add("15_envelope", "no_terminator", "010+010=\n079+079=", raw=True)
suite.skip("16_recursion", "only sequential scans over a short line are used")
suite.skip("17_memory", "one 256-byte line buffer is the whole state")
suite.skip("18_precision", "the sum is below 10^9 and exact in 64 bits")
suite.skip("19_collision", "a linear scan over ten codes replaces any table lookup")
suite.add("20_heuristic_trap", "carry_creates_a_display", document([(5, 5), (9, 9)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
