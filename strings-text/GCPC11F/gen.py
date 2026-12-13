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

SAMPLE = (
    "4\n"
    "RD TQIJW GWTYMJWX INFWD JSYWNJX ZXJ F XNRUQJ JSHWDUYNTS YJHMSNVZJ\n"
    "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG\n"
    "XVIDRE TFCCVXZRKV GIFXIRDDZEX TFEKVJK UVTIPGKZFE\n"
    "XVIDRE TFCCVXZRKV GIFXIRDDZEX TFEKVJK\n"
)
SAMPLE_OUTPUT = (
    "5 MY OLDER BROTHERS DIARY ENTRIES USE A SIMPLE ENCRYPTION TECHNIQUE\n"
    "10 JXU GKYSA RHEMD VEN ZKCFI ELUH JXU BQPO TEW\n"
    "17 GERMAN COLLEGIATE PROGRAMMING CONTEST DECRYPTION\n"
    "NOT POSSIBLE\n"
)


def counts_of(line):
    counts = [0] * 26
    for symbol in line:
        if "A" <= symbol <= "Z":
            counts[ord(symbol) - ord("A")] += 1
    return counts


def answer(line):
    counts = counts_of(line)
    best = max(counts)
    winners = [letter for letter in range(26) if counts[letter] == best]
    if len(winners) != 1:
        return "NOT POSSIBLE"
    shift = (winners[0] - (ord("E") - ord("A"))) % 26
    decrypted = "".join(
        chr((ord(symbol) - ord("A") - shift) % 26 + ord("A"))
        if "A" <= symbol <= "Z" else symbol
        for symbol in line)
    return f"{shift} {decrypted}"


def brute_shift(line):
    counts = counts_of(line)
    best = max(counts)
    top = {letter for letter in range(26) if counts[letter] == best}
    valid = [shift for shift in range(26) if top == {(ord("E") - ord("A") + shift) % 26}]
    return valid[0] if len(valid) == 1 else None


def encrypt(text, shift):
    return "".join(
        chr((ord(symbol) - ord("A") + shift) % 26 + ord("A"))
        if "A" <= symbol <= "Z" else symbol
        for symbol in text)


for trial in range(300):
    generator = random.Random(9000 + trial)
    line = "".join(generator.choice("ABCEZ O") for _ in range(generator.randint(0, 30)))
    shift = brute_shift(line)
    result = answer(line)
    if shift is None:
        assert result == "NOT POSSIBLE", (line, result)
    else:
        assert result.startswith(f"{shift} "), (line, result)
        assert encrypt(result.split(" ", 1)[1], shift) == line, line


def split_lines(text):
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()
    return [part[:-1] if part.endswith("\r") else part for part in parts]


def oracle(text):
    parts = split_lines(text)
    case_count = int(parts[0].strip())
    answers = [answer(line) for line in parts[1:1 + case_count]]
    return "\n".join(answers) + ("\n" if answers else "")


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(lines):
    return f"{len(lines)}\n" + "".join(line + "\n" for line in lines)


