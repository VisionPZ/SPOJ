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

MAX_BASE = 100


def build_answer():
    lines = []
    for a in range(2, MAX_BASE + 1):
        a3 = a ** 3
        for b in range(2, a):
            b3 = b ** 3
            for c in range(b, a):
                c3 = c ** 3
                remainder = a3 - b3 - c3
                if remainder < c3:
                    break
                d = round(remainder ** (1.0 / 3.0))
                for candidate in (d - 1, d, d + 1):
                    if candidate >= c and candidate ** 3 == remainder:
                        lines.append(f"Cube = {a}, Triple = ({b},{c},{candidate})")
    return "\n".join(lines) + "\n"


ANSWER = build_answer()
assert ANSWER.count("\n") == 81
assert ANSWER.startswith("Cube = 6, Triple = (3,4,5)\n")
assert "Cube = 100, Triple = (35,70,85)\n" in ANSWER


def oracle(text):
    return ANSWER


def junk(rng, length):
    pieces = []
    for _ in range(length):
        roll = rng.random()
        if roll < 0.3:
            pieces.append(rng.choice("0123456789"))
        elif roll < 0.6:
            pieces.append(rng.choice("abcdefghijklmnopqrstuvwxyz"))
        elif roll < 0.8:
            pieces.append(rng.choice(" \n\t\r"))
        else:
            pieces.append(rng.choice("-+."))
    return "".join(pieces)


def random_block(rng, count):
    return junk(rng, rng.randint(1, count * 3))


MAX_INPUT = "\n".join(f"{index} {index * 7 % 1000} {index * 13 % 1000}"
                     for index in range(40000)) + "\n"

suite = Suite("CUBES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(ANSWER.encode("ascii")))
suite.sample("")
suite.add_many("02_tiny", ["\n", " ", "\r\n", "0", "2\n"])
suite.add_many("03_boundary", [
    "1", "100", "999999999999999999999999", "-1 -2 -3", "100 100 100\n",
])
suite.add_many("04_structured", [
    "".join(f"{value}\n" for value in range(1, 101)),
    "a b c d\na b c d\n", "Cube = 6, Triple = (3,4,5)\n",
])
suite.add_many("05_adversarial", [
    "a" * 100000,
    "9" * 100000,
    ("0 " * 50000),
])
suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    words = []
    for length in range(0, 6):
        for value in range(2 ** length):
            digits = []
            current = value
            for _ in range(length):
                digits.append("a" if current % 2 == 0 else "0")
                current //= 2
            words.append("".join(reversed(digits)))
    for start in range(0, len(words), 20):
        yield f"g{start:03d}", "\n".join(words[start:start + 20]) + "\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "table_columns", MAX_INPUT)
suite.add("09_max_output", "fixed_answer", "x")
suite.add_many("10_format", [
    "\r\n\r\n123\r\n456\r\n",
    "   1   2   3   \n",
    "\t\t\t",
])
suite.add_many("11_state", [
    "0 0 0\n" * 1000,
    ("1 2 3\n4 5 6\n" * 500),
])
suite.add_many("12_numeric", [
    "2147483647 2147483648 4294967296\n",
    "-2147483648 9223372036854775807\n",
])
suite.add("13_long_run", "repeated_lines", "100 100 100\n" * 60000)
suite.add("14_extreme", "combined", ("".join(f"{value} {value ** 2} {value ** 3}\n"
                                            for value in range(1, 1001))))
suite.add("15_envelope", "no_final_newline", "junk without newline", raw=True)
suite.add("15_envelope", "huge_single_token", "a" * 500000, raw=True)
suite.add("15_envelope", "tabs_crlf", "1\t2\t3\r\n4\t5\t6\r\n", raw=True)
suite.skip("16_recursion",
           "the program is three flat loops over bases with a direct table lookup, no recursion")
suite.skip("17_memory",
           "the only allocation is a fixed one megabyte cube table; the statement sends no input to size it")
suite.skip("18_precision",
           "all arithmetic is exact integer cube comparison with no floating point in the solution")
suite.skip("19_collision",
           "the cube lookup is a direct addressed array indexed by value, not a hash container")
suite.skip("20_heuristic_trap",
           "the triple search is exhaustive with breaks that only prune provably empty ranges")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
