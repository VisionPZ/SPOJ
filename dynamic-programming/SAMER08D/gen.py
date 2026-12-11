#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = ("3\nlovxxelyxxxxx\nxxxxxxxlovely\n"
          "1\nlovxxelyxxxxx\nxxxxxxxlovely\n"
          "3\nlovxxxelxyxxxx\nxxxlovelyxxxxxxx\n"
          "4\nlovxxxelyxxx\nxxxxxxlovely\n0\n")

MEMO = {}


def solve(k, a, b):
    key = (k, a, b)
    if key in MEMO:
        return MEMO[key]
    n, m = len(a), len(b)
    width = m + 1
    dp = [0] * ((n + 1) * width)
    match = [0] * ((n + 1) * width)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            index = i * width + j
            diagonal = (i - 1) * width + (j - 1)
            match[index] = match[diagonal] + 1 if a[i - 1] == b[j - 1] else 0
            best = max(dp[(i - 1) * width + j], dp[i * width + j - 1])
            if match[index] >= k:
                best = max(best, dp[(i - k) * width + (j - k)] + k)
                if match[index] > k:
                    best = max(best, dp[diagonal] + 1)
            dp[index] = best
    MEMO[key] = dp[n * width + m]
    return MEMO[key]


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        k = int(tokens[position])
        position += 1
        if k == 0:
            break
        first = tokens[position]
        second = tokens[position + 1]
        position += 2
        lines.append(str(solve(k, first, second)))
    return "\n".join(lines) + "\n"


def brute(k, a, b):
    n, m = len(a), len(b)

    @lru_cache(maxsize=None)
    def best(i, j):
        result = 0
        for x in range(i, n):
            for y in range(j, m):
                length = 0
                while x + length < n and y + length < m and a[x + length] == b[y + length]:
                    length += 1
                    if length >= k:
                        result = max(result, length + best(x + length, y + length))
        return result

    return best(0, 0)


assert oracle(SAMPLE) == "6\n7\n10\n0\n"
for trial in range(200):
    generator = random.Random(9100 + trial)
    k = generator.randint(1, 3)
    a = "".join(generator.choice("ab") for _ in range(generator.randint(1, 6)))
    b = "".join(generator.choice("ab") for _ in range(generator.randint(1, 6)))
    assert solve(k, a, b) == brute(k, a, b), (k, a, b)


def document(cases):
    lines = []
    for k, a, b in cases:
        lines.extend([str(k), a, b])
    lines.append("0")
    return "\n".join(lines) + "\n"


MAX_CASES = 20
generator = random.Random(20261212)
MAX_BLOCK = []
for _ in range(MAX_CASES):
    k = generator.randint(1, 100)
    a = "".join(generator.choice("acgt") for _ in range(1000))
    b = "".join(generator.choice("acgt") for _ in range(1000))
    MAX_BLOCK.append((k, a, b))
MAX_INPUT = document(MAX_BLOCK)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, "a" * 1000, "a" * 1000)] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SAMER08D", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(100, "a", "b")]),
    document([(1, "a", "a")]),
    document([(1, "ab", "ba")]),
    document([(2, "ab", "ab")]),
])
suite.add_many("03_boundary", [
    document([(1, "z", "z")]),
    document([(100, "a" * 99, "a" * 99)]),
    document([(100, "a" * 100, "a" * 100)]),
    document([(1, "abcdefghij" * 100, "abcdefghij" * 100)]),
])
suite.add_many("04_structured", [
    document([(2, "abcdefghij" * 20, "jihgfedcba" * 20)]),
    document([(3, "a" * 300, "a" * 300)]),
    document([(2, "ab" * 150, "ba" * 150)]),
    document([(4, "abcabcabcabc" * 25, "abcabcabcabc" * 25)]),
])
suite.add_many("05_adversarial", [
    document([(50, "a" * 1000, "a" * 1000)]),
    document([(2, "ab" * 500, "ba" * 500)]),
    document([(1, "a" * 1000, "a" * 1000)]),
])
suite.random_cases(lambda rng, count: document([
    (rng.randint(1, 6),
     "".join(rng.choice("abcd"[: rng.randint(2, 4)]) for _ in range(rng.randint(1, 40))),
     "".join(rng.choice("abcd"[: rng.randint(2, 4)]) for _ in range(rng.randint(1, 40))))
    for _ in range(count)]), seeds=32, per_seed=5)


def exhaustive_blocks():
    words = [""]
    for length in range(1, 4):
        words.extend("".join(pick) for pick in __import__("itertools").product("ab", repeat=length))
    cases = []
    for k in (1, 2, 3):
        for first in words:
            for second in words:
                if first and second:
                    cases.append((k, first, second))
    for index in range(0, len(cases), 12):
        yield f"g{index:04d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \nlovxxelyxxxxx\nxxxxxxxlovely\n 0 \n",
    "3\r\nlovxxelyxxxxx\r\nxxxxxxxlovely\r\n0\r\n",
])
suite.add_many("11_state", [
    document([(2, "abab", "baba"), (2, "abab", "baba")]),
    document([(2, "abab", "baba"), (3, "abab", "baba"), (2, "abab", "baba")]),
])
suite.add("12_numeric", "length_extremes",
         document([(100, "a", "a"), (1, "a" * 1000, "a" * 1000)]))
suite.add("13_long_run", "repeat_max_case",
         document([(2, "ab" * 500, "ba" * 500)] * 5))
suite.add("14_extreme", "combined_maxima",
         document([(100, "a" * 1000, "a" * 1000), (1, "a" * 1000, "a" * 1000)]))
suite.add("15_envelope", "no_final_newline", "2\nabcd\nabxd\n0", raw=True)
suite.add("15_envelope", "tab_before_k", "\t2\nabcd\nabxd\n0\n")
suite.skip("16_recursion", "the DP is a table filled by nested loops, with no recursion")
suite.skip("17_memory", "two 1001 by 1001 integer tables bound the whole state")
suite.skip("18_precision", "lengths are small integers compared exactly, never rounded")
suite.skip("19_collision", "no hashing or keyed container is used in the DP")
suite.add("20_heuristic_trap", "plain_lcs_overestimates", document([(2, "abcd", "abxd")]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
