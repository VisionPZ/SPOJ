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

VOWELS = "aeiou"
CONSONANTS = "bcdfghjklmnpqrstvwxyz"
VOWEL_AT = {c: i for i, c in enumerate(VOWELS)}
CONSONANT_AT = {c: i for i, c in enumerate(CONSONANTS)}
ALPHABET = "abcdefghijklmnopqrstuvwxyz"
MAX_LENGTH = 49999
MAX_STRINGS = 20
SAMPLE = "2\nbaax\naaa\n"


def encrypt(text):
    counts = [0] * 26
    out = []
    for ch in text:
        index = ord(ch) - 97
        counts[index] += 1
        k = counts[index]
        vowel = VOWEL_AT.get(ch)
        if vowel is not None:
            out.append(CONSONANTS[((k - 1) * 5 + vowel) % 21])
        else:
            out.append(VOWELS[((k - 1) * 21 + CONSONANT_AT[ch]) % 5])
    return "".join(out)


def literal(text):
    counts = {}
    out = []
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
        k = counts[ch]
        if ch in VOWEL_AT:
            source, target = VOWELS, CONSONANTS
        else:
            source, target = CONSONANTS, VOWELS
        seen = 0
        position = -1
        while seen < k:
            position += 1
            if source[position % len(source)] == ch:
                seen += 1
        out.append(target[position % len(target)])
    return "".join(out)


for trial in range(400):
    generator = random.Random(9000 + trial)
    text = "".join(generator.choice("aeioubz") for _ in range(generator.randint(1, 25)))
    assert encrypt(text) == literal(text), text


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        lines.append(encrypt(tokens[index + 1]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "abho\nbhn\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(case + "\n" for case in cases)


generator = random.Random(20261213)
MAX_CASES = ["".join(generator.choice(ALPHABET) for _ in range(MAX_LENGTH))
             for _ in range(MAX_STRINGS)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = ["a" * MAX_LENGTH for _ in range(MAX_STRINGS)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CENCRY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"]),
    document(["b"]),
    document(["z"]),
    document(["u"]),
    document(["e"]),
    document(["y"]),
])
suite.add_many("03_boundary", [
    document(["a" * MAX_LENGTH]),
    document(["z" * MAX_LENGTH]),
    document(["a" * (MAX_LENGTH - 1)]),
])
suite.add_many("04_structured", [
    document([ALPHABET]),
    document([ALPHABET[::-1]]),
    document(["a" * 1000, "b" * 1000, "aeiou" * 200]),
    document(["ab" * 500]),
    document(["aeiou" * 1000, CONSONANTS * 1000]),
])
suite.add_many("05_adversarial", [
    document(["a" * 105]),
    document(["z" * 105]),
    document(["az" * 25000]),
])
suite.random_cases(lambda rng, count: document(
    ["".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 300)))
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list("abz")
    cases += [a + b for a in "abz" for b in "abz"]
    cases += [a + b + c for a in "au" for b in "au" for c in "az"]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_vowels", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n baax \n aaa \n",
    "2\r\nbaax\r\naaa\r\n",
    "02\nbaax\naaa\n",
    "2\n\nbaax\n\naaa\n",
])
suite.add_many("11_state", [
    document(["aaa", "aaa", "aaa"]),
    document(["abc", "cba", "ab"]),
    document(["a", "a"]),
])
suite.add_many("12_numeric", [
    document(["u" * MAX_LENGTH]),
    document(["y" * MAX_LENGTH]),
])
suite.add_many("13_long_run", [
    document(["ab" * 24999 + "a"] * 8),
    document(["ba" * 24999 + "b"] * 8),
])
suite.add("14_extreme", "mixed_maxima",
          document(["a" * 25000 + "z" * 24999] * MAX_STRINGS))
suite.add("15_envelope", "no_final_newline", "1\nbaax", raw=True)
suite.add("15_envelope", "tabs", "2\tbaax\taaa\n")
suite.add("15_envelope", "trailing_spaces", "1\nbaax   \n")
suite.skip("16_recursion", "the scan is one flat loop over the string, with no recursion")
suite.skip("17_memory", "a 50005-byte buffer and a 26-counter array are the whole state")
suite.skip("18_precision", "positions stay below 2^31 and only exact integer arithmetic is used")
suite.skip("19_collision", "no hashing is used anywhere in the mapping")
suite.skip("20_heuristic_trap", "each character maps independently, so there is no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
