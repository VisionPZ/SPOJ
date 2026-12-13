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

SAMPLE = "aabbbbbccccc\naaaabbbbbbbbbbbbbbbccccc\n"


def encode_line(line):
    pieces = []
    index = 0
    while index < len(line):
        end = index
        while end < len(line) and line[end] == line[index]:
            end += 1
        count = end - index
        encoded = f"{count}!{line[index]}"
        pieces.append(encoded if len(encoded) < count else line[index] * count)
        index = end
    return "".join(pieces)


def encode_line_alt(line):
    pieces = []
    for char, group in groupby(line):
        count = sum(1 for _ in group)
        encoded = f"{count}!{char}"
        pieces.append(encoded if len(encoded) < count else char * count)
    return "".join(pieces)


for trial in range(300):
    rng = random.Random(9100 + trial)
    line = "".join(rng.choice("aab!12\t ") for _ in range(rng.randint(0, 40)))
    assert encode_line(line) == encode_line_alt(line), line


def oracle(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    result = []
    for line in lines:
        if line.endswith("\r"):
            line = line[:-1]
        result.append(encode_line(line) + "\n")
    return "".join(result)


assert oracle(SAMPLE) == "aa5!b5!c\n4!a15!b5!c\n"


def document(lines):
    return "\n".join(lines) + "\n"


generator = random.Random(20261213)
MAX_LINE = 100000
MAX_LINES = 5

max_input_lines = []
for _ in range(MAX_LINES):
    line = []
    while len(line) < MAX_LINE:
        char = generator.choice("abc")
        run = generator.randint(1, 12)
        line.extend([char] * min(run, MAX_LINE - len(line)))
    max_input_lines.append("".join(line))
MAX_INPUT = document(max_input_lines)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

max_output_lines = ["ab" * (MAX_LINE // 2)] * MAX_LINES
MAX_OUTPUT = document(max_output_lines)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "a\n",
    "aa\n",
    "aaa\n",
    "aaaa\n",
    "aaaaa\n",
    "\n",
])
suite.add_many("03_boundary", [
    document(["x" * 3]),
    document(["x" * 4]),
    document(["x" * 9]),
    document(["x" * 10]),
    document(["x" * 99]),
])
suite.add_many("04_structured", [
    document(["".join(chr(ord("a") + i) * (i + 1) for i in range(26))]),
    document(["z" * 50 + "y" * 40 + "x" * 30]),
    document(["ab" * 500]),
    document(["aabbccddeeff" * 100]),
])
suite.add_many("05_adversarial", [
    document(["ab" * 50000]),
    document(["a" * 100000]),
    document(["aaaab" * 20000]),
])

suite.random_cases(lambda rng, count: document(
    ["".join(rng.choice("abc!1 ") for _ in range(rng.randint(0, 200)))
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    words = []
    for length in range(1, 9):
        words.extend("".join(chars) for chars in itertools.product("ab", repeat=length))
    for length in range(1, 5):
        words.extend("".join(chars) for chars in itertools.product("ab!", repeat=length))
    for start in range(0, len(words), 80):
        yield f"g{start:04d}", document(words[start:start + 80])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "aaa\r\nbbb\r\n",
    "  aa\n  bb\n",
    "a\tb\tc\n",
    "x\ny",
])
suite.add_many("11_state", [
    "aaa\nbbb\naaa\nbbb\n",
    "aaaa\nbbbb\naaaa\n",
])
suite.add_many("12_numeric", [
    document(["q" * count]) for count in
    (9, 10, 99, 100, 999, 1000, 9999, 10000, 99999, 100000)
])
suite.add_many("13_long_run", [
    document(["r" * 100000]),
    document(["s" * 50000 + "t" * 50000]),
])
suite.add("14_extreme", "combined_maxima",
          document(["m" * 100000, "n" * 99999 + "o"]))
suite.add("15_envelope", "no_final_newline", "abc\nxyz", raw=True)
suite.add("15_envelope", "crlf", "aa\r\nbb\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "aa  \nbb  \n", raw=True)
suite.add("20_heuristic_trap", "compression_thresholds",
          document(["aaaabbbccd", "eeeeeffff"]))
suite.skip("16_recursion", "the encoding is one left-to-right scan with no recursion")
suite.skip("17_memory", "one line of at most 100000 characters is the whole state")
suite.skip("18_precision", "run counts are exact integers below 100001 with no rounding")
suite.skip("19_collision", "no hashing, sorting or keyed lookup is used anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
