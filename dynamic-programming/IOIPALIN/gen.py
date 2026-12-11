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

SAMPLE = "5\nAb3bd\n"


def lps(length, text):
    reversed_text = text[::-1]
    previous = [0] * (length + 1)
    for first in range(1, length + 1):
        current = [0] * (length + 1)
        for second in range(1, length + 1):
            if text[first - 1] == reversed_text[second - 1]:
                current[second] = previous[second - 1] + 1
            else:
                current[second] = max(previous[second], current[second - 1])
        previous = current
    return previous[length]


def interval_lps(text):
    count = len(text)
    table = [[0] * count for _ in range(count)]
    for length in range(1, count + 1):
        for start in range(count - length + 1):
            end = start + length - 1
            if length == 1:
                table[start][end] = 1
            elif text[start] == text[end]:
                table[start][end] = (table[start + 1][end - 1] if length > 2 else 0) + 2
            else:
                table[start][end] = max(table[start + 1][end], table[start][end - 1])
    return table[0][count - 1]


def oracle(text):
    tokens = text.split()
    length = int(tokens[0])
    value = tokens[1]
    return f"{length - lps(length, value)}\n"


assert oracle(SAMPLE) == "2\n"

for trial in range(100):
    generator = random.Random(9400 + trial)
    text = ''.join(generator.choice('AB') for _ in range(generator.randint(1, 12)))
    assert lps(len(text), text) == interval_lps(text), text


def document(text):
    return f"{len(text)}\n{text}\n"


generator = random.Random(20261210)
MAX_TEXT = ''.join(generator.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789')
                   for _ in range(5000))
MAX_INPUT = document(MAX_TEXT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document('B' * 5000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IOIPALIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("A"),
    document("AB"),
    document("ABA"),
    document("ABC"),
    document("AABB"),
])
suite.add_many("03_boundary", [
    document("A" * 5000),
    document("AB" * 2500),
    document(MAX_TEXT[:-1]),
])
suite.add_many("04_structured", [
    document("ABC" * 100),
    document("".join(reversed("ABC" * 100))),
    document("".join(str(index % 10) for index in range(1000))),
])
suite.add_many("05_adversarial", [
    document("ABCDEFGHIJ"),
    document("JIHGFEDCBA"),
    document("A" * 2500 + "B" + "A" * 2500),
])


def random_block(generator, count):
    length = generator.randint(1, 200)
    return document(''.join(generator.choice('AB01') for _ in range(length)))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for length in range(1, 7):
        for characters in itertools.product('CD', repeat=length):
            cases.append(''.join(characters))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", document(text)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "length_5000", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_same", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n Ab3bd \n",
    "5\r\nAb3bd\r\n",
])
suite.add("12_numeric", "all_distinct",
          document("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"[:63] * 79 + "A"))
suite.add("13_long_run", "alternating", document("AB" * 2499 + "AA"))
suite.add("14_extreme", "half_mirrored", document("A" * 2499 + "BC" + "A" * 2499))
suite.add("15_envelope", "no_final_newline", "5\nAb3bd", raw=True)
suite.add("15_envelope", "tabs", "5\tAb3bd\n")
suite.skip("11_state", "one string per run with fresh arrays")
suite.skip("16_recursion", "the rolling row dynamic program is iterative")
suite.skip("17_memory", "two rows of five thousand integers")
suite.skip("18_precision", "palindromic lengths are exact integers")
suite.skip("19_collision", "characters are compared directly, never hashed")
suite.skip("20_heuristic_trap", "the longest palindromic subsequence is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
