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

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
MAX_LINE = 1000
MAX_INPUT_BYTES = 4_000_000
MAX_OUTPUT_BYTES = 4_000_000
SAMPLE = "pretty\nwomen\nwalking\ndown\nthe\nstreet\n"
SAMPLE_OUT = "e\nnw\net\n"


def split_lines(text):
    if not text:
        return []
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


def common_word(first, second):
    left = sorted(first)
    right = sorted(second)
    chosen = []
    left_position = 0
    right_position = 0
    while left_position < len(left) and right_position < len(right):
        if left[left_position] == right[right_position]:
            chosen.append(left[left_position])
            left_position += 1
            right_position += 1
        elif left[left_position] < right[right_position]:
            left_position += 1
        else:
            right_position += 1
    return "".join(chosen)


def oracle(text):
    lines = split_lines(text)
    answers = []
    for pair_index in range(0, len(lines) - 1, 2):
        answers.append(common_word(lines[pair_index], lines[pair_index + 1]))
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("") == ""
assert oracle("\n") == ""
assert oracle("\n\n") == "\n"
assert oracle("a\n\n") == "\n"
assert oracle("\nab\n") == "\n"
assert oracle("ab\r\nba\r\n") == "ab\n"
assert oracle("aab\nabb\n") == "ab\n"
assert common_word("xyz", "abc") == ""
assert common_word("a" * 1000, "a" * 999) == "a" * 999
assert split_lines("a\nb\n") == ["a", "b"]
assert split_lines("a\nb") == ["a", "b"]
assert split_lines("a\nb\n\n") == ["a", "b", ""]


def pair_text(pairs):
    return "".join(first + "\n" + second + "\n" for first, second in pairs)


def random_block(rng, pair_count):
    style = rng.randrange(4)
    if style == 0:
        letters = ALPHABET[: rng.randint(2, 3)]
        length_range = (0, 4)
    elif style == 1:
        letters = ALPHABET[: rng.randint(4, 8)]
        length_range = (1, 40)
    elif style == 2:
        letters = ALPHABET
        length_range = (1, 200)
    else:
        letters = ALPHABET
        length_range = (900, MAX_LINE)
    pairs = []
    for _ in range(pair_count):
        first_length = rng.randint(*length_range)
        second_length = rng.randint(*length_range)
        pairs.append((
            "".join(rng.choices(letters, k=first_length)),
            "".join(rng.choices(letters, k=second_length)),
        ))
    return pair_text(pairs)


def exhaustive_blocks():
    small_strings = ["", "a", "b", "aa", "ab", "ba", "bb"]
    yield "empty_and_letters", pair_text(
        [(first, second) for first in small_strings for second in small_strings])
    mixed_strings = ["a", "b", "c", "ab", "bc", "ca"]
    yield "pairs_abc", pair_text(
        [(first, second) for first in mixed_strings for second in mixed_strings])
    yield "single_letters", pair_text(
        [(first, second) for first in ALPHABET for second in ALPHABET])
    yield "skewed_counts", pair_text([
        ("aab", "abb"), ("aaab", "abbb"), ("abab", "baba"), ("aabb", "ab"),
        ("abcabc", "cba"), ("zzzz", "z"), ("abc", "def"), ("", "abcd"),
    ])


max_input_rng = random.Random(80821)
max_input_text = pair_text([
    (
        "".join(max_input_rng.choices(ALPHABET, k=MAX_LINE)),
        "".join(max_input_rng.choices(ALPHABET, k=MAX_LINE)),
    )
    for _ in range(2200)
])

max_output_text = pair_text([("a" * MAX_LINE, "a" * MAX_LINE)] * 4000)

extreme_rng = random.Random(51503)
extreme_text = pair_text([
    (
        "".join(extreme_rng.choices(ALPHABET, k=MAX_LINE)),
        (ALPHABET * 39)[:MAX_LINE],
    )
    for _ in range(2000)
])

long_run_text = pair_text([("z", "z")] * 250000)

memory_text = pair_text([
    (ALPHABET[i % 26] * MAX_LINE, ALPHABET[(i * 7) % 26] * MAX_LINE)
    for i in range(3000)
])

