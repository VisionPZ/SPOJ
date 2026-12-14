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

SAMPLE = "3\na a\nab ba\npraveen praveen\n"
MAX_LEN = 100000
MAX_TESTS = 100


def commutes(a, b):
    return a + b == b + a


def oracle(text):
    tokens = text.split()
    position = 1
    answers = []
    for _ in range(int(tokens[0])):
        a = tokens[position]
        b = tokens[position + 1]
        position += 2
        answers.append("YES" if commutes(a, b) else "NO")
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "YES\nNO\nYES\n"


def brute(a, b, limit=12):
    return any(a * n == b * m
               for n in range(1, limit + 1) for m in range(1, limit + 1))


for trial in range(300):
    checker = random.Random(9000 + trial)
    a = "".join(checker.choice("ab") for _ in range(checker.randint(1, 4)))
    b = "".join(checker.choice("ab") for _ in range(checker.randint(1, 4)))
    assert commutes(a, b) == brute(a, b), (a, b)


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


MAX_INPUT = document([("ab" * (MAX_LEN // 2), "ba" * (MAX_LEN // 2))] * MAX_TESTS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
EXTREME_INPUT = document([("ba" * (MAX_LEN // 2), "ba" * (MAX_LEN // 2))] * MAX_TESTS)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)
MAX_OUTPUT = document([("a", "a")] * MAX_TESTS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
MEMORY_INPUT = document([("m" * 20000, "m" * 20000)] * MAX_TESTS)
MEMORY_EXPECTED = oracle(MEMORY_INPUT)
LONG_RUN_INPUT = document([("a" * 10000, "a" * 10000)] * MAX_TESTS)
LONG_RUN_EXPECTED = oracle(LONG_RUN_INPUT)

suite = Suite("IITKWPCJ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\na a\n",
    "1\na b\n",
    "1\naa a\n",
    "1\na aa\n",
    "1\nz z\n",
])
suite.add_many("03_boundary", [
    document([("c", "c")]),
    document([("a" * MAX_LEN, "a" * MAX_LEN)]),
    document([("b", "b")] * MAX_TESTS),
    document([("z" * MAX_LEN, "z" * (MAX_LEN - 1))]),
    document([("a" * (MAX_LEN - 1), "a" * MAX_LEN)]),
])
suite.add_many("04_structured", [
    document([("a", "a"), ("ab", "ab"), ("abc", "abc")]),
    document([("ab", "ba"), ("abc", "cba")]),
    document([("ab" * 25000, "ab" * 25000)]),
    document([("aa", "aa")] * 10),
    document([("abc", "abcabc"), ("abcabc", "abc")]),
])
suite.add_many("05_adversarial", [
    document([("a" * MAX_LEN, "a" * (MAX_LEN - 1) + "b")]),
    document([("ab" * 50000, "ab" * 49999 + "a")]),
    document([("a" * MAX_LEN, "a" * (MAX_LEN // 2))]),
    document([("ab" * 25000 + "ba" * 25000, "ba" * 25000 + "ab" * 25000)]),
])
suite.random_cases(lambda rng, _count: document([
    (
        "".join(rng.choice("ab") for _ in range(rng.randint(1, 5))) * rng.randint(1, 4),
        "".join(rng.choice("ab") for _ in range(rng.randint(1, 5))) * rng.randint(1, 4),
    ) if rng.random() < 0.5 else (
        "".join(rng.choice("abc") for _ in range(rng.randint(1, 20))),
        "".join(rng.choice("abc") for _ in range(rng.randint(1, 20))),
    )
    for _ in range(rng.randint(1, 30))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    strings = []
    for size in range(1, 4):
        for code in itertools.product("ab", repeat=size):
            strings.append("".join(code))
    pairs = [(a, b) for a in strings for b in strings]
    for index in range(0, len(pairs), 25):
        yield f"g{index:03d}", document(pairs[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_tests_max_length", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_yes_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n  a   a \n",
    "2\n\ta\ta\nab\tba\n",
    "1\r\na a\r\n",
    "3 a a ab ba praveen praveen\n",
    "1\na a   \n",
])
suite.add_many("11_state", [
    document([("ab", "ba")] * 3),
    document([("a" * MAX_LEN, "a" * MAX_LEN), ("b" * MAX_LEN, "b" * MAX_LEN)]),
    document([("ab", "ab"), ("ba", "ba")] * 50),
])
suite.add_many("12_numeric", [
    document([("z" * MAX_LEN, "z" * MAX_LEN)]),
    document([("z" * (MAX_LEN - 1), "z" * MAX_LEN)]),
    document([("a", "a" * MAX_LEN)]),
])
suite.add("13_long_run", "max_tests_repeated_run", LONG_RUN_INPUT, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\na a", raw=True)
suite.add("15_envelope", "tabs", "1\nab\tab\n")
suite.add("15_envelope", "crlf", "1\r\nab ba\r\n")
suite.add("15_envelope", "trailing_spaces", "1\na b   ")
suite.skip("16_recursion", "the check is two concatenations and one comparison, with no recursion")
suite.add("17_memory", "largest_allocation", MEMORY_INPUT, expected=MEMORY_EXPECTED)
suite.skip("18_precision", "no arithmetic is involved; the comparison is exact byte equality")
suite.add_many("19_collision", [
    document([("a" * 50000 + "b" * 50000, "b" * 50000 + "a" * 50000)]),
    document([("xy" * 25000 + "yx" * 25000, "yx" * 25000 + "xy" * 25000)]),
    document([("ab" * 50000, "ba" * 50000)]),
])
suite.add_many("20_heuristic_trap", [
    document([("abab", "ab")]),
    document([("ab", "abab")]),
    document([("abcabc", "abcabcabc")]),
    document([("abab", "ababab")]),
    document([("aab", "aabaab")]),
    document([("ab", "aba")]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
