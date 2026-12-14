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

SAMPLE = "3\n1\n2\n3\n"

SEGMENT_MASKS = {
    0: 0b0111111,
    1: 0b0000110,
    2: 0b1011011,
    3: 0b1001111,
    4: 0b1100110,
    5: 0b1101101,
    6: 0b1111101,
    7: 0b0000111,
    8: 0b1111111,
    9: 0b1101111,
}


def segments(digit):
    mask = SEGMENT_MASKS[digit]
    return "".join(letter for bit, letter in enumerate("abcdefg")
                   if (mask >> bit) & 1)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    position = 1
    lines = []
    for case_index in range(1, case_count + 1):
        digit = int(tokens[position])
        position += 1
        lines.append(f"Case {case_index}: {segments(digit)}")
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "Case 1: bc\nCase 2: abdeg\nCase 3: abcdg\n"
assert segments(6) == "acdefg"
assert segments(9) == "abcdfg"
assert segments(0) == "abcdef"


def document(digits):
    return f"{len(digits)}\n" + "".join(f"{digit}\n" for digit in digits)


MAX_INPUT = document([index % 10 for index in range(1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([8] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PKPLOL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    document([0]),
    document([1]),
    document([8]),
])
suite.add_many("03_boundary", [
    document([0] * 1000),
    document([9] * 1000),
    document([0, 9]),
    document([5]),
])
suite.add_many("04_structured", [
    document(list(range(10))),
    document(list(range(9, -1, -1))),
    document([8] * 10),
    document([index % 2 for index in range(20)]),
    document([index % 3 for index in range(30)]),
])
suite.add_many("05_adversarial", [
    document([8] * 100),
    document([6, 9] * 50),
    document([9, 6] * 50),
    document([8, 0] * 25),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 9) for _ in range(rng.randint(2, count * 5))]),
    seeds=32, per_seed=200)


def exhaustive_blocks():
    pairs = [[a, b] for a in range(10) for b in range(10)]
    for index in range(0, len(pairs), 10):
        block = pairs[index:index + 10]
        yield f"pairs{index:03d}", document([digit for pair in block for digit in pair])
    triples = [[a, b, c] for a in range(3) for b in range(3) for c in range(3)]
    for index in range(0, len(triples), 9):
        block = triples[index:index + 9]
        yield f"triples{index:03d}", document([digit for triple in block for digit in triple])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_eights", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 3 \n",
    "3\r\n1\r\n2\r\n3\r\n",
    "3\n\n1\n\n2\n\n3\n\n",
    "3\t1\t2\t3\n",
])
suite.add_many("11_state", [
    document([8, 8, 8, 8]),
    document([0, 9, 0, 9, 0, 9]),
    document([1, 2, 3, 4, 5, 6, 7, 8, 9, 0] * 3),
])
suite.add_many("12_numeric", [
    document([6] * 1000),
    document([9, 8] * 500),
    document([8, 9] * 499 + [8]),
])
suite.add_many("13_long_run", [
    document([7] * 1000),
    document([index % 10 for index in range(1, 1001)]),
])
suite.add_many("14_extreme", [
    document([8] * 999 + [9]),
    document([8, 9, 0, 1, 2, 3, 4, 5, 6, 7] * 100),
])
suite.add("15_envelope", "no_final_newline", "1\n3\n5", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n 1 \n 2 ", raw=True)
suite.add("15_envelope", "leading_zero", "2\n01\n2\n")
suite.add("15_envelope", "tabs_no_newline", "3\n1\t2\t3", raw=True)
suite.add("15_envelope", "spaced_digit", "1\n 8\n")
suite.skip("16_recursion", "the program has no recursion; it looks one digit up in a fixed table")
suite.skip("17_memory", "only a ten-entry segment table and one output line are stored")
suite.skip("18_precision", "all arithmetic is small integers, with no floating point anywhere")
suite.skip("19_collision", "no hash container or keyed lookup is used; digits index a fixed table")
suite.skip("20_heuristic_trap", "the segment table is exact, with no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
