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

FONT = {
    "0": [" _ ", "| |", "|_|"],
    "1": ["   ", "  |", "  |"],
    "2": [" _ ", " _|", "|_ "],
    "3": [" _ ", " _|", " _|"],
    "4": ["   ", "|_|", "  |"],
    "5": [" _ ", "|_ ", " _|"],
    "6": [" _ ", "|_ ", "|_|"],
    "7": [" _ ", "  |", "  |"],
    "8": [" _ ", "|_|", "|_|"],
    "9": [" _ ", "|_|", " _|"],
}
ALT9 = [" _ ", "|_|", "  |"]
FONT_ALT = dict(FONT)
FONT_ALT["9"] = ALT9

GLYPH = {tuple(glyph): digit for digit, glyph in FONT.items()}
GLYPH[tuple(ALT9)] = "9"

SAMPLE = (
    " _  _  _  _  _  _ \n"
    " _| _| _|| ||_||_ \n"
    "|_  _||_ |_|  | _|\n"
    "    _     _     _ \n"
    "  ||_ |_||_   || |\n"
    "  ||_|  ||_|  ||_|\n"
    " _  _  _  _     _ \n"
    "  ||_||_||_   ||_|\n"
    "  |  |  | _|  ||_|\n"
)


def render(number, font=FONT, trim=False, eol="\n"):
    rows = ["", "", ""]
    for ch in number:
        glyph = font[ch]
        for r in range(3):
            rows[r] += glyph[r]
    if trim:
        rows = [row.rstrip() for row in rows]
    return "".join(row + eol for row in rows)


def document(numbers, **options):
    return "".join(render(number, **options) for number in numbers)


def oracle(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    assert len(lines) % 3 == 0, len(lines)
    numbers = []
    for start in range(0, len(lines), 3):
        group = [line.rstrip("\r") for line in lines[start:start + 3]]
        width = max(len(line) for line in group)
        width = (width + 2) // 3 * 3
        padded = [line.ljust(width) for line in group]
        digits = []
        for base in range(0, width, 3):
            cell = tuple(padded[r][base:base + 3] for r in range(3))
            digits.append(GLYPH[cell])
        numbers.append("".join(digits))
    return "\n".join(numbers) + "\n"


assert oracle(SAMPLE) == "232095\n164610\n799518\n"

generator = random.Random(20261214)


def random_number(length):
    return "".join(generator.choice("0123456789") for _ in range(length))


MAX_INPUT = document([random_number(1000) for _ in range(300)], font=FONT_ALT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([random_number(300000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DIGNUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["00"]),
    document(["11"]),
    document(["88"]),
    document(["99"]),
    document(["99"], font=FONT_ALT),
])
suite.add_many("03_boundary", [
    document(["0" * 50]),
    document(["9" * 50]),
    document(["1" * 50]),
    document(["0" + "1" * 49]),
])
suite.add_many("04_structured", [
    document(["0123456789"]),
    document(["9876543210"]),
    document(["11223344556677889900"]),
    document(["123454321"]),
    document(["5" * 30]),
])
suite.add_many("05_adversarial", [
    document(["1"], trim=True),
    document(["11"], trim=True),
    document(["51"], trim=True),
    document(["41"], trim=True),
    document(["94"], trim=True),
    document(["49"], trim=True),
    document(["444999"], trim=True),
    document(["999444"], trim=True),
])


def random_document(rng, count):
    numbers = []
    for _ in range(count):
        length = rng.randint(1, 8)
        numbers.append("".join(rng.choice("0123456789") for _ in range(length)))
    options = {}
    if rng.random() < 0.5:
        options["font"] = FONT_ALT
    if rng.random() < 0.4:
        options["trim"] = True
    return document(numbers, **options)


suite.random_cases(lambda rng, count: random_document(rng, count),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    for index, digit in enumerate("0123456789"):
        yield f"single_{index}", document([digit])
    pairs = [a + b for a in "0123456789" for b in "0123456789"]
    for start in range(0, len(pairs), 10):
        yield f"pair_{start:03d}", document(pairs[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_thousand_digit_numbers", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "one_huge_number", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    document(["123"], eol="\r\n"),
    document(["456"], trim=True, eol="\r\n"),
    document(["789"], font=FONT_ALT, eol="\r\n"),
    document(["2024"], trim=True),
])
suite.add_many("11_state", [
    document(["111", "111"]),
    document(["123", "123"]),
    document(["9", "4", "9", "4"], font=FONT_ALT),
    document(["181", "818"]),
])
suite.add_many("12_numeric", [
    document(["000000123"]),
    document(["9876543210" * 3]),
    document(["9" * 100]),
])
suite.add("13_long_run", "fifty_thousand_digits", document([random_number(50000)]))
suite.add("14_extreme", "combined_maxima",
          document([random_number(2000) for _ in range(100)],
                   font=FONT_ALT, trim=True))
envelope = document(["9876543210" * 5])
suite.add("15_envelope", "no_final_newline", envelope[:-1], raw=True)
suite.add("15_envelope", "crlf_trailing_spaces", document(["31415"], eol="\r\n"))
suite.add("15_envelope", "crlf_trimmed", document(["2718"], trim=True, eol="\r\n"))
suite.add("17_memory", "one_wide_number", document([random_number(150000)]))
suite.add_many("20_heuristic_trap", [
    document(["94"]),
    document(["49"]),
    document(["999444"], font=FONT_ALT),
    document(["444999"]),
    document(["1" * 20]),
])
suite.skip("16_recursion",
           "the input is a flat stream of three-line patterns with no recursive structure")
suite.skip("18_precision",
           "the task only transcribes LED glyphs to digits and does no arithmetic")
suite.skip("19_collision",
           "recognition uses fixed glyph shapes, so there are no hash keys to collide")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
