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

VALUES = [137, 1315, 73, 136, 255, 1384, 16385]


def form(value):
    if value == 0:
        return "2(0)"
    if value == 1:
        return "2"
    bits = bin(value)[2:]
    parts = []
    for index, bit in enumerate(bits):
        if bit != '1':
            continue
        exponent = len(bits) - 1 - index
        if exponent == 0:
            parts.append("2(0)")
        elif exponent == 1:
            parts.append("2")
        else:
            parts.append(f"2({form(exponent)})")
    return "+".join(parts)


EXPECTED = "\n".join(f"{value}={form(value)}" for value in VALUES) + "\n"


def oracle(text):
    return EXPECTED


assert oracle("") == ("137=2(2(2)+2+2(0))+2(2+2(0))+2(0)\n"
                      "1315=2(2(2+2(0))+2)+2(2(2+2(0)))+2(2(2)+2(0))+2+2(0)\n"
                      "73=2(2(2)+2)+2(2+2(0))+2(0)\n"
                      "136=2(2(2)+2+2(0))+2(2+2(0))\n"
                      "255=2(2(2)+2+2(0))+2(2(2)+2)+2(2(2)+2(0))+2(2(2))+2(2+2(0))+2(2)+2+2(0)\n"
                      "1384=2(2(2+2(0))+2)+2(2(2+2(0)))+2(2(2)+2)+2(2(2)+2(0))+2(2+2(0))\n"
                      "16385=2(2(2+2(0))+2(2)+2)+2(0)\n")

generator = random.Random(20261210)
MAX_INPUT = " " * 100000
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = oracle("")
MAX_OUTPUT_EXPECTED = MAX_OUTPUT

suite = Suite("EASYPROB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add("01_sample", "no_input", "", raw=True, expected=EXPECTED)
suite.add_many("02_tiny", ["\n", " \n", "\t\n", "\n \n"])
suite.add_many("03_boundary", ["\r\n", "\n\n\n", " " * 2000])
suite.add_many("04_structured", ["\n" * 100, " \t " * 100])
suite.add_many("05_adversarial", ["   \r\n\t\t\n   ", " " * 10, "\n" * 10, "\t \r\n" * 5])

whitespace = " \t\r\n"


def random_block(generator, count):
    return "".join(generator.choice(whitespace) for _ in range(generator.randint(100, 200)))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    shapes = ["\n", " \n", "\t\n", "\r\n", "\n\n", " \t\n", "\r\n\r\n"]
    for start in range(0, len(shapes), 3):
        yield f"g{start:03d}", "".join(shapes[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_spaces", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fixed_seven_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [" \r\n ", "\r\n\r\n\r\n", "\t\t\t"])
suite.add_many("11_state", ["\n\r\n", "\r\n\n"])
suite.add("13_long_run", "long_whitespace", " " * 50000 + "\n")
suite.add("14_extreme", "combined_maxima", " \r\n\t" * 3000)
suite.add("15_envelope", "no_final_newline", " ", raw=True)
suite.add("15_envelope", "tabs", "\t\t")
suite.skip("12_numeric", "the program takes no input and prints fixed values")
suite.skip("16_recursion", "the formatter recursion is bounded by the five-bit exponents")
suite.skip("17_memory", "a few short strings are the whole state")
suite.skip("18_precision", "no arithmetic is performed, only a textual representation")
suite.skip("19_collision", "there is no hashing anywhere in the formatter")
suite.skip("20_heuristic_trap", "the output is fully determined, with no search")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
