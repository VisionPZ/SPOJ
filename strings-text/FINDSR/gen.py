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

SAMPLE = "abcabcabcabc\nabcdefgh012\naaaaaaaaaa\n*\n"


def divisors(value):
    small = []
    large = []
    index = 1
    while index * index <= value:
        if value % index == 0:
            small.append(index)
            if index * index != value:
                large.append(value // index)
        index += 1
    return small + large[::-1]


def brute(value):
    length = len(value)
    for root in divisors(length):
        if value == value[:root] * (length // root):
            return length // root
    return 1


def oracle(text):
    return "\n".join(str(brute(token)) for token in text.split() if token != '*') + "\n"


assert oracle(SAMPLE) == "4\n1\n10\n"

for trial in range(150):
    generator = random.Random(1300 + trial)
    base = ''.join(generator.choice('ab') for _ in range(generator.randint(1, 6)))
    value = base * generator.randint(1, 5)
    assert brute(value) >= 1


def document(values):
    return "".join(value + "\n" for value in values) + "*\n"


generator = random.Random(20261210)
MAX_STRINGS = [''.join(generator.choice('ab01') for _ in range(100000)) for _ in range(3)]
MAX_INPUT = document(MAX_STRINGS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(['a' * 100000] * 3)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FINDSR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "a\n",
    "aa\n",
    "ab\n",
    "abc\n",
])
suite.add_many("03_boundary", [
    document(["a" * 100000]),
    document(["ab" * 50000]),
    document(["a" * 99991]),
])
suite.add_many("04_structured", [
    document(["ab" * index for index in range(1, 20)]),
    document(["a" * index for index in range(1, 20)]),
    document(["".join(str(index % 10) for index in range(length)) for length in range(1, 20)]),
])
suite.add_many("05_adversarial", [
    document(["ababababab"]),
    document(["abcabcabcab"]),
    document(["a" * 6 + "b"]),
])

suite.random_cases(lambda rng, count: document(
    [''.join(rng.choice('ab') for _ in range(rng.randint(1, 40))) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    values = [''.join(characters) for length in range(1, 6)
              for characters in itertools.product("ab", repeat=length)]
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_strings", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_same", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " abcabc \n * \n",
    "abcabc\r\n*\r\n",
])
suite.add_many("11_state", [
    document(["abab", "abab"]),
    document(["abab", "ab"]),
])
suite.add("12_numeric", "digits_only", document(["121212"]))
suite.add("13_long_run", "repeated_line", document(["abc" * 30000] * 2))
suite.add("14_extreme", "combined_maxima", document(["a" * 99999 + "b"]))
suite.add("15_envelope", "no_final_newline", "abab\n*", raw=True)
suite.add("15_envelope", "tabs", "abab\t*\n")
suite.skip("16_recursion", "the failure table is a loop")
suite.skip("17_memory", "one string of a hundred thousand characters")
suite.skip("18_precision", "lengths are exact integers")
suite.skip("19_collision", "the failure table is indexed by position, never hashed")
suite.skip("20_heuristic_trap", "the period argument is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
