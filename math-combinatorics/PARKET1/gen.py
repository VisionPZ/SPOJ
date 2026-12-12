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

SAMPLE = "8 1\n"


def oracle(text):
    red, brown = (int(token) for token in text.split())
    product = red + brown
    total = (red + 4) // 2
    for width in range(3, int(product ** 0.5) + 2):
        if product % width:
            continue
        length = product // width
        if length + width == total:
            return f"{max(length, width)} {min(length, width)}\n"
    raise ValueError(f"no room for red={red} brown={brown}")


assert oracle(SAMPLE) == "3 3\n"
assert oracle("10 2\n") == "4 3\n"


def document(red, brown):
    return f"{red} {brown}\n"


def room(length, width):
    return document(2 * length + 2 * width - 4, (length - 2) * (width - 2))


generator = random.Random(20261212)
MAX_INPUT = room(1251, 1251)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
WIDE_INPUT = room(1249, 1253)
WIDE_EXPECTED = oracle(WIDE_INPUT)

suite = Suite("PARKET1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    room(3, 4),
    room(4, 5),
    room(3, 6),
    room(3, 7),
])
suite.add_many("03_boundary", [
    room(1250, 1251),
    room(3, 8),
    room(4, 8),
    room(9, 8),
])
suite.add_many("04_structured", [
    room(9, 9),
    room(4, 4),
    room(1000, 1000),
    room(1000, 3),
])
suite.add_many("05_adversarial", [
    room(3, 2499),
    room(4, 2499),
    room(1250, 1252),
])
suite.random_cases(lambda rng, count: room(
    rng.randint(3, 1252), rng.randint(3, 1252)), seeds=32, per_seed=20)


def exhaustive_blocks():
    for length in range(5, 9):
        for width in range(length, 9):
            yield f"g{length:02d}{width:02d}", room(length, width)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "largest_red", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_four_digit_sides", WIDE_INPUT, expected=WIDE_EXPECTED)
suite.add_many("10_format", [
    " 8  1 \n",
    "8\t1\r\n",
])
suite.add_many("11_state", [
    room(30, 31),
    room(30, 32),
])
suite.add("12_numeric", "largest_product", room(1249, 1250))
suite.add("13_long_run", "near_max_red", room(1251, 1249))
suite.add("14_extreme", "combined_maxima", room(1252, 1249))
suite.add("15_envelope", "no_final_newline", "10 2", raw=True)
suite.add("15_envelope", "tabs", "10\t2\n")
suite.add("15_envelope", "leading_zeros", "008 001\n")
suite.skip("16_recursion", "the input is a single pair of integers with no nesting")
suite.skip("17_memory", "only two integers are stored")
suite.add("18_precision", "max_discriminant", room(1252, 1251))
suite.skip("19_collision", "the solution uses integer arithmetic and no hashing")
suite.add("20_heuristic_trap", "not_square", room(40, 41))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
