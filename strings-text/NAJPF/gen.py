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

SAMPLE = "3\nababab ab\naaaaa bbb\naafafaasf aaf\n"


def positions(text, pattern):
    found = []
    start = text.find(pattern)
    while start >= 0:
        found.append(start + 1)
        start = text.find(pattern, start + 1)
    return found


def oracle(text):
    tokens = text.split()
    lines = []
    first = True
    for index in range(int(tokens[0])):
        haystack, needle = tokens[1 + 2 * index], tokens[2 + 2 * index]
        found = positions(haystack, needle)
        if not first:
            lines.append("")
        first = False
        if found:
            lines.append(str(len(found)))
            lines.append(" ".join(map(str, found)))
        else:
            lines.append("Not Found")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n1 3 5\n\nNot Found\n\n1\n1\n"

for length in range(1, 7):
    for characters in itertools.product('ab', repeat=length):
        haystack = ''.join(characters)
        for pattern_length in range(1, length + 1):
            for pattern_characters in itertools.product('ab', repeat=pattern_length):
                needle = ''.join(pattern_characters)
                naive = [start + 1 for start in range(length - pattern_length + 1)
                         if haystack[start:start + pattern_length] == needle]
                assert positions(haystack, needle) == naive, (haystack, needle)


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{haystack} {needle}\n" for haystack, needle in pairs)


generator = random.Random(20261210)
MAX_PAIRS = [(''.join(generator.choice('abc') for _ in range(1000000)),
             ''.join(generator.choice('abc') for _ in range(8))) for _ in range(5)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([('b' * 1000000, 'b')])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NAJPF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a", "a")]),
    document([("a", "b")]),
    document([("ab", "a")]),
    document([("aa", "aa")]),
])
suite.add_many("03_boundary", [
    document([("a" * 1000000, "a" * 1000000)]),
    document([("a" * 100000, "a")]),
    document([("a" * 1000000, "b")]),
])
suite.add_many("04_structured", [
    document([("ab" * 500000, "ab")]),
    document([("ab" * 500000, "ba")]),
    document([("abc" * 333333, "abcabc")]),
])
suite.add_many("05_adversarial", [
    document([("a" * 999999 + "b", "a" * 5000 + "b")]),
    document([("a" * 1000000, "a" * 999)]),
    document([("aaab" * 250000, "aab")]),
])

suite.random_cases(lambda rng, count: document([
    (''.join(rng.choice('ab') for _ in range(rng.randint(1, 40))),
     ''.join(rng.choice('ab') for _ in range(rng.randint(1, 5)))) for _ in range(3)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = []
    for haystack in ('a', 'ab', 'aa', 'aba', 'aab'):
        for needle in ('a', 'b', 'ab', 'aa', 'ba'):
            pairs.append((haystack, needle))
    for start in range(0, len(pairs), 6):
        yield f"g{start:03d}", document(pairs[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_million_texts", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million_positions", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n ab  ab \n",
    "1\r\nab ab\r\n",
])
suite.add_many("11_state", [
    document([("ab", "a"), ("ab", "a")]),
    document([("ab", "a"), ("ba", "b"), ("ab", "a")]),
])
suite.add("12_numeric", "single_character",
          document([("z" * 100000, "z")]))
suite.add("13_long_run", "many_matches",
          document([("ab" * 50000, "ab")] * 2))
suite.add("14_extreme", "combined_maxima",
          document([("a" * 100000, "a"), ("a" * 100000, "aa")]))
suite.add("15_envelope", "no_final_newline", "1\nab a", raw=True)
suite.add("15_envelope", "tabs", "1\nab\ta\n")
suite.skip("16_recursion", "the border table is filled iteratively")
suite.skip("17_memory", "one million character buffers and a border table")
suite.skip("18_precision", "positions are exact integer indices")
suite.skip("19_collision", "no hashing is used; KMP compares characters directly")
suite.skip("20_heuristic_trap", "KMP never backtracks the text, so no heuristic can be trapped")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
