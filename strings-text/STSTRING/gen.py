#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

ALPHABET = "ABCDEFGHIJ"
MAX_LENGTH = 6
MAX_LINES = 100000
SAMPLE = "A J\nAA BCD\nABC DEFG\n"

VALID = {}
pool = [""]
VALID[0] = pool
for length in range(1, MAX_LENGTH + 1):
    following = []
    for prefix in pool:
        for character in ALPHABET:
            if prefix and abs(ord(character) - ord(prefix[-1])) <= 1:
                continue
            following.append(prefix + character)
    following.sort()
    VALID[length] = following
    pool = following


def count_line(first, second):
    total = 0
    for length in range(len(first), len(second) + 1):
        strings = VALID[length]
        lower = length == len(first)
        upper = length == len(second)
        if lower and upper:
            total += max(0, bisect_left(strings, second) - bisect_right(strings, first))
        elif lower:
            total += len(strings) - bisect_right(strings, first)
        elif upper:
            total += bisect_left(strings, second)
        else:
            total += len(strings)
    return total


def oracle(text):
    tokens = text.split()
    answers = []
    for index in range(0, len(tokens) - 1, 2):
        answers.append(str(count_line(tokens[index], tokens[index + 1])))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "8\n129\n1770\n"


def naive_count(first, second):
    total = 0
    for length in range(len(first), len(second) + 1):
        for characters in itertools.product(ALPHABET, repeat=length):
            candidate = "".join(characters)
            if any(abs(ord(candidate[i]) - ord(candidate[i + 1])) <= 1
                   for i in range(length - 1)):
                continue
            if len(first) < length < len(second):
                inside = True
            elif length == len(first) == len(second):
                inside = first < candidate < second
            elif length == len(first):
                inside = candidate > first
            else:
                inside = candidate < second
            if inside:
                total += 1
    return total


for trial in range(120):
    generator = random.Random(7300 + trial)
    first_length = generator.randint(1, 4)
    second_length = generator.randint(first_length, 4)
    first = "".join(generator.choice(ALPHABET) for _ in range(first_length))
    second = "".join(generator.choice(ALPHABET) for _ in range(second_length))
    assert count_line(first, second) == naive_count(first, second), (first, second)


def document(lines):
    return "".join(f"{first} {second}\n" for first, second in lines)


MAX_INPUT_PAIRS = [
    ("AAAAAA", "JJJJJJ"),
    ("ABCDEF", "GHIJAB"),
    ("JJJJJJ", "JJJJJJ"),
    ("AJAJAJ", "JAJAJA"),
]
MAX_INPUT = document([MAX_INPUT_PAIRS[index % len(MAX_INPUT_PAIRS)]
                      for index in range(MAX_LINES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("A", "JJJJJJ")] * MAX_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 14 * MAX_LINES
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 7 * MAX_LINES

suite = Suite("STSTRING", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("A", "A")]),
    document([("A", "B")]),
    document([("B", "A")]),
    document([("J", "J")]),
])
suite.add_many("03_boundary", [
    document([("A", "JJJJJJ")]),
    document([("JJJJJJ", "JJJJJJ")]),
    document([("AAAAAA", "JJJJJJ")]),
    document([("J", "JJJJJJ")]),
])
suite.add_many("04_structured", [
    document([("AAAAAA", "AAAAAA")]),
    document([("AFAFAF", "FJFJFJ")]),
    document([("ABABAB", "ABABAB")]),
    document([("ACEGIJ", "JIGECA")]),
])
suite.add_many("05_adversarial", [
    document([("AJAJAJ", "JAJAJA")]),
    document([("AJJJJJ", "JJJJJJ")]),
    document([("A", "JJA")]),
])


def random_block(rng, count):
    lines = []
    for _ in range(count):
        first_length = rng.randint(1, MAX_LENGTH)
        second_length = rng.randint(first_length, MAX_LENGTH)
        first = "".join(rng.choice(ALPHABET) for _ in range(first_length))
        second = "".join(rng.choice(ALPHABET) for _ in range(second_length))
        lines.append((first, second))
    return document(lines)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    strings = ["".join(characters) for length in (1, 2)
               for characters in itertools.product("ABC", repeat=length)]
    pairs = [(first, second) for first in strings for second in strings
             if len(first) <= len(second)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  A   J  \n\n AA  BCD\n",
    "A\tJ\r\nAA\tBCD\r\n",
])
suite.add_many("11_state", [
    document([("A", "J"), ("A", "J"), ("A", "J")]),
    document([("AA", "BCD"), ("ABC", "DEFG"), ("AA", "BCD")]),
])
suite.add("12_numeric", "extreme_answers",
          document([("J", "J"), ("A", "JJJJJJ"), ("AAAAAA", "JJJJJJ"), ("A", "JJJJJJ")]))
suite.add("13_long_run", "repeated_pair", document([("ACEGI", "BDFHJ")] * 10000))
EXTREME_PAIRS = [
    ("JJJJJJ", "JJJJJJ"),
    ("AJAJAJ", "JAJAJA"),
    ("AAAAAA", "JJJJJJ"),
    ("ABCDEF", "GHIJAB"),
]
EXTREME = document([EXTREME_PAIRS[index % len(EXTREME_PAIRS)]
                    for index in range(MAX_LINES)])
suite.add("14_extreme", "combined_maxima", EXTREME, expected=oracle(EXTREME))
suite.add("15_envelope", "no_final_newline", "A J", raw=True)
suite.add("15_envelope", "crlf", "AA BCD\r\nABC DEFG\r\n")
suite.add("17_memory", "max_allocation", document([("JJJJJJ", "JJJJJJ")] * MAX_LINES))
suite.add("18_precision", "exact_boundaries",
          document([("AJJJJJ", "JJJJJA"), ("JAJAJA", "AJAJAJ"), ("AAAAA", "JJJJJ")]))
suite.add_many("20_heuristic_trap", [
    document([("AA", "AA")]),
    document([("AC", "AC")]),
    document([("J", "AA")]),
    document([("AB", "JJJJJJ")]),
    document([("AC", "JJJJJJ")]),
    document([("ACACAC", "ACACAC")]),
])
suite.skip("16_recursion", "the counting DP is iterative over at most six string positions")
suite.skip("19_collision", "no keys or hashes are stored, only a ten-entry integer table")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
