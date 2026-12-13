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

SAMPLE = ("4\n"
          "now do it now\n"
          "now      do it now\n"
          "I am  good boy\n"
          "am am\n")

ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
MAX_LINE = 10000
MAX_TESTS = 100


def niceness(line):
    return len(set(line.split()))


def oracle(text):
    lines = text.split("\n")
    test_count = int(lines[0])
    answers = []
    for index in range(1, test_count + 1):
        line = lines[index] if index < len(lines) else ""
        answers.append(str(niceness(line)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "3\n3\n4\n1\n"
for trial in range(300):
    checker = random.Random(4711 + trial)
    probe = "".join(checker.choice(ALPHABET + "   ") for _ in range(checker.randint(0, 40)))
    assert len({token[::-1] for token in probe.split()}) == niceness(probe), probe


def document(lines):
    return f"{len(lines)}\n" + "".join(line + "\n" for line in lines)


def max_tokens(limit):
    tokens = []
    length = 0
    for size in range(1, 12):
        for code in itertools.product(ALPHABET, repeat=size):
            token = "".join(code)
            extra = len(token) + (1 if tokens else 0)
            if length + extra > limit:
                return tokens
            tokens.append(token)
            length += extra
    return tokens


MAX_TOKENS = max_tokens(MAX_LINE)
MAX_TOKENS_LINE = " ".join(MAX_TOKENS) + " " * (MAX_LINE - (sum(map(len, MAX_TOKENS)) + len(MAX_TOKENS) - 1))
MAX_OUTPUT = document([MAX_TOKENS_LINE] * MAX_TESTS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

MAX_INPUT_LINE = (" ".join(["abcd"] * 2000) + " ")[:MAX_LINE]
MAX_INPUT = document([MAX_INPUT_LINE] * MAX_TESTS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

generator = random.Random(31)
MEMORY_LINES = []
for index in range(MAX_TESTS):
    shuffled = MAX_TOKENS[:]
    generator.shuffle(shuffled)
    MEMORY_LINES.append((" ".join(shuffled) + " ")[:MAX_LINE])
MEMORY_INPUT = document(MEMORY_LINES)
MEMORY_EXPECTED = oracle(MEMORY_INPUT)

EXTREME_LINES = []
for index in range(MAX_TESTS):
    word = ALPHABET[index % len(ALPHABET)] * 3
    EXTREME_LINES.append(" ".join([word] * 2500) + " ")
EXTREME_INPUT = document(EXTREME_LINES)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

LONG_RUN_INPUT = document(["b" * MAX_LINE] * MAX_TESTS)
LONG_RUN_EXPECTED = oracle(LONG_RUN_INPUT)

suite = Suite("IITKWPCA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\na\n",
    "1\nab ba\n",
    "1\na a a a\n",
    "1\nAa aA\n",
    "1\n   \n",
    "1\nz\n",
])
suite.add_many("03_boundary", [
    document(["b"]),
    document(["a" * MAX_LINE]),
    document(["a"] * MAX_TESTS),
    document(["x" * (MAX_LINE - 1) + " y"]),
    document(["ab" * (MAX_LINE // 2)]),
])
suite.add_many("04_structured", [
    document(["alpha beta gamma"]),
    document(["gamma beta alpha"]),
    document(["same same same"]),
    document(["ab ba ab ba ab"]),
    document(["a b a b a b a b"]),
])
suite.add_many("05_adversarial", [
    document(["a " * 4999 + "a"]),
    document([" ".join(["zz"] * 5000)]),
    document([" ".join([ALPHABET[index % len(ALPHABET)] for index in range(5000)])]),
    document(["a" * 5000 + " " + "a" * 4999]),
])
suite.random_cases(lambda rng, count: document([
    "".join(rng.choice(ALPHABET + "    ") for _ in range(rng.randint(1, scale)))
    for scale in [rng.choice([10, 60, 300, 2000, MAX_LINE])]
    for _ in range(rng.randint(1, MAX_TESTS))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    strings = []
    for size in range(1, 5):
        for code in itertools.product("ab ", repeat=size):
            strings.append("".join(code))
    for index in range(0, len(strings), 100):
        yield f"g{index:03d}", document(strings[index:index + 100])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_tests_max_length", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_distinct_tokens", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n   a   b  \n",
    document(["  leading", "trailing  ", "  both  "]),
    document(["a\tb", "a \t b"]),
    "2\n a b \n \n",
])
suite.add_many("11_state", [
    document(["a b"] * 50 + ["b a"] * 50),
    document(["x"] * 100),
    document(["ab", "ba"] * 50),
])
suite.add_many("12_numeric", [
    document(["q"] * 100),
    document(["z" * MAX_LINE]),
    document(["A" * (MAX_LINE - 1) + " a"]),
])
suite.add("13_long_run", "max_line_repeated", LONG_RUN_INPUT, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\nhello world", raw=True)
suite.add("15_envelope", "crlf", "2\r\nnow do it now\r\na b\r\n", raw=True)
suite.add("15_envelope", "tabs", "1\nnow\tdo\tit\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n a b   \n", raw=True)
suite.skip("16_recursion", "no recursion is involved; the words of a line are scanned once")
suite.add("17_memory", "largest_token_set", MEMORY_INPUT, expected=MEMORY_EXPECTED)
suite.skip("18_precision", "the answer is an exact integer count; no arithmetic is performed")
suite.add_many("19_collision", [
    document([" ".join(["a" * 20 + ALPHABET[index % len(ALPHABET)] for index in range(200)])]),
    document([" ".join([ALPHABET[index % len(ALPHABET)] + "b" * 20 for index in range(200)])]),
    document([" ".join(["ab" * 50 + ALPHABET[index % len(ALPHABET)] for index in range(100)])]),
])
suite.add_many("20_heuristic_trap", [
    document(["A a"]),
    document(["ab ba abc cba"]),
    document(["Ab aB AB ab"]),
    document(["aa aaa aaaa aa"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
