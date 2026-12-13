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

SAMPLE = "14 abcab\n1000 abcde\n1000000000 z\n1 zzzzz\n-1 *\n"


def border_table(s):
    table = [0] * len(s)
    for i in range(1, len(s)):
        b = table[i - 1]
        while b > 0 and s[i] != s[b]:
            b = table[b - 1]
        if s[i] == s[b]:
            b += 1
        table[i] = b
    return table


def formula(k, s):
    n = len(s)
    if k < n:
        return 0
    period = n - border_table(s)[-1]
    return 1 + (k - n) // period


def occurrences(text, pattern):
    total = 0
    start = text.find(pattern)
    while start >= 0:
        total += 1
        start = text.find(pattern, start + 1)
    return total


def brute(k, s):
    best = 0
    for characters in itertools.product(sorted(set(s)), repeat=k):
        best = max(best, occurrences("".join(characters), s))
    return best


for length in range(1, 5):
    for characters in itertools.product("ab", repeat=length):
        s = "".join(characters)
        for k in range(1, 9):
            assert formula(k, s) == brute(k, s), (k, s)


def oracle(text):
    tokens = text.split()
    lines = []
    index = 0
    while index + 1 < len(tokens):
        k = int(tokens[index])
        s = tokens[index + 1]
        index += 2
        if k == -1 and s == "*":
            break
        lines.append(str(formula(k, s)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n200\n1000000000\n0\n"


def document(pairs):
    return "".join(f"{k} {s}\n" for k, s in pairs) + "-1 *\n"


generator = random.Random(20261210)
FULL = 1000000
MAX_INPUT = document([(1000000000, "".join(generator.choice("abc") for _ in range(FULL)))
                      for _ in range(5)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000000000, "z") for _ in range(2000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FILRTEST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, "a")]),
    document([(1, "ab")]),
    document([(2, "ab")]),
    document([(3, "a")]),
])
suite.add_many("03_boundary", [
    document([(5, "abcab")]),
    document([(7, "abcab")]),
    document([(8, "abcab")]),
    document([(999999, "a" * FULL)]),
    document([(FULL, "a" * FULL)]),
    document([(FULL + 1, "a" * FULL)]),
])
suite.add_many("04_structured", [
    document([(1000000000, "ab" * 500000)]),
    document([(1000000000, "abc" * 333333)]),
    document([(987654321, "zyxwvutsrqponmlkjihgfedcba")]),
])
suite.add_many("05_adversarial", [
    document([(1000000000, "a" * 999999 + "b")]),
    document([(999999999, "a" * 500000 + "b" * 500000)]),
    document([(1000000000, "ab" * 499999 + "ac")]),
])

suite.random_cases(lambda rng, count: document([
    (rng.choice([rng.randint(1, 100), rng.randint(1, 1000000000), rng.randint(1, 100000)]),
     "".join(rng.choice(rng.choice(["a", "ab", "abc", "abcd"]))
             for _ in range(rng.randint(1, 40))))
    for _ in range(count)]),
    seeds=32, per_seed=6)


def exhaustive_blocks():
    pairs = []
    for length in range(1, 5):
        for characters in itertools.product("ab", repeat=length):
            s = "".join(characters)
            for k in range(1, 9):
                pairs.append((k, s))
    for start in range(0, len(pairs), 20):
        yield f"g{start:03d}", document(pairs[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_million_strings", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_thousand_maxima", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 14   abcab \n 1000 abcde \n -1 * \n",
    "14\tabcab\r\n1000\tabcde\r\n-1\t*\r\n",
])
suite.add_many("11_state", [
    document([(14, "abcab"), (13, "abcab"), (14, "abcab")]),
    document([(100, "aaaa"), (100, "aaab")]),
])
suite.add("12_numeric", "long_single_letter", document([(1000000000, "z" * FULL)]))
suite.add("13_long_run", "ten_max_cases",
          document([(1000000000 - index, "ab" * 500000) for index in range(10)]))
suite.add("14_extreme", "combined_maxima", document([(1000000000, "a" * FULL)]))
suite.add("15_envelope", "no_final_newline", "14 abcab\n-1 *", raw=True)
suite.add("15_envelope", "tabs_crlf", "14\tabcab\r\n-1\t*\r\n")
suite.skip("16_recursion", "the prefix function is a single iterative loop")
suite.skip("17_memory", "two arrays of one million entries are the whole state")
suite.skip("18_precision", "all values are integers below 10^9, exact in 64 bits")
suite.skip("19_collision", "no hashing is used; characters are compared directly")
suite.skip("20_heuristic_trap", "the period formula is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