suite = Suite("CPRMT", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "\n\n",
    "a\n\n",
    "\nab\n",
    "a\nb\n",
    "\n",
    "",
    "z\nz\n",
    "aa\na\n",
    "a\naa\n",
    pair_text([(letter, letter) for letter in ALPHABET]),
])
suite.add_many("03_boundary", [
    pair_text([("a" * MAX_LINE, "a" * MAX_LINE)]),
    pair_text([("a" * (MAX_LINE - 1), "a" * MAX_LINE)]),
    pair_text([("a", "a" * MAX_LINE)]),
    pair_text([("a" * MAX_LINE, "z" * MAX_LINE)]),
    pair_text([("z" * MAX_LINE, "z" * (MAX_LINE - 1))]),
    pair_text([(ALPHABET * 38 + ALPHABET[:12], ALPHABET[::-1] * 38 + ALPHABET[::-1][:12])]),
    pair_text([("a" * 998 + "bc", "a" * 998 + "bd")]),
    pair_text([("a" * MAX_LINE, "a" * (MAX_LINE - 1) + "b")]),
])
suite.add_many("04_structured", [
    pair_text([(ALPHABET * 38 + ALPHABET[:12], ALPHABET * 30 + ALPHABET[:20])]),
    pair_text([(ALPHABET[::-1] * 38 + ALPHABET[::-1][:12], ALPHABET[::-1] * 30 + ALPHABET[::-1][:20])]),
    pair_text([("q" * MAX_LINE, "q" * 700)]),
    pair_text([(ALPHABET, ALPHABET[::-1])]),
    pair_text([("a" * 500 + "b" * 500, "b" * 500 + "a" * 500)]),
    pair_text([("ab" * 500, "ba" * 500)]),
    pair_text([("abc" * 333 + "a", "abc" * 333 + "b")]),
    pair_text([("aabbccddeeff" * 83 + "gggg", "ggggffeeddccbbaa" * 62 + "hhhh")]),
])
suite.add("05_adversarial", "many_short_pairs", pair_text([("ab", "ba")] * 100000))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_lines", max_input_text)
suite.add("09_max_output", "full_answer", max_output_text)
suite.add_many("10_format", [
    "pretty\r\nwomen\r\nwalking\r\ndown\r\n",
    "a" * MAX_LINE + "\r\n" + "a" * MAX_LINE + "\r\n",
    pair_text([("abcdef", "fedcba"), ("zyx", "xyz"), ("m", "m")]).replace("\n", "\r\n"),
    "the\nstreet\n",
    "ab\nba\n\ncd\ndc\n\nef\nfe\n\n",
])
suite.add_many("11_state", [
    pair_text([("abcdef", "fedcba")] * 100),
    pair_text([("a", "a")] * 50) + pair_text([("a", "b")] * 50),
    pair_text([("ab", "ba"), ("a", "b")] * 20),
    pair_text([("abc", "cba"), ("z", "z"), ("abc", "abd")] * 10),
])
suite.add_many("12_numeric", [
    pair_text([("a" * MAX_LINE, "a" * MAX_LINE), ("a" * (MAX_LINE - 1), "a" * MAX_LINE)]),
    pair_text([("z" * MAX_LINE, "z" * MAX_LINE), ("z" * MAX_LINE, "y" * MAX_LINE)]),
    pair_text([(ALPHABET * 38 + ALPHABET[:12], ALPHABET * 38 + ALPHABET[:12])]),
    pair_text([("a" * 999 + "b", "a" * 999 + "c")]),
])
suite.add("13_long_run", "many_pairs", long_run_text)
suite.add("14_extreme", "combined_maxima", extreme_text)
suite.add("15_envelope", "no_trailing_newline",
          "pretty\nwomen\nwalking\ndown\nthe\nstreet", raw=True)
suite.add("15_envelope", "windows_lines",
          "abc\r\ndef\r\nghi\r\njkl\r\nmno\r\npqr", raw=True)
suite.add("15_envelope", "blank_only_lines", "\n\n\n\n", raw=True)
suite.add("15_envelope", "huge_single_token",
          "a" * MAX_LINE + "\n" + "a" * MAX_LINE, raw=True)
suite.add("15_envelope", "blank_separated_pairs",
          "ab\nba\n\ncd\ndc\n\n", raw=True)
suite.add("17_memory", "max_lines", memory_text)
suite.add_many("20_heuristic_trap", [
    pair_text([("aab", "abb"), ("aaab", "abbb"), ("abab", "ba"), ("aabbcc", "abc")]),
    pair_text([("zzzy", "yz"), ("abc", "cba"), ("mm", "m")]),
    pair_text([(ALPHABET * 20 + ALPHABET[:7], ALPHABET[:7] + ALPHABET * 11)]),
])
suite.skip("16_recursion", "The statement gives two flat strings per pair; no nested or recursive shape exists to overflow the stack.")
suite.skip("18_precision", "The statement counts whole letters only; no floating-point value appears anywhere in the input or output.")
suite.skip("19_collision", "The solution uses a fixed 26-slot count array, so the statement offers no hash key to collide.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
