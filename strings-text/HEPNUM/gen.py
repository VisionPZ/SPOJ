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

DIGITS = "0123456789ABCDEFG"
MAX_DIGITS = 100000
TERMINATOR = "* *\n"
SAMPLE = "006F B3B\n0000 0\n* *\n"


def numeric(text):
    total = 0
    for char in text:
        total = total * 17 + DIGITS.index(char)
    return total


def canonical(text):
    stripped = text.lstrip("0")
    return stripped or "0"


def compare(first, second):
    left = canonical(first)
    right = canonical(second)
    if len(left) != len(right):
        return "<" if len(left) < len(right) else ">"
    if left < right:
        return "<"
    if right < left:
        return ">"
    return "="


SMALL = ("0", "1", "A", "0G", "10", "00F", "G", "0000")
for first in SMALL:
    for second in SMALL:
        left, right = numeric(first), numeric(second)
        expected = "<" if left < right else ">" if left > right else "="
        assert compare(first, second) == expected, (first, second)


def oracle(text):
    tokens = text.split()
    lines = []
    index = 0
    while index + 1 < len(tokens):
        first, second = tokens[index], tokens[index + 1]
        index += 2
        if first == "*" and second == "*":
            break
        lines.append(compare(first, second))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "<\n=\n"


def document(pairs):
    return "".join(f"{first} {second}\n" for first, second in pairs) + TERMINATOR


def random_text(rng, length):
    return "".join(rng.choice(DIGITS) for _ in range(length))


MAX_INPUT = document([
    ("G" * MAX_DIGITS, "G" * MAX_DIGITS),
    ("G" * MAX_DIGITS, "F" + "G" * (MAX_DIGITS - 1)),
    ("0" + "G" * (MAX_DIGITS - 1), "G" * MAX_DIGITS),
    ("0" * MAX_DIGITS, "0" * (MAX_DIGITS - 1) + "1"),
    ("1" + "0" * (MAX_DIGITS - 1), "G" * (MAX_DIGITS - 1)),
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("0", "0")] * 250000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN = document([
    ("G" * MAX_DIGITS, "G" * MAX_DIGITS),
    ("G" * MAX_DIGITS, "0" * MAX_DIGITS),
] * 5)
EXTREME = document([
    ("G" * MAX_DIGITS, "G" * (MAX_DIGITS - 1) + "F"),
    ("0" * MAX_DIGITS, "0" * MAX_DIGITS),
    ("F" * MAX_DIGITS, "F" * MAX_DIGITS),
])
MEMORY = document([
    ("G" * MAX_DIGITS, "G" * (MAX_DIGITS - 1)),
    ("0" * MAX_DIGITS, "0" * MAX_DIGITS),
])
BOUNDARY = document([
    ("0" * (MAX_DIGITS - 1) + "G", "0" * (MAX_DIGITS - 1) + "F"),
    ("1" + "0" * (MAX_DIGITS - 1), "1" + "0" * (MAX_DIGITS - 1)),
    ("1" + "0" * (MAX_DIGITS - 1), "G" * (MAX_DIGITS - 1)),
    ("0" * MAX_DIGITS, "0"),
    ("G" * MAX_DIGITS, "G" * (MAX_DIGITS - 1) + "F"),
])

suite = Suite("HEPNUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("0", "0"), ("0", "1"), ("1", "0"), ("A", "G")]),
    document([("G", "A"), ("1", "01"), ("000", "0"), ("F", "G")]),
    document([("00", "0000"), ("0000G", "G"), ("00000", "00001")]),
])
suite.add("03_boundary", "max_digits", BOUNDARY)
suite.add_many("04_structured", [
    document([("0", "G"), ("G", "0"), ("1", "1"), ("0123456789ABCDEFG", "0123456789ABCDEFG")]),
    document([("GFEDCBA9876543210", "0123456789ABCDEFG"), ("AAAAAAAAAA", "AAAAAAAAAA")]),
    document([("AGAGAGAG", "GAGAGAGA"), ("000001", "0000001"), ("10", "0G")]),
])
suite.add_many("05_adversarial", [
    document([("1" + "0" * 50000, "1" + "0" * 49999 + "1")]),
    document([("G" * 50000, "G" * 49999 + "F")]),
    document([("0" * 50000 + "G", "F"), ("0" * 50000 + "F", "G")]),
    document([("G", "10"), ("10", "G"), ("0G", "F"), ("00F", "0G")]),
])


def random_block(rng, count):
    pairs = []
    for _ in range(count):
        length = rng.randint(1, 80)
        if rng.random() < 0.1:
            length = rng.randint(1000, 5000)
        first = random_text(rng, length)
        second = random_text(rng, rng.randint(1, 80))
        if rng.random() < 0.3:
            first = "0" * rng.randint(0, 5) + first
        if rng.random() < 0.3:
            second = "0" * rng.randint(0, 5) + second
        pairs.append((first, second))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    strings = ["0", "1", "G", "00", "01", "0G", "10", "11", "1G", "G0", "G1", "GG"]
    pairs = [(first, second) for first in strings for second in strings]
    for index in range(0, len(pairs), 24):
        yield f"g{index:03d}", document(pairs[index:index + 24])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 006F   B3B \n0000 0\n* *\n",
    "006F B3B\r\n0000 0\r\n* *\r\n",
])
suite.add_many("11_state", [
    document([("1", "2"), ("2", "1"), ("1", "2"), ("0A", "A"), ("A", "0A")]),
    document([("G", "0"), ("0", "G"), ("G", "0")]),
])
suite.add("12_numeric", "largest_values", document([
    ("G" * MAX_DIGITS, "G" * (MAX_DIGITS - 1) + "F"),
    ("0" * (MAX_DIGITS - 1) + "1", "0" * MAX_DIGITS),
]))
suite.add("13_long_run", "ten_max_cases", LONG_RUN)
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline", "006F B3B\n0000 0\n* *", raw=True)
suite.add_many("15_envelope", [
    "006F\tB3B\n0000\t0\n* *\n",
    "006F B3B \n0000 0 \n* * \n",
    "0" * 5000 + "6F 6F\n0000 0000\n* *\n",
])
suite.add("17_memory", "max_strings", MEMORY)
suite.skip("16_recursion", "no recursion: the comparison is one iterative scan of the digits")
suite.skip("18_precision", "no arithmetic: digits are compared lexicographically after stripping zeros")
suite.skip("19_collision", "no hashing or keyed lookup: nothing is ever inserted into a table")
suite.add("20_heuristic_trap", "raw_lexicographic", document([
    ("0G", "F"), ("00F", "0G"), ("G", "10"), ("0F", "G"), ("000G", "F0"),
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