generator = random.Random(20261213)
MAX_INPUT = document([
    "".join(" " if generator.random() < 0.15 else generator.choice(string.ascii_uppercase)
            for _ in range(1000))
    for _ in range(100)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([
    "O" * (400 + index) + "A" * ((1000 - 400 - index) // 2)
    + "B" * (1000 - 400 - index - (1000 - 400 - index) // 2)
    for index in range(100)
])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GCPC11F", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["A"]),
    document(["E"]),
    document(["Z"]),
    document(["AB"]),
    document(["A B"]),
    document([""]),
    document([" "]),
    document(["AAAB"]),
])
suite.add_many("03_boundary", [
    document(["A" * 1000]),
    document(["E" * 1000]),
    document(["E" * 999]),
    document(["Z" * 1000]),
    document(["A" * 999 + "B"]),
    document(["A" + "B" * 999]),
    document([" " * 1000]),
    document(["E"] * 100),
])
suite.add_many("04_structured", [
    document([string.ascii_uppercase]),
    document([string.ascii_uppercase[::-1]]),
    document(["E" * 500]),
    document(["AABBCCDDEE"]),
    document(["ABABABAB"]),
    document(["EEEEABCD"]),
    document(["AAAAEBCD"]),
    document(["".join(chr(65 + index) * index for index in range(26))]),
])
suite.add_many("05_adversarial", [
    document(["AAAAB"]),
    document(["AAAABB"]),
    document(["AAAABBB"]),
    document(["A" * 500 + "B" * 499]),
    document(["A" * 500 + "B" * 500]),
    document(["A B C D E F"]),
    document(["EEEEOOOO"]),
    document(["A" * 998 + "B" * 2]),
])


def random_block(rng, count):
    lines = []
    for _ in range(count):
        length = rng.randint(1, 1000)
        dominant = rng.randrange(26)
        symbols = []
        for _ in range(length):
            roll = rng.random()
            if roll < 0.10:
                symbols.append(" ")
            elif roll < 0.45:
                symbols.append(chr(65 + dominant))
            else:
                symbols.append(rng.choice(string.ascii_uppercase))
        lines.append("".join(symbols))
    return document(lines)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    lines = []
    for length in range(1, 4):
        for combo in itertools.product("BCD", repeat=length):
            lines.append("".join(combo))
    for index in range(0, len(lines), 10):
        yield f"g{index:03d}", document(lines[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_full_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    document(["  ABC", "ABC  ", "A  B  C"]),
    document(["  "]),
    document(["", "A", ""]),
])
suite.add("10_format", "padded_count", " 1 \n A \n", raw=True)
suite.add_many("11_state", [
    document(["AAAB", "AAAB"]),
    document(["AAAB", "AB"]),
    document(["E" * 10, "A" * 10, "E" * 10]),
    document(["AAAA", "BBBB"]),
])
suite.add_many("12_numeric", [
    document(["D" * 1000]),
    document([string.ascii_uppercase * 2]),
    document(["O" * 100]),
    document(["A" * 26 + "E" * 25]),
    document([string.ascii_uppercase * 3]),
])
suite.add("13_long_run", "hundred_full_lines",
          document(["E" * (500 + index) + "A" * (500 - index) for index in range(100)]))
suite.add("14_extreme", "combined_maxima",
          document(["Z" * 500 + "A" * 500] * 50 + [" " * 1000] * 50))
suite.add("15_envelope", "no_final_newline", "2\nABC\nE", raw=True)
suite.add("15_envelope", "crlf", "2\r\nABC\r\nEEE\r\n", raw=True)
suite.add("15_envelope", "crlf_no_final_newline", "1\r\nABC", raw=True)
suite.add("15_envelope", "tabs", "1\nA\tB\tC\n", raw=True)
suite.add("15_envelope", "trailing_spaces", document(["ABC   ", "EEE   "]))
suite.skip("16_recursion", "the statement has no recursion; a line is one flat scan over 26 counters")
suite.skip("17_memory", "the statement caps a line at 1000 characters, so 26 counters are the whole state")
suite.skip("18_precision", "counting is exact integer arithmetic; there are no fractions or rounding")
suite.add_many("19_collision", [
    document([string.ascii_uppercase * 40]),
    document(["".join(chr(65 + index) * (40 + index % 2) for index in range(26))]),
    document(["A" * 40 + "B" * 39]),
    document(["A" * 40 + "B" * 40]),
    document(["AB" * 500]),
])
suite.add_many("20_heuristic_trap", [
    document([" " * 900 + "E" * 100]),
    document(["O" * 10 + "E" * 5]),
    document(["B" * 5 + "A" * 5]),
    document(["A" * 5 + "B" * 4 + "C" * 4]),
    document(["E" * 3 + "A" * 3 + "Q" * 3]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
