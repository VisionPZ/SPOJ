#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SYMBOLS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


VALUES = {symbol: index for index, symbol in enumerate(SYMBOLS)}


def symbol_value(symbol):
    return VALUES[symbol.upper()]


def render_digit(value):
    return SYMBOLS[value]


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        numeral = tokens[cursor]
        cursor += 1
        source_base = int(tokens[cursor])
        cursor += 1
        target_base = int(tokens[cursor])
        cursor += 1
        fraction_digits = int(tokens[cursor])
        cursor += 1
        if ',' in numeral:
            integer_text, fraction_text = numeral.split(',', 1)
        else:
            integer_text, fraction_text = numeral, ""
        integer_value = 0
        for symbol in integer_text:
            integer_value = integer_value * source_base + symbol_value(symbol)
        scaled = 0
        for symbol in fraction_text:
            scaled = scaled * source_base + symbol_value(symbol)
        denominator = source_base ** len(fraction_text)

        if integer_value == 0:
            integer_text_out = "0"
        else:
            pieces = []
            while integer_value > 0:
                pieces.append(render_digit(integer_value % target_base))
                integer_value //= target_base
            integer_text_out = "".join(reversed(pieces))

        fraction_out = []
        for _ in range(fraction_digits):
            scaled *= target_base
            digit = scaled // denominator
            fraction_out.append(render_digit(digit))
            scaled %= denominator
        answers.append(integer_text_out + "," + "".join(fraction_out))
    return "\n".join(answers) + "\n"


def write(name, cases):
    lines = [str(len(cases))]
    for numeral, source_base, target_base, fraction_digits in cases:
        lines.append(f"{numeral} {source_base} {target_base} {fraction_digits}")
    input_text = "\n".join(lines) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


SAMPLE_INPUT = (
    "10\n"
    "500,1 6 31 3\n"
    "3866,DJ 22 27 1\n"
    "EH75,L3 24 4 3\n"
    "A73C,10B 13 27 2\n"
    "6C6J,E483 22 6 2\n"
    "JA,L 30 5 4\n"
    "6,5A 20 31 2\n"
    "1,C5 14 7 1\n"
    "HD,6K 26 9 2\n"
    "1001,011 2 10 3\n"
)
SAMPLE_OUTPUT = (
    "5P,555\n1M8H,H\n301223231,320\n14MB,25\n1255211,35\n"
    "4310,3222\n6,8G\n1,6\n555,23\n9,375\n"
)
assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("2\n10,0 2 10 3\nFF,A 16 10 2\n") == "2,000\n255,62\n"
assert oracle("1\nZ,Z 36 36 4\n") == "Z,Z000\n"
assert oracle("1\n0,0 2 36 0\n") == "0,\n"


def build():
    write("2_edges", [
        ("0,0", 2, 36, 0), ("1,0", 10, 2, 0), ("Z,0", 36, 2, 0),
        ("0,1", 2, 10, 3), ("1,1", 2, 10, 3), ("1,Z", 36, 2, 2),
        ("1001,011", 2, 10, 3), ("A,A", 11, 11, 5), ("ZZZ,", 36, 2, 0),
    ])
    long_binary = "1" + "0" * 999
    long_base36 = "Z" * 1000
    write("3_wide", [
        (long_base36 + ",0", 36, 2, 1000),
        (long_binary + ",1", 2, 36, 1000),
        ("A" * 500 + "," + "B" * 500, 12, 31, 1000),
    ])
    rng = random.Random(20260115)
    random_cases = []
    for _ in range(60):
        source_base = rng.randint(2, 36)
        target_base = rng.randint(2, 36)
        length = rng.randint(1, 80)
        numeral = "".join(rng.choice(SYMBOLS[:source_base]) for _ in range(length))
        fraction = "".join(rng.choice(SYMBOLS[:source_base]) for _ in range(rng.randint(0, 40)))
        random_cases.append((numeral + "," + fraction, source_base, target_base,
                             rng.randint(0, 40)))
    write("4_random", random_cases)
    io_cases = []
    for index in range(1000):
        source_base = 2 if index % 4 == 0 else (36 if index % 4 == 1 else 16)
        target_base = 36 if index % 3 == 0 else (2 if index % 3 == 1 else 10)
        numeral = "".join(rng.choice(SYMBOLS[:source_base]) for _ in range(1000))
        fraction = "".join(rng.choice(SYMBOLS[:source_base]) for _ in range(1000))
        io_cases.append((numeral + "," + fraction, source_base, target_base, 1000))
    write("5_io", io_cases)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)
build()
