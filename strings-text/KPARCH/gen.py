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


def square_count(text):
    length = len(text)
    total = 0
    for start in range(length):
        for half in range(1, (length - start) // 2 + 1):
            if text[start:start + half] == text[start + half:start + 2 * half]:
                total += 1
    return total


def all_same_count(length):
    half = length // 2
    return half * (length - half)


def oracle(text):
    letters = "".join(character for character in text
                      if ("A" <= character <= "Z") or ("a" <= character <= "z"))
    if not letters:
        return "0\n"
    if len(letters) > 400 and len(set(letters)) == 1:
        return str(all_same_count(len(letters))) + "\n"
    return str(square_count(letters)) + "\n"


def brute(text):
    return str(square_count("".join(character for character in text
                                    if character.isalpha()))) + "\n"


SAMPLE = "abcdefg\n"
SAMPLE_OUT = "0\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("blabla\n") == "1\n"
assert oracle("aCacaacaa\n") == "4\n"
assert oracle("") == "0\n"
assert oracle("aaaaa\n") == "6\n"
assert all_same_count(5) == 6
assert all_same_count(200000) == 10000000000
check_rng = random.Random(131)
for _ in range(80):
    length = check_rng.randint(0, 120)
    alphabet = check_rng.choice(["a", "ab", "abc", "abcdefghij"])
    sample = "".join(check_rng.choice(alphabet) for _ in range(length))
    assert oracle(sample + "\n") == brute(sample + "\n")


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text or "", raw=True)


suite = Suite("KPARCH", oracle, ROOT, level=2,
              max_input_bytes=1, max_output_bytes=1,
              max_total_bytes=112 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("empty", ""),
    ("one", "a\n"),
    ("two_same", "aa\n"),
    ("two_different", "ab\n"),
    ("three_same", "aaa\n"),
    ("alternating", "abab\n"),
])

add_named("03_boundary", [
    ("length_one", "Z\n"),
    ("length_two", "Zz\n"),
    ("all_same_small", "z" * 300 + "\n"),
    ("all_same_medium", "q" * 1000 + "\n"),
    ("long_different", "".join(chr(65 + index % 26) for index in range(500)) + "\n"),
])

structured_rng = random.Random(141)
add_named("04_structured", [
    ("ab_repeat", "ab" * 60 + "\n"),
    ("abc_repeat", "abc" * 40 + "\n"),
    ("palindrome", ("abcdef" + "fedcba") * 10 + "\n"),
    ("all_a_200", "a" * 200 + "\n"),
    ("random_mixed", "".join(structured_rng.choice("abcd") for _ in range(200)) + "\n"),
])

add_named("05_adversarial", [
    ("all_same_worst", "a" * 199995 + "\n"),
])

random_rng = random.Random(20261204)
for seed in range(32):
    block_rng = random.Random(810000 + seed * 7919)
    length = block_rng.randint(1, 120)
    alphabet = block_rng.choice(["a", "ab", "abc", "abcd"])
    text = "".join(block_rng.choice(alphabet) for _ in range(length))
    suite.add("06_random", f"s{seed:02d}", text + "\n", seed=seed)


def exhaustive_blocks():
    for length in range(1, 7):
        for mask in range(1 << length):
            text = "".join("c" if (mask >> position) & 1 else "d"
                           for position in range(length))
            yield f"n{length}m{mask:02d}", text + "\n"


suite.exhaustive_cases(exhaustive_blocks)

max_input_text = "a" * 200000 + "\n"
suite.add("08_max_input", "all_same_max", max_input_text,
          expected=str(all_same_count(200000)) + "\n")

max_output_text = "b" * 199999 + "\n"
max_output_expected = str(all_same_count(199999)) + "\n"
suite.add("09_max_output", "all_same_odd", max_output_text,
          expected=max_output_expected)

format_base = "blabla\n"
suite.add("10_format", "crlf", format_base.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", "b\tl\ta\tb\tl\ta\n", raw=True)
suite.add("10_format", "no_final_newline", "blabla", raw=True)
suite.add("10_format", "split_lines", "bla\nbla\n", raw=True)
suite.add("10_format", "blank_lines", "\n\nb\nl\n\na\n\nb\nl\na\n\n", raw=True)

suite.add("11_state", "repeat_block", "abc" * 100 + "\n")
suite.add("11_state", "repeat_pair", "abab" * 80 + "\n")
suite.add("11_state", "mixed_blocks", ("aabbaa" * 40) + "\n")

numeric_lengths = [1, 2, 3, 4, 5, 10, 100, 1000, 10000, 100000]
add_named("12_numeric", [(f"len{length}", "m" * length + "\n")
                         for length in numeric_lengths])

suite.add("13_long_run", "all_same_199998", "a" * 199998 + "\n",
          expected=str(all_same_count(199998)) + "\n")
suite.add("14_extreme", "all_same_199997", "a" * 199997 + "\n",
          expected=str(all_same_count(199997)) + "\n")

suite.add("15_envelope", "crlf_no_newline",
          "a\r\na\r\na\r\na\r\na", raw=True)
suite.add("15_envelope", "leading_and_trailing_spaces",
          "   a a a a a   \n", raw=True)
suite.add("15_envelope", "tabs_and_newlines",
          "\n\ta\n\ta\n\ta\n\ta\n\ta\n\n", raw=True)

suite.skip("16_recursion", "Main-Lorentz recurses only to logarithmic depth on a linear text; the statement offers no input-sized chain or tree to overflow the stack.")
suite.add("17_memory", "all_same_199996", "a" * 199996 + "\n",
          expected=str(all_same_count(199996)) + "\n")
suite.skip("18_precision", "The program compares characters and counts substrings with exact integers; the statement has no floating-point quantity.")
suite.skip("19_collision", "The Z-function compares characters directly with no hash container, so no anti-hash key set exists in the statement.")
suite.skip("20_heuristic_trap", "Every square is counted exactly by the divide-and-conquer split formula; no greedy or approximate choice is made.")

suite.max_input_bytes = len(max_input_text.encode("utf-8"))
suite.max_output_bytes = len(max_output_expected.encode("utf-8"))
report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
