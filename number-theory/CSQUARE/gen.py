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

SAMPLE = "2\n2 10 10\n3 21101 19\n"


def to_base3(value):
    if value == 0:
        return "0"
    digits = []
    while value > 0:
        digits.append(str(value % 3))
        value //= 3
    return "".join(reversed(digits))


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        a = int(tokens[position])
        b = int(tokens[position + 1], 3)
        m = int(tokens[position + 2])
        position += 3
        lines.append(str(pow(a, b, m)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "8\n3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for a, b, m in cases:
        text += f"{a} {b} {m}\n"
    return text


generator = random.Random(20261213)
MAX_CASES = [(999999999 - index, "2" * 249, 100000) for index in range(20000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [
    (generator.randint(0, 1000000000),
     "".join(generator.choice("012") for _ in range(249)),
     99991)
    for _ in range(20000)
]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CSQUARE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, "0", 1)]),
    document([(0, "0", 7)]),
    document([(0, "1", 7)]),
    document([(5, "0", 7)]),
    document([(2, "1", 10)]),
    document([(2, "2", 10)]),
    document([(10, "10", 1)]),
])
suite.add_many("03_boundary", [
    document([(1000000000, "2" * 249, 100000)]),
    document([(1000000000, "2" * 249, 99991)]),
    document([(1, "2" * 249, 100000)]),
    document([(1000000000, "0", 100000)]),
    document([(999999999, "1" + "0" * 248, 99991)]),
    document([(1000000000, "2" * 249, 1)]),
])
suite.add_many("04_structured", [
    document([(index, to_base3(index), 97) for index in range(50)]),
    document([(index, to_base3(index), 97) for index in range(49, -1, -1)]),
    document([(7, "21", 13)] * 10),
    document([(5, "12", 7), (5, "12", 7), (5, "12", 7)]),
    document([(index % 2 * 1000, to_base3(index * 7), 1 + index % 9)
              for index in range(40)]),
])
suite.add_many("05_adversarial", [
    document([(999999999, "2" * 249, 100000)]),
    document([(123456789, "1" + "0" * 248, 65536)]),
    document([(2, "2" * 249, 2)]),
    document([(100000, "2" * 249, 100)]),
    document([(99991, "2" * 249, 99991)]),
    document([(999999937, "2" * 249, 99989)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        length = rng.randint(1, 249)
        b = "".join(rng.choice("012") for _ in range(length))
        cases.append((rng.randint(0, 1000000000), b, rng.randint(1, 100000)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=10)


def exhaustive_blocks():
    cases = [(a, to_base3(b), m)
             for a in range(4) for b in range(9) for m in range(1, 5)]
    for index in range(0, len(cases), 12):
        yield f"g{index:03d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_thousand_long_exponents", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2  10  10 \n 3\t21101\t19 \n",
    "2\r\n2 10 10\r\n3 21101 19\r\n",
    "1\n2 00010 10\n",
    "1\n2 10 10 \n",
])
suite.add_many("11_state", [
    document([(2, "10", 10)] * 5),
    document([(2, "10", 10), (10, "2", 2)]),
    document([(7, "21", 1), (7, "21", 13), (7, "21", 1)]),
])
suite.add_many("12_numeric", [
    document([(1000000000, "2" * 249, 100000),
              (1000000000, "2" * 249, 99999)]),
    document([(1000000000, "2" * 249, 99999)]),
    document([(999999998, "2" * 249, 100000)]),
    document([(1, "0", 100000)]),
    document([(0, "2" * 249, 100000)]),
])
suite.add("13_long_run", "two_thousand_max_cases",
          document([(1000000000, "2" * 249, 100000)] * 2000))
suite.add("14_extreme", "combined_maxima",
          document([(999999999, "2" * 249, 100000),
                    (1000000000, "2" * 249, 99999)]))
suite.add("15_envelope", "no_final_newline", "1\n2 10 10", raw=True)
suite.add("15_envelope", "tabs", "2\n2\t10\t10\n3\t21101\t19\n")
suite.add("15_envelope", "crlf_short", "1\r\n5 102 7\r\n")
suite.add("15_envelope", "trailing_spaces", "1\n3 21101 19 \n")
suite.skip("16_recursion", "the exponent is consumed digit by digit in a loop, so no recursion exists")
suite.skip("17_memory", "the whole state is two 64-bit integers and a 300-byte digit buffer")
suite.skip("18_precision", "all arithmetic is exact integer modulo below 10^10, with no floating point")
suite.skip("19_collision", "no hash container is used; base-3 digits are processed in place")
suite.skip("20_heuristic_trap", "the base-3 digit loop is exact and makes no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
