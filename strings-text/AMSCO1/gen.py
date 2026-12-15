#!/usr/bin/env python3
import itertools
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

ALPHABET = string.ascii_uppercase
SAMPLE = "41325 INCOMPLETECOLUMNARWITHALTERNATINGSINGLELETTERSANDDIGRAPHS\n"
SAMPLE_OUTPUT = "CECRTEGLENPHPLUTNANTEIOMOWIRSITDDSINTNALINESAALEMHATGLRGR"


def encrypt(key, plain):
    column_count = len(key)
    columns = [[] for _ in range(column_count)]
    position = 0
    row_start = 0
    while position < len(plain):
        for column in range(column_count):
            if position >= len(plain):
                break
            take = 2 if (column + row_start) % 2 == 0 else 1
            take = min(take, len(plain) - position)
            columns[column].append(plain[position:position + take])
            position += take
        if column_count % 2 == 1:
            row_start = 1 - row_start
    result = []
    for digit in range(1, column_count + 1):
        for column in range(column_count):
            if int(key[column]) == digit:
                result.append("".join(columns[column]))
                break
    return "".join(result)


def oracle(text):
    tokens = text.split()
    answers = []
    for index in range(0, len(tokens), 2):
        answers.append(encrypt(tokens[index], tokens[index + 1]))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT + "\n"
assert encrypt("12", "ABCDEFGHIJKLMN") == "ABDEGHJKMNCFIL"
assert encrypt("1", "ABC") == "ABC"
assert encrypt("21", "ABCDE") == "CABDE"


def document(pairs):
    return "".join(f"{key} {plain}\n" for key, plain in pairs)


def cycle(length, offset=0):
    return "".join(ALPHABET[(offset + index) % 26] for index in range(length))


def random_key(rng, size):
    digits = list(range(1, size + 1))
    rng.shuffle(digits)
    return "".join(str(digit) for digit in digits)


def random_plain(rng, length):
    return "".join(rng.choice(ALPHABET) for _ in range(length))


generator = random.Random(20261215)
MAX_INPUT = document([(random_key(generator, 9), random_plain(generator, 250)) for _ in range(999)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("1", random_plain(generator, 250)) for _ in range(999)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_INPUT = document([("123456789", "A" * 250) for _ in range(999)])
LONG_EXPECTED = oracle(LONG_INPUT)
EXTREME_INPUT = document([(random_key(generator, 9), cycle(250, index)) for index in range(999)])
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

suite = Suite("AMSCO1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 A\n",
    "1 AB\n",
    "2 AB\n",
    "12 A\n",
    "21 ABC\n",
])
suite.add_many("03_boundary", [
    document([("123456789", "A")]),
    document([("123456789", cycle(250, 1))]),
    document([("1", cycle(250, 2))]),
    document([("1", "XY")]),
    document([("987654321", cycle(249, 3))]),
])
suite.add_many("04_structured", [
    document([("123456789", cycle(250, 0))]),
    document([("987654321", cycle(250, 13))]),
    document([("123456789", "Q" * 250)]),
    document([("987654321", "R" * 250)]),
    document([("246813579", cycle(100, 3))]),
])
suite.add_many("05_adversarial", [
    document([("213", cycle(9, 0))]),
    document([("918273645", "AB")]),
    document([("918273645", "ABC")]),
    document([("21", cycle(5, 4))]),
    document([("81472536", cycle(17, 5))]),
])


def random_document(rng, count):
    pairs = []
    for _ in range(count):
        size = rng.randint(1, 9)
        length = rng.randint(1, 250)
        pairs.append((random_key(rng, size), random_plain(rng, length)))
    return document(pairs)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = []
    for key in ("".join(perm) for perm in itertools.permutations("123")):
        for length in range(1, 8):
            pairs.append((key, ALPHABET[:length]))
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_lines_and_width", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_long_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1   A \n\n 12  ABC \n",
    "  21 \t AB \n",
])
suite.add_many("11_state", [
    document([("21", "ABCDEFGH"), ("12", "ABCDEFGH")]),
    document([("123", "ABCDEFGHI"), ("321", "ABCDEFGHI"), ("123", "ABCDEFGHI")]),
])
suite.add("12_numeric", "largest_key", document([("987654321", "Y" * 250)]))
suite.add("13_long_run", "max_lines", LONG_INPUT, expected=LONG_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1 ABC", raw=True)
suite.add("15_envelope", "tab_separator", "1\tQRS\n")
suite.add("15_envelope", "crlf_lines", "21 ABC\r\n")
suite.add("15_envelope", "trailing_spaces", "1 XYZ   \n")
suite.skip("16_recursion", "each line fills at most 250 letters with a flat loop, so there is no recursion")
suite.skip("17_memory", "one line holds at most 250 letters across 9 columns, far below the memory limit")
suite.skip("18_precision", "the only arithmetic is column indices, so no rounding or overflow exists")
suite.skip("19_collision", "columns are addressed by position and key digit, with no hashing")
suite.skip("20_heuristic_trap", "the column order is the exact key permutation, so no heuristic is used")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
