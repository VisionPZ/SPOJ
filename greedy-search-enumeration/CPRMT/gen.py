#!/usr/bin/env python3
import io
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
SAMPLE = "pretty\nwomen\nwalking\ndown\nthe\nstreet\n"
SAMPLE_OUT = "e\nnw\net\n"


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
    answers = []
    pending = None
    for raw_line in io.StringIO(text):
        word = raw_line.strip()
        if not word:
            continue
        if pending is None:
            pending = word
        else:
            answers.append(common_word(pending, word))
            pending = None
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUT
assert common_word("aabbcc", "ccbb") == "bbcc"
assert common_word("xyz", "abc") == ""
assert common_word("a" * 1000, "a" * 999) == "a" * 999


def pair_text(pairs):
    return "".join(first + "\n" + second + "\n" for first, second in pairs)


def repeated_pair(first, second, count):
    return (first + "\n" + second + "\n") * count


def make_random_block(rng, count):
    style = rng.randrange(4)
    if style == 0:
        letters = ALPHABET[: rng.randint(2, 3)]
        lengths = (1, 4)
    elif style == 1:
        letters = ALPHABET[: rng.randint(4, 8)]
        lengths = (1, 30)
    elif style == 2:
        letters = ALPHABET
        lengths = (1, MAX_LINE)
    else:
        letters = ALPHABET
        lengths = (MAX_LINE, MAX_LINE)
    pairs = []
    for _ in range(count):
        first_length = rng.randint(*lengths)
        second_length = rng.randint(*lengths)
        first = "".join(rng.choices(letters, k=first_length))
        second = "".join(rng.choices(letters, k=second_length))
        pairs.append((first, second))
    return pair_text(pairs)


def exhaustive_blocks():
    short_strings = ["a", "b", "aa", "ab", "ba", "bb"]
    yield "pairs_ab", pair_text(
        [(first, second) for first in short_strings for second in short_strings])
    mixed_strings = ["a", "b", "c", "ab", "bc", "ca"]
    yield "pairs_abc", pair_text(
        [(first, second) for first in mixed_strings for second in mixed_strings])
    yield "single_letters", pair_text(
        [(first, second) for first in ALPHABET for second in ALPHABET])


max_input_rng = random.Random(808)
max_input_pairs = []
for _ in range(6200):
    max_input_pairs.append((
        "".join(max_input_rng.choices(ALPHABET, k=MAX_LINE)),
        "".join(max_input_rng.choices(ALPHABET, k=MAX_LINE)),
    ))
max_input_text = pair_text(max_input_pairs)

max_output_pairs = []
for index in range(6200):
    word = ALPHABET[index % 26] * MAX_LINE
    max_output_pairs.append((word, word))
max_output_text = pair_text(max_output_pairs)

tiny_pair_count = 6_000_000
tiny_pairs_text = repeated_pair("a", "b", tiny_pair_count)
tiny_pairs_expected = "\n" * tiny_pair_count

suite = Suite("CPRMT", oracle, ROOT, max_total_bytes=80 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "a\na\n",
    "a\nb\n",
    "z\nz\n",
    "z\na\n",
    "aa\na\n",
    "a\naa\n",
    pair_text([(letter, letter) for letter in ALPHABET]),
    pair_text([(letter, ALPHABET[25 - index]) for index, letter in enumerate(ALPHABET)]),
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
suite.add("05_adversarial", "tiny_pairs", tiny_pairs_text, expected=tiny_pairs_expected)
suite.random_cases(make_random_block, seeds=16, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_lines", max_input_text)
suite.add("09_max_output", "max_answer", max_output_text)
suite.add_many("10_format", [
    "pretty\r\nwomen\r\nwalking\r\ndown\r\n",
    "a" * MAX_LINE + "\r\n" + "a" * MAX_LINE + "\r\n",
    pair_text([("abcdef", "fedcba"), ("zyx", "xyz"), ("m", "m")]).replace("\n", "\r\n"),
    "the\nstreet\n",
])
suite.add_many("11_state", [
    repeated_pair("abcdef", "fedcba", 100),
    repeated_pair("a", "a", 50) + repeated_pair("a", "b", 50),
    pair_text([("ab", "ba"), ("a", "b")] * 20),
    pair_text([("abc", "cba"), ("z", "z"), ("abc", "abd")] * 10),
])
suite.add_many("12_numeric", [
    pair_text([("a" * MAX_LINE, "a" * MAX_LINE), ("a" * (MAX_LINE - 1), "a" * MAX_LINE)]),
    pair_text([("z" * MAX_LINE, "z" * MAX_LINE), ("z" * MAX_LINE, "y" * MAX_LINE)]),
    pair_text([(ALPHABET * 38 + ALPHABET[:12], ALPHABET * 38 + ALPHABET[:12])]),
    pair_text([("a" * 999 + "b", "a" * 999 + "c")]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
