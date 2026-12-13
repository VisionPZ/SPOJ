#!/usr/bin/env python3
import itertools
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

LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = "0123456789"
ALPHABET = LETTERS + DIGITS
SAMPLE = "abghABCDE\n2\nabAB\nab\n"


def document(text, patterns):
    assert 1 <= len(text) <= 100000, len(text)
    assert len(patterns) < 1000, len(patterns)
    assert all(1 <= len(pattern) <= 2000 for pattern in patterns)
    return f"{text}\n{len(patterns)}\n" + "".join(pattern + "\n" for pattern in patterns)


def oracle(source):
    tokens = source.split()
    position = 0
    lines = []
    while position < len(tokens):
        text = tokens[position]
        position += 1
        count = int(tokens[position])
        position += 1
        for _ in range(count):
            pattern = tokens[position]
            position += 1
            lines.append("Y" if pattern in text else "N")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "N\nY\n"


def random_string(rng, size, alphabet=ALPHABET):
    return "".join(rng.choice(alphabet) for _ in range(size))


generator = random.Random(20261213)
MAX_TEXT = random_string(generator, 100000)
MAX_PATTERNS = [random_string(generator, 2000) for _ in range(999)]
MAX_INPUT = document(MAX_TEXT, MAX_PATTERNS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

YES_TEXT = random_string(generator, 100000)
YES_PATTERNS = [YES_TEXT[index * 97:index * 97 + 2000] for index in range(999)]
MAX_OUTPUT = document(YES_TEXT, YES_PATTERNS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED.count("Y") == 999

suite = Suite("SUB_PROB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document("a", ["a"]),
    document("a", ["b"]),
    document("a", ["aa"]),
    document("ab", ["ab", "ba", "a", "b"]),
    document("a", []),
])

BOUNDARY_TEXT = random_string(generator, 2000)
suite.add_many("03_boundary", [
    document("z", ["z"]),
    document("z", ["zz"]),
    document(BOUNDARY_TEXT, [BOUNDARY_TEXT]),
    document("a" * 100000, ["a" * 2000]),
    document("a" * 999, ["a" * 1000]),
    document("ab", ["aba"]),
])

suite.add_many("04_structured", [
    document("".join(sorted(random_string(generator, 5000))), ["abc", "zzz", "A"]),
    document(random_string(generator, 5000)[::-1], ["abc", "0123"]),
    document("q" * 5000, ["q", "qq" * 1000, "qqq" + "r"]),
    document("ab" * 2500, ["ab" * 100, "ba" * 100, "aa", "bb"]),
    document("".join(chr(ord("a") + index % 26) for index in range(5000)),
             ["abc", "xyz", "mno"]),
])

suite.add_many("05_adversarial", [
    document("a" * 100000, ["a" * 2000, "a" * 1999 + "b", "b" + "a" * 1999]),
    document("ab" * 50000, ["ab" * 1000, "ba" * 1000, "ab" * 999 + "ba"]),
    document("abc" * 33333 + "a", ["abc" * 666, "bca" * 666, "cab" * 666 + "c"]),
])


def random_block(rng, count):
    bias = "ab" if rng.random() < 0.3 else ALPHABET
    text = random_string(rng, rng.randint(1, 300), bias)
    patterns = []
    for _ in range(rng.randint(1, 8)):
        if len(text) > 4 and rng.random() < 0.6:
            start = rng.randrange(len(text))
            patterns.append(text[start:start + rng.randint(1, 40)])
        else:
            patterns.append(random_string(rng, rng.randint(1, 40), bias))
    return document(text, patterns)


suite.random_cases(random_block, seeds=32, per_seed=2)


def exhaustive_blocks():
    index = 0
    for text in ("a", "b", "ab", "aa", "aba", "bab", "aab", "abab"):
        patterns = ["".join(chars) for length in (1, 2)
                    for chars in itertools.product("ab", repeat=length)]
        yield f"g{index:03d}", document(text, patterns)
        index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_text_max_patterns", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " abghABCDE \n 2 \n abAB \n ab \n",
    "abghABCDE\r\n2\r\nabAB\r\nab\r\n",
    "abghABCDE\n2\nabAB\tab\n",
])

suite.add_many("11_state", [
    document("abab", ["ab", "ba", "ab", "bb", "ba"]),
    document("abcabc", ["a", "ab", "abc", "abca", "abcab", "abcabc",
                        "bc", "bca", "cab", "c"]),
    document("a" * 100, ["a" * size for size in range(1, 20)]),
])

DIGIT_TEXT = DIGITS * 10000
suite.add_many("12_numeric", [
    document(DIGIT_TEXT, ["0123456789", "9876543210", "0" * 2000, "9" * 2000]),
    document("0" * 2000, ["0" * 2000, "0" * 1999 + "1"]),
    document("9" * 1999 + "0", ["9" * 1999, "9" * 1999 + "0", "0" + "9" * 1999]),
])

suite.add("13_long_run", "long_case",
          document("a" * 100000, ["a" * 2000] * 500 + ["a" * 1999 + "b"] * 499))
suite.add("14_extreme", "combined_maxima",
          document("a" * 50000 + "b" + "a" * 49999,
                   ["a" * 2000, "a" * 1999 + "b", "b" + "a" * 1999] * 333))

suite.add("15_envelope", "no_final_newline", "abghABCDE\n2\nabAB\nab", raw=True)
suite.add("15_envelope", "crlf", "zzz9\r\n3\r\nzz\r\nz9\r\n9z\r\n", raw=True)
suite.add("15_envelope", "tabs_trailing_spaces",
          "abghABCDE\t \n2\t\nabAB \t\nab\t \n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\nabghABCDE\n\n2\n\nabAB\n\nab\n\n", raw=True)

suite.skip("16_recursion", "the suffix automaton is built iteratively with an explicit loop")
suite.add("17_memory", "max_text_many_short",
          document(random_string(generator, 100000),
                   [random_string(generator, 5) for _ in range(999)]))
suite.skip("18_precision", "the solution performs no arithmetic beyond integer indices")

suite.add_many("19_collision", [
    document("ab" * 50000,
             ["ab" * 1000, "ab" * 999 + "ac", "a" * 1999 + "b", "ba" * 999 + "b"]),
    document("a" * 60000 + "b" + "a" * 39999,
             ["a" * 2000, "a" * 1999 + "b", "b" + "a" * 1999, "a" * 1999 + "c"]),
])

suite.add_many("20_heuristic_trap", [
    document("aaab", ["aab", "aaab", "ab", "aaba"]),
    document("ababababac", ["ababac", "abab", "babac", "ababab"]),
    document("x" * 999 + "y" + "x" * 4,
             ["x" * 1000, "x" * 999 + "y", "y" + "x" * 4]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
