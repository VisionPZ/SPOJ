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

SAMPLES = [
    ("2\none two three\ntwo three four\n", "1\n"),
    ("3\ngood dual strange stranger would\n"
     "dual would duality dregs gnaw\n"
     "dual gnaw draw would student\n", "17\n"),
    ("2\ngrid grades dread bread thread threads\n"
     "grid grids grade brood broods thread threads\n", "9\n"),
]

ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
LENGTH_POINTS = ((4, 1), (5, 2), (6, 3), (7, 5))


def points(word):
    for limit, value in LENGTH_POINTS:
        if len(word) <= limit:
            return value
    return 11


def oracle(text):
    lines = text.split("\n")
    first = lines[0].split()
    players = int(first[0]) if first else 0
    owners = {}
    for player in range(players):
        if player + 1 >= len(lines):
            break
        for word in set(lines[player + 1].split()):
            if word not in owners:
                owners[word] = player
            elif owners[word] != player:
                owners[word] = -1
    scores = [0] * players
    for word, owner in owners.items():
        if owner >= 0:
            scores[owner] += points(word)
    return f"{max(scores) if scores else 0}\n"


for sample_text, sample_expected in SAMPLES:
    assert oracle(sample_text) == sample_expected, sample_text


def document(lines):
    return f"{len(lines)}\n" + "".join(line + "\n" for line in lines)


def word(index, length=50):
    chars = []
    value = index
    for _ in range(length):
        chars.append(ALPHABET[value % len(ALPHABET)])
        value //= len(ALPHABET)
    return "".join(chars)


def random_word(rng, length):
    return "".join(rng.choice(ALPHABET) for _ in range(length))


MAX_LINES = [" ".join(word(player * 50 + slot) for slot in range(50))
             for player in range(100)]
MAX_INPUT = document(MAX_LINES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert MAX_INPUT_EXPECTED == "550\n", MAX_INPUT_EXPECTED

MAX_OUTPUT = document([" ".join(word(index, 8) for index in range(50))])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "550\n", MAX_OUTPUT_EXPECTED

suite = Suite("BOGGLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLES[0][0])
suite.add("01_sample", "sample2", SAMPLES[1][0], expected=SAMPLES[1][1])
suite.add("01_sample", "sample3", SAMPLES[2][0], expected=SAMPLES[2][1])

suite.add_many("02_tiny", [
    document([]),
    document([""]),
    document(["a"]),
    document(["a a b"]),
    document(["!"]),
    document(["", "a"]),
])
suite.add_many("03_boundary", [
    document(["aaaa"]),
    document(["aaaaa"]),
    document(["aaaaaa"]),
    document(["aaaaaaa"]),
    document(["aaaaaaaa"]),
    document([word(0, 50)]),
    document(["x"] * 100),
    document([" ".join(["y"] * 50)]),
    document(["z", "z"]),
])
suite.add_many("04_structured", [
    document(["apple banana cherry", "cherry banana apple"]),
    document(["cherry banana apple", "apple banana cherry"]),
    document(["same same", "same", "same same same"]),
    document(["dup dup dup", "other"]),
    document(["a bb ccc dddd eeeee", "eeeee dddd ccc bb a"]),
])
shared = " ".join(word(index) for index in range(50))
pair_lines = [f"{word(player, 9)} {word((player + 1) % 100, 9)}"
              for player in range(100)]
suite.add_many("05_adversarial", [
    document([shared] * 100),
    document([shared, shared + " extra", "extra"]),
    document([shared] + [""] * 99),
    document(pair_lines),
])

def random_block(rng, count):
    players = rng.randint(1, 6)
    lines = []
    for _ in range(players):
        words = [random_word(rng, rng.randint(1, 50))
                 for _ in range(rng.randint(0, 8))]
        lines.append(" ".join(words))
    return document(lines)

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    universe = ["a", "bb", "ccc", "dddd", "eeeee"]
    index = 0
    for first in universe:
        for second in universe:
            yield f"g{index:03d}", document([first + " " + second])
            index += 1
    for length in range(1, 11):
        repeated = "q" * length
        yield f"h{length:03d}", document([repeated, repeated])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_input", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_output", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n a b \n b c \n",
    "2\n\ta\tb\nb\tc\n",
    "2\r\na b\r\nb c\r\n",
    "2\n  a   b  \nb c\n",
    "2\na b\nb c",
])
suite.add_many("11_state", [
    document(["a b", "a b"]),
    document(["a b", "b a"]),
    document(["a", "b", "a"]),
    document(["a", "a b", "b"]),
])
suite.add_many("12_numeric", [
    document(["!" * 50, "~" * 50]),
    document(["! ~"]),
    document([" ".join(chr(33 + index) for index in range(50))]),
])
channel = "L" + "m" * 49
suite.add("13_long_run", "max_repeated",
          document([" ".join([channel] * 50)] * 100))
extreme_lines = []
for player in range(100):
    words = []
    for slot in range(50):
        if slot % 3 == 0:
            words.append(word((player // 2) * 50 + slot))
        else:
            words.append(word(5000 + player * 50 + slot))
    extreme_lines.append(" ".join(words))
suite.add("14_extreme", "combined_maxima", document(extreme_lines))
suite.add("15_envelope", "no_final_newline", "2\na b\nb c", raw=True)
suite.add("15_envelope", "tabs_crlf", "2\r\na\tb\r\nb\tc\r\n")
suite.add("15_envelope", "leading_zeros", "02\na b\nb c\n")
suite.add("15_envelope", "spaces", "  2  \n a  b \n b  c \n")
memory_lines = [" ".join(word(index, 50)[::-1]
                         for index in range(player * 50, player * 50 + 50))
                for player in range(100)]
suite.add("17_memory", "max_allocation", document(memory_lines))
suite.skip("16_recursion", "scoring a word list has no recursion or deep chain")
suite.skip("18_precision", "scores are small exact integers with no rounding")
clustered = ["k" * 49 + chr(33 + index) for index in range(50)]
suite.add("19_collision", "shared_prefix", document([" ".join(clustered)] * 2))
suite.add_many("20_heuristic_trap", [
    document(["a b c d e f g h i j", "abcdefgh"]),
    document(["abcdefgh abcdefghij", "abcdefgh"]),
    document(["abcdefgh abcdefgh abcdefgh", "a b"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
