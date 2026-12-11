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

SAMPLE = "apple peach\nananas banana\npear peach\n"


def lcs_length(first, second):
    previous = [0] * (len(second) + 1)
    for i in range(1, len(first) + 1):
        current = [0] * (len(second) + 1)
        for j in range(1, len(second) + 1):
            if first[i - 1] == second[j - 1]:
                current[j] = previous[j - 1] + 1
            else:
                current[j] = max(previous[j], current[j - 1])
        previous = current
    return previous[len(second)]


def is_subsequence(needle, haystack):
    position = 0
    for character in haystack:
        if position < len(needle) and needle[position] == character:
            position += 1
    return position == len(needle)


def shortest_common(first, second, prefer_first=True):
    i, j = 0, 0
    pieces = []
    while i < len(first) and j < len(second):
        if first[i] == second[j]:
            pieces.append(first[i])
            i += 1
            j += 1
        elif lcs_length(first[i:], second[j + 1:]) > lcs_length(first[i + 1:], second[j:]):
            pieces.append(second[j])
            j += 1
        else:
            pieces.append(first[i])
            i += 1
    pieces.append(first[i:])
    pieces.append(second[j:])
    return "".join(pieces)


def oracle(text):
    lines = []
    for line in text.splitlines():
        if not line.strip():
            continue
        first, second = line.split()
        lines.append(shortest_common(first, second))
    return "\n".join(lines) + "\n"


assert all(
    len(candidate) == len(a) + len(b) - lcs_length(a, b)
    and is_subsequence(a, candidate) and is_subsequence(b, candidate)
    for a, b in (("apple", "peach"), ("ananas", "banana"), ("pear", "peach"))
    for candidate in [shortest_common(a, b)])

for trial in range(150):
    generator = random.Random(4600 + trial)
    first = ''.join(generator.choice('ab') for _ in range(generator.randint(1, 10)))
    second = ''.join(generator.choice('ab') for _ in range(generator.randint(1, 10)))
    result = shortest_common(first, second)
    assert len(result) == len(first) + len(second) - lcs_length(first, second)
    assert is_subsequence(first, result) and is_subsequence(second, result)


def document(pairs):
    return "".join(f"{a} {b}\n" for a, b in pairs)


generator = random.Random(20261210)
MAX_PAIRS = [(''.join(generator.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(100)),
              ''.join(generator.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(100)))
             for _ in range(20)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("ab" * 50, "ba" * 49 + "b")])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADFRUITS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "a b\n",
    "a a\n",
    "ab ba\n",
    "abc cba\n",
    "abcd dcba\n",
])
suite.add_many("03_boundary", [
    document([("a" * 100, "a" * 100)]),
    document([("a" * 100, "b" * 100)]),
    document([("ab" * 50, "ba" * 50)]),
])
suite.add_many("04_structured", [
    document([("abcdefghij", "jihgfedcba")]),
    document([("aaaa", "aaaa")]),
    document([("abcde", "ace")]),
])
suite.add_many("05_adversarial", [
    document([("ba", "ab")]),
    document([("aab", "abb")]),
    document([("xyz", "xyz")]),
])

suite.random_cases(lambda rng, count: document(
    [(''.join(rng.choice('abc') for _ in range(rng.randint(1, 20))),
      ''.join(rng.choice('abc') for _ in range(rng.randint(1, 20)))) for _ in range(3)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(a, b) for a in ('a', 'ab', 'abab', 'aab')
             for b in ('a', 'ba', 'baba', 'bba')]
    for index in range(0, len(pairs), 8):
        yield f"g{index:03d}", document(pairs[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_long_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "crossing_long", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  apple   peach \n",
    "apple\tpeach\n",
])
suite.add_many("11_state", [
    "ab ba\nab ba\n",
    "ab ba\nba ab\n",
])
suite.add("12_numeric", "single_characters", "a b\na a\nb a\n")
suite.add("13_long_run", "single_pair", document([("x" * 100, "y" * 100)]))
suite.add("14_extreme", "combined_maxima", document([("z" * 100, "a" * 100)] * 5))
suite.add("15_envelope", "no_final_newline", "apple peach", raw=True)
suite.add("15_envelope", "tabs", "pear\tpeach\n")
suite.skip("16_recursion", "the LCS table is filled and backtracked iteratively")
suite.skip("17_memory", "two rows of at most a hundred entries in the table, plus strings")
suite.skip("18_precision", "lengths are exact integers")
suite.skip("19_collision", "the table is indexed by position, never hashed")
suite.skip("20_heuristic_trap", "the LCS backtrack is exact, so the supersequence is shortest")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
