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

SAMPLE = "On\n5\nPattern recognatiOn\nCommOn patterN\ngame\norganizatiOn\nlion\n"
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
FINGERPRINT_ALPHABET = LETTERS + " "


def document(pattern, fingerprints):
    text = pattern + "\n" + str(len(fingerprints)) + "\n"
    for fingerprint in fingerprints:
        text += fingerprint + "\n"
    return text


def split_lines(text):
    return [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]


def oracle(text):
    lines = split_lines(text)
    pattern = lines[0]
    count = int(lines[1])
    fingerprints = lines[2:2 + count]
    matches = sorted(line for line in fingerprints if line.endswith(pattern))
    if not matches:
        return "Wrong fingerprints!\n"
    return str(len(matches)) + "\n" + "".join(line + "\n" for line in matches)


def brute_matches(pattern, fingerprints):
    matches = []
    for fingerprint in fingerprints:
        if len(fingerprint) < len(pattern):
            continue
        start = len(fingerprint) - len(pattern)
        same = True
        for offset in range(len(pattern)):
            if fingerprint[start + offset] != pattern[offset]:
                same = False
                break
        if same:
            matches.append(fingerprint)
    return sorted(matches)


for trial in range(300):
    generator = random.Random(9100 + trial)
    pattern = "".join(generator.choice(LETTERS) for _ in range(generator.randint(1, 4)))
    fingerprints = ["".join(generator.choice("ab ") for _ in range(generator.randint(1, 5)))
                    for _ in range(generator.randint(1, 5))]
    text = document(pattern, fingerprints)
    expected = brute_matches(pattern, fingerprints)
    if expected:
        expected_text = str(len(expected)) + "\n" + "".join(line + "\n" for line in expected)
    else:
        expected_text = "Wrong fingerprints!\n"
    assert oracle(text) == expected_text, text


MAX_INPUT = document("A" * 50, [" " * (index + 1) + "B" * (49 - index) for index in range(10)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document("A" * 50, ["A" * 50] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT) == 564, len(MAX_INPUT)
assert len(MAX_OUTPUT_EXPECTED) == 513, len(MAX_OUTPUT_EXPECTED)

suite = Suite("FINGP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("q", ["q"]),
    document("q", ["r"]),
    document("Q", ["q"]),
    document("z", ["z "]),
])
suite.add_many("03_boundary", [
    document("a" * 50, ["a" * 49]),
    document("a" * 50, ["a" * 50]),
    document("a", ["a" * 50]),
    document("a" * 50, ["a" * 49 + "b"]),
])
suite.add_many("04_structured", [
    document("a", ["a", "aa", "ba", "ca"]),
    document("a", ["ca", "ba", "aa", "a"]),
    document("a", ["aa", "aa", "aa"]),
    document("a", ["ba", "ba", "ab"]),
    document("a", ["ba", "ab", "ba", "ab"]),
])
suite.add_many("05_adversarial", [
    document("ab", ["abX", "Xab", "aab", "ab", "xabx"]),
    document("aa", ["aaa", "aaaa", "a", "baa", "aab"]),
    document("a" * 49, ["a" * 49 + "b"]),
])


def random_document(rng, per_seed):
    pattern = "".join(rng.choice(LETTERS) for _ in range(rng.randint(1, 50)))
    fingerprints = []
    for _ in range(rng.randint(1, min(10, per_seed))):
        length = rng.randint(1, 50)
        if rng.random() < 0.5 and len(pattern) <= length:
            prefix = "".join(rng.choice(FINGERPRINT_ALPHABET)
                             for _ in range(length - len(pattern)))
            fingerprints.append(prefix + pattern)
        else:
            fingerprints.append("".join(rng.choice(FINGERPRINT_ALPHABET)
                                        for _ in range(length)))
    return document(pattern, fingerprints)


suite.random_cases(random_document, seeds=32, per_seed=10)


def exhaustive_blocks():
    documents = []
    for pattern in ["a", "b", "ab", "ba"]:
        for fingerprint in ["a", "b", "aa", "ab", "ba", "bb"]:
            documents.append(document(pattern, [fingerprint]))
    for first in ["a", "b", "ba"]:
        for second in ["a", "b", "ab"]:
            documents.append(document("a", [first, second]))
    for index, text in enumerate(documents):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "no_match_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_match_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    document("a", ["  a", "a  ", " a "]),
    "a\n 3 \n  a\na  \n a \n",
    document("a", ["a", "b"]) + "\n",
])
suite.add_many("11_state", [
    document("a", ["ba", "ca"]),
    document("b", ["ba", "cb"]),
    document("a", ["aa", "aa"]),
])
suite.add_many("12_numeric", [
    document("b" * 50, ["b" * 49, "b" * 50, "b"]),
    document("b", ["b" * 50, " " * 50]),
    document("C" * 50, ["C" * 49 + " ", " " + "C" * 49]),
])
suite.add("13_long_run", "long_repeat",
          document("x" * 25, ["y" * 25 + "x" * 25 for _ in range(10)]))
suite.add("14_extreme", "combined_maxima",
          document("M" * 24 + "n" * 25,
                   [letter + "M" * 24 + "n" * 25 for letter in "abcdefghij"]))
suite.add("15_envelope", "no_final_newline",
          document("On", ["Pattern recognatiOn", "lion"])[:-1], raw=True)
suite.add("15_envelope", "crlf",
          document("On", ["Pattern recognatiOn", "lion", "organizatiOn"]).replace("\n", "\r\n"),
          raw=True)
suite.add("15_envelope", "trailing_spaces", "a\n 2 \nb a\nba \n", raw=True)
suite.skip("16_recursion", "no recursion: the suffix test is one loop over at most fifty characters")
suite.skip("17_memory", "the whole state is ten short strings, far below any memory limit")
suite.skip("18_precision", "no arithmetic at all beyond string lengths, so no rounding is possible")
suite.skip("19_collision", "no hashing is used: matching and sorting compare characters directly")
suite.add("20_heuristic_trap", "contains_is_not_suffix",
          document("ana", ["banana", "anana", "ana", "xana", "banan"]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
