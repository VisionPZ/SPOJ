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

SAMPLE = "1\nzaaxbaacbaa\n11\n1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n11\n"


def z_values(s):
    n = len(s)
    z = [0] * n
    z[0] = n
    left = 0
    right = 0
    for i in range(1, n):
        if i < right:
            z[i] = min(right - i, z[i - left])
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] > right:
            left, right = i, i + z[i]
    return z


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        s = tokens[position]
        position += 1
        z = z_values(s[::-1])
        n = len(s)
        count = int(tokens[position])
        position += 1
        for _ in range(count):
            x = int(tokens[position])
            position += 1
            lines.append(str(z[n - x]))
    return "\n".join(lines) + "\n"


def brute(s, i):
    n = len(s)
    best = 0
    for k in range(1, i + 1):
        if s[n - k:] == s[i - k:i]:
            best = k
    return best


for length in range(1, 7):
    for characters in itertools.product("ab", repeat=length):
        candidate = "".join(characters)
        z = z_values(candidate[::-1])
        for i in range(1, length + 1):
            assert z[length - i] == brute(candidate, i), (candidate, i)

assert oracle(SAMPLE) == "0\n1\n2\n0\n0\n1\n3\n0\n0\n1\n11\n"


def document(tests):
    text = f"{len(tests)}\n"
    for s, queries in tests:
        text += s + "\n" + f"{len(queries)}\n"
        text += "".join(f"{query}\n" for query in queries)
    return text


generator = random.Random(20261210)
MAX_STRING = "".join(generator.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1000000))
MAX_QUERIES = [generator.randint(1, 1000000) for _ in range(100000)]
MAX_INPUT = document([(MAX_STRING, MAX_QUERIES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("a" * 1000000, [1000000] * 100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("QUERYSTR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a", [1])]),
    document([("ab", [1, 2])]),
    document([("aa", [1, 2])]),
    document([("aba", [1, 2, 3])]),
])
suite.add_many("03_boundary", [
    document([("a" * 1000000, [1, 1000000])]),
    document([("a" * 999999 + "b", [1, 999999, 1000000])]),
    document([(MAX_STRING, [1, 1000000])]),
    document([("z", [1])]),
])
suite.add_many("04_structured", [
    document([("ab" * 500000, [1, 2, 3, 500000, 999999, 1000000])]),
    document([("abc" * 333333 + "a", [1, 3, 6, 999999, 1000000])]),
    document([("a" * 500000 + "b" * 500000, [1, 500000, 500001, 1000000])]),
    document([("zyxwvuts" * 125000, [8, 16, 999999])]),
])
suite.add_many("05_adversarial", [
    document([("a" * 999999 + "b", [1, 500000, 999999, 1000000])]),
    document([("ab" * 499999 + "aa", [2, 4, 500000, 999998, 1000000])]),
    document([("aab" * 333333 + "a", [2, 3, 5, 999999])]),
])


def random_block(rng, count):
    tests = []
    for _ in range(3):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(1, 40)))
        queries = [rng.randint(1, len(s)) for _ in range(rng.randint(1, 10))]
        tests.append((s, queries))
    return document(tests)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    tests = []
    for length in range(1, 6):
        for characters in itertools.product("ab", repeat=length):
            s = "".join(characters)
            tests.append((s, list(range(1, length + 1))))
    for start in range(0, len(tests), 6):
        yield f"g{start:03d}", document(tests[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "one_million_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n ab \n 3 \n 1 \n 2 \n 2 \n",
    "1\r\naba\r\n3\r\n1\r\n2\r\n3\r\n",
    "1\nabcabc\n3\n1\t2\t6\n",
])
suite.add_many("11_state", [
    document([("a" * 1000, [1, 1000]), ("b", [1])]),
    document([("b", [1]), ("a" * 1000, [1, 1000])]),
    document([("ab" * 500, [1000]), ("ab" * 500, [1000])]),
])
suite.add("12_numeric", "largest_positions",
          document([("a" * 1000000, [1000000] * 3)]))
suite.add("13_long_run", "periodic_runs",
          document([("ab" * 500000, [1000000] * 10)]))
suite.add("14_extreme", "combined_maxima",
          document([(MAX_STRING, [1000000] * 100000)]))
suite.add("15_envelope", "no_final_newline", "1\naba\n3\n1\n2\n3", raw=True)
suite.add("15_envelope", "tabs", "1\naba\n3\n1\t2\t3\n")
suite.skip("16_recursion", "the Z algorithm scans iteratively with no recursion at all")
suite.skip("17_memory", "the Z table is the only large allocation, 4 MB of ints")
suite.skip("18_precision", "all arithmetic is exact integer indexing, no rounding")
suite.skip("19_collision", "Z comparison is character by character with no hashing")
suite.add("20_heuristic_trap", "prefix_border_confusion",
          document([("abcabc", [1, 2, 3, 4, 5, 6]), ("aabaa", [1, 2, 3, 4, 5])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
