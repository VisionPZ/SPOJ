#!/usr/bin/env python3
import itertools
import random
import sys
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "AAAAAABCCCC\n12344\n"


def encode_line(line):
    pieces = []
    literal = []

    def flush():
        if not literal:
            return
        pieces.append("1")
        for char in literal:
            if char == "1":
                pieces.append("1")
            pieces.append(char)
        pieces.append("1")
        literal.clear()

    index = 0
    while index < len(line):
        end = index
        while end < len(line) and line[end] == line[index]:
            end += 1
        count = end - index
        char = line[index]
        if count == 1:
            literal.append(char)
        else:
            flush()
            while count > 9:
                pieces.append("9" + char)
                count -= 9
            if count >= 2:
                pieces.append(str(count) + char)
            else:
                literal.append(char)
        index = end
    flush()
    return "".join(pieces)


def chunk_reference(line):
    chunks = []
    for char, group in groupby(line):
        count = sum(1 for _ in group)
        while count > 9:
            chunks.append((9, char))
            count -= 9
        chunks.append((count, char))
    pieces = []
    index = 0
    while index < len(chunks):
        count, char = chunks[index]
        if count == 1:
            literal = []
            while index < len(chunks) and chunks[index][0] == 1:
                literal.append(chunks[index][1])
                index += 1
            pieces.append("1")
            for value in literal:
                if value == "1":
                    pieces.append("1")
                pieces.append(value)
            pieces.append("1")
        else:
            pieces.append(f"{count}{char}")
            index += 1
    return "".join(pieces)


def decode(text):
    result = []
    index = 0
    while index < len(text):
        digit = text[index]
        index += 1
        if digit == "1":
            while True:
                char = text[index]
                index += 1
                if char == "1":
                    if index < len(text) and text[index] == "1":
                        result.append("1")
                        index += 1
                    else:
                        break
                else:
                    result.append(char)
        else:
            result.append(text[index] * int(digit))
            index += 1
    return "".join(result)


for trial in range(500):
    generator = random.Random(3400 + trial)
    line = "".join(generator.choice("ab1 9Z!") for _ in range(generator.randint(0, 40)))
    assert encode_line(line) == chunk_reference(line), line
    assert decode(encode_line(line)) == line, line


def oracle(text):
    lines = text.split("\n")
    terminated = text == "" or text.endswith("\n")
    if terminated and lines and lines[-1] == "":
        lines.pop()
    result = []
    for position, line in enumerate(lines):
        result.append(encode_line(line))
        if terminated or position + 1 < len(lines):
            result.append("\n")
    return "".join(result)


assert oracle(SAMPLE) == "6A1B14C\n11123124\n"


def document(lines):
    return "\n".join(lines) + "\n"


MAX_LINE = 1000000


def max_input_document():
    generator = random.Random(20261213)
    parts = []
    total = 0
    while total < MAX_LINE:
        char = generator.choice("aZ09 !1")
        run = min(generator.randint(1, 25), MAX_LINE - total)
        parts.append(char * run)
        total += run
    return document([
        "".join(parts),
        "a" * MAX_LINE,
        "1a" * (MAX_LINE // 2),
    ])


MAX_INPUT = max_input_document()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["1a" * (MAX_LINE // 2), "1b" * (MAX_LINE // 2)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ENCONDIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "a\n",
    "aa\n",
    "ab\n",
    "1\n",
    "11\n",
    "111\n",
    "\n",
    "",
])
suite.add_many("03_boundary", [
    document(["a" * 8]),
    document(["a" * 9]),
    document(["a" * 10]),
    document(["a" * 11]),
    document(["a" * 18]),
    document(["a" * 19]),
    document(["a" * 20]),
    document(["1" * 9]),
    document(["1" * 10]),
    document(["1" * 11]),
    document(["a" * 9 + "b"]),
    document(["a" * 10 + "b"]),
    document(["a" * 10 + "bc"]),
])
suite.add_many("04_structured", [
    document(["z" * 1000]),
    document(["".join(chr(ord("a") + index) * (index + 1) for index in range(26))]),
    document(["ab" * 1000]),
    document(["aabbccddeeff" * 100]),
    document(["0123456789" * 100]),
    document([" " * 1000]),
    document(["a" * 500 + "b" * 400 + "c" * 300]),
])
suite.add_many("05_adversarial", [
    document(["a" * 10 + "b" * 10 + "c" * 10]),
    document(["a" * 10 + "bcdefghij"]),
    document(["a" * 10 + "1"]),
    document(["1" * 10 + "a" * 10]),
    document(["1" * 19 + "x"]),
    document(["a" * 19 + "b" * 19]),
    document(["a" * 91 + "1" * 91]),
])

suite.random_cases(lambda generator, count: document(
    ["".join(generator.choice("aA1 9z!.,") for _ in range(generator.randint(0, 2000)))
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    words = []
    for length in range(1, 6):
        words.extend("".join(chars) for chars in itertools.product("ab1", repeat=length))
    for length in range(1, 9):
        words.extend("".join(chars) for chars in itertools.product("a1", repeat=length))
    for length in range(1, 5):
        words.extend("".join(chars) for chars in itertools.product("a1 ", repeat=length))
    for start in range(0, len(words), 60):
        yield f"g{start:05d}", document(words[start:start + 60])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "escaped_ones", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "   \n",
    "\t\t\t\n",
    "a b c\n1 2 3\n",
    "Hello, World! (yes)\n",
    "a\r\nb\r\n",
    document(["", "a", ""]),
])
suite.add_many("11_state", [
    document(["AAAA", "BBBB", "AAAA", "BBBB"]),
    document(["1", "11", "111", "1111"]),
    document(["a" * 10, "a" * 10]),
])
suite.add_many("12_numeric", [
    document([char * length]) for char, length in
    [("a", 90), ("a", 91), ("a", 99), ("a", 100), ("a", 101),
     ("b", 999), ("b", 1000), ("b", 1001), ("c", 9999), ("c", 10000),
     ("d", 99999), ("d", 100000)]
])
suite.add_many("13_long_run", [
    document(["r" * MAX_LINE]),
    document(["s" * 500000 + "t" * 500000]),
    document(["u" * 999999 + "v"]),
])
suite.add("14_extreme", "combined_maxima",
          document(["1a" * 250000, "x" * 500000, "1" * 250000]))
suite.add("15_envelope", "no_final_newline", "abc\nxyz", raw=True)
suite.add("15_envelope", "tabs", "a\tb\tc\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "aa  \nbb  \n", raw=True)
suite.add("15_envelope", "crlf", "\r\naa\r\n", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n\n", raw=True)
suite.add("20_heuristic_trap", "leftover_merges_with_singletons",
          document(["a" * 10 + "bcdef"]))
suite.add("20_heuristic_trap", "leftover_before_run", document(["a" * 10 + "b" * 3]))
suite.skip("16_recursion", "the encoder is one left-to-right scan per line with no recursion")
suite.skip("17_memory", "one line and its encoded output are the only buffers, both linear")
suite.skip("18_precision", "run lengths are exact small integers with no arithmetic beyond nine")
suite.skip("19_collision", "no hashing, sorting or keyed lookup is used anywhere in the encoder")

report = suite.write()
assert report["max_input_bytes"] == len(MAX_INPUT.encode("ascii"))
assert report["max_output_bytes"] == len(MAX_OUTPUT_EXPECTED.encode("ascii"))
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
