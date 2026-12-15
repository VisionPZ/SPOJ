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

SAMPLE = """10
1 2 3 4 5 4 3 2 1 0
aa aaa
zzzzz
-1
"""


def oracle(text):
    tokens = text.split()
    position = 0
    pad_size = int(tokens[position])
    position += 1
    pad = [int(tokens[position + offset]) for offset in range(pad_size)]
    position += pad_size
    cursor = 0
    lines = []
    while position < len(tokens):
        word = tokens[position]
        position += 1
        if word == "-1":
            break
        encrypted = []
        for character in word:
            shift = pad[cursor % pad_size] if pad else 0
            if pad:
                cursor += 1
            encrypted.append(chr((ord(character) - ord("a") + shift) % 26 + ord("a")))
        lines.append("".join(encrypted))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "bc\ndef\ndcbaz\n"
assert oracle("1\n0\na\n") == "a\n"
assert oracle("2\n25 25\naz\n-1\n") == "zy\n"
assert oracle("1\n1\naaaa\n-1\n") == "bbbb\n"


def document(pad, words, pad_lines=1, word_sep="\n"):
    lines = [str(len(pad))]
    for start in range(0, len(pad), pad_lines):
        lines.append(" ".join(str(value) for value in pad[start:start + pad_lines]))
    body = "\n".join(lines) + "\n"
    body += word_sep.join(words)
    body += "\n-1\n"
    return body


MAX_WORDS = 2000
WORD_LEN = 100
generator = random.Random(20261214)
MAX_PAD = [generator.randint(0, 25) for _ in range(100)]
MAX_WORD_LIST = [
    "".join(chr(97 + generator.randint(0, 25)) for _ in range(WORD_LEN))
    for _ in range(MAX_WORDS)
]
MAX_INPUT = document(MAX_PAD, MAX_WORD_LIST)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([0] * 100, ["z" * WORD_LEN] * MAX_WORDS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == len(MAX_INPUT_EXPECTED)

suite = Suite("KIT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0], ["a"]),
    document([25], ["z"]),
    document([1], ["a"]),
    document([0], ["a", "b", "c"]),
    document([25, 0], ["az"]),
])
suite.add_many("03_boundary", [
    document([0] * 100, ["a" * 100]),
    document([25] * 100, ["z" * 100]),
    document([value % 26 for value in range(100)], ["abcdefghijklmnopqrstuvwxyz"]),
    document([0], ["a" * 1000]),
    document([25], ["z" * 1000]),
])
suite.add_many("04_structured", [
    document([index % 26 for index in range(100)], ["ab"] * 50),
    document([25 - index % 26 for index in range(100)], ["ba"] * 50),
    document([7] * 100, ["qqq"] * 33),
    document([index % 2 * 25 for index in range(100)], ["az"] * 50),
    document([0, 1] * 50, ["xyz"] * 33),
])
suite.add_many("05_adversarial", [
    document([25] * 100, ["z" * 100] * 100),
    document([0] * 100, ["a" * 250] * 10),
    document([1], ["a" * 5000]),
])


def random_block(rng, count):
    pad_size = rng.randint(1, 100)
    pad = [rng.randint(0, 25) for _ in range(pad_size)]
    words = []
    for _ in range(rng.randint(1, count)):
        length = rng.randint(1, 200)
        words.append("".join(chr(97 + rng.randint(0, 25)) for _ in range(length)))
    return document(pad, words, pad_lines=rng.randint(1, 5))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for value in range(26):
        yield f"pad{value:02d}", document([value], ["abc"])
    index = 0
    for first in range(6):
        for second in range(6):
            yield f"pair{index:02d}", document([first, second], ["ab", "ba"])
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "bulk_words", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_z", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "10\n\t1\t2 3 4 5 4 3 2 1 0\n  aa\taaa  \nzzzzz\n-1\n",
    document([1, 2, 3], ["abc"]).replace("\n", "\r\n"),
    "\n\n10\n1 2 3 4 5 4 3 2 1 0\n\naa\n\n aaa\n\nzzzzz\n-1\n\n",
    document([1, 2, 3, 4, 5], ["abcdef"], pad_lines=2),
    document([0, 1, 2], ["a", "b", "c"], word_sep="   "),
    "3 1 2 3 abc -1",
])
suite.add_many("11_state", [
    document([1, 2, 3], ["abc", "abc"]),
    document([1, 2, 3], ["abc", "cba"]),
    document([0], ["a", "a", "a", "a"]),
])
suite.add_many("12_numeric", [
    document([25] * 100, ["z"]),
    document([25], ["zzzz"]),
    document([25, 24, 23], ["xyz"]),
])
suite.add("13_long_run", "one_letter_pad", document([1], ["a" * 100000]))
suite.add("14_extreme", "combined_maxima", document([25] * 100, ["z" * 200000]))
suite.add("15_envelope", "no_final_newline", "1\n0\na\n-1", raw=True)
suite.add("15_envelope", "eof_instead_of_sentinel", "1\n0\na\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n0\r\na\r\n-1\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n007\na\n-1\n")
suite.add("15_envelope", "trailing_spaces", "1\n0\na \t\n-1 \t\n")
suite.skip("16_recursion", "encryption is a flat loop over letters, so no recursion exists")
suite.skip("17_memory", "the solution keeps only the pad and one word, so there is no large allocation")
suite.skip("18_precision", "shifts are small integers modulo 26, with no floating point anywhere")
suite.skip("19_collision", "no hash table or keyed lookup is used, only an index into the pad")
suite.skip("20_heuristic_trap", "the pad cursor is deterministic, so no greedy choice can be trapped")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
