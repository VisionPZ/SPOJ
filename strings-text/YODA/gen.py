#!/usr/bin/env python3
import itertools
import math
import random
import sys
from pathlib import Path

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "A man, a plan, a canal, Panama!\narD,R!A\nB.a.C1/\n12[';. =1\n"
MAXLINE = 200000
LIMIT = 4 * 10**18


def lines_of(text):
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()
    return parts


def letter_counts(line):
    counts = [0] * 26
    for ch in line:
        if "a" <= ch <= "z":
            counts[ord(ch) - 97] += 1
        elif "A" <= ch <= "Z":
            counts[ord(ch) - 65] += 1
    return counts


def formula(line):
    counts = letter_counts(line)
    if sum(count % 2 for count in counts) > 1:
        return 0
    remaining = sum(counts) // 2
    result = 1
    for count in counts:
        half = count // 2
        if half:
            result *= math.comb(remaining, half)
            remaining -= half
    return result


def brute(line):
    chars = sorted(ch.lower() for ch in line if ch.isascii() and ch.isalpha())
    palindromes = 0
    for perm in set(itertools.permutations(chars)):
        if perm == perm[::-1]:
            palindromes += 1
    return palindromes


def oracle(text):
    return "".join(f"{formula(line)}\n" for line in lines_of(text))


assert oracle(SAMPLE) == "15120\n2\n0\n1\n"

for trial in range(150):
    generator = random.Random(7300 + trial)
    pool = "aAbBcC xX!1"
    line = "".join(generator.choice(pool) for _ in range(generator.randint(0, 7)))
    assert formula(line) == brute(line), line


def document(lines):
    return "".join(line + "\n" for line in lines)


BIG_LINE = "a" * 44 + "b" * 26 + "c" * 18
MAX_INPUT = "a" * MAXLINE + "\n" + "b" * 99999 + "c" * 100000 + "a" + "\n"
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([BIG_LINE] * 400)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("YODA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "",
    "\n",
    "a\n",
    "ab\n",
    "aa\n",
    "aba\n",
    "abc\n",
    "!!\n",
    "12[;. =1\n",
])
suite.add_many("03_boundary", [
    "a" * MAXLINE + "\n",
    "a" * (MAXLINE - 1) + "\n",
    "a" * (MAXLINE // 2) + "b" * (MAXLINE // 2 - 1) + "c" + "\n",
    "a" * 44 + "b" * 26 + "c" * 18 + "\n",
    "a" * 45 + "b" * 26 + "c" * 18 + "\n",
    "z\n",
])
suite.add_many("04_structured", [
    "z" * 100 + "\n",
    "".join(chr(ord("a") + index % 26) for index in range(200)) + "\n",
    "abcdefghijklmnopqrstuvwxyz\n",
    "zyxwvutsrqponmlkjihgfedcba\n",
    "AaBbCcDdEe\n",
    "ab" * 50 + "\n",
    "a" * 60 + "b" * 40 + "\n",
    "aAbB" * 25 + "\n",
])
suite.add_many("05_adversarial", [
    "aabbccdde\n",
    "aabbccddee\n",
    "aab\n",
    "aabbc\n",
    "aabbcd\n",
    "aA\n",
    "aAaA\n",
    "bbbaaaaa\n",
])

suite.random_cases(lambda rng, count: document([
    "".join(rng.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789.,!?-_'\"[]();:")
            for _ in range(rng.randint(0, 30)))
    for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(4):
        for second in range(4):
            for third in range(4):
                cases.append("a" * first + "b" * second + "c" * third)
    for index in range(0, len(cases), 8):
        block = cases[index:index + 8]
        if index % 16 == 0:
            block = [" ".join(block)]
        yield f"g{index:03d}", document(block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_big_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  A man  , a plan \n",
    "\t a b a \t\n",
    "aa\r\nbb\r\n",
    "   \n",
    "a-b_c\n",
])
suite.add_many("11_state", [
    "abab\nabab\n",
    "abab\nbaba\n",
    "aabb\naabb\naabb\n",
])
suite.add_many("12_numeric", [
    "a" * 46 + "b" * 24 + "c" * 18 + "\n",
    "a" * 45 + "b" * 13 + "c" * 9 + "\n",
    "a" * 30 + "\n",
])
suite.add_many("13_long_run", [
    document(["a" * 1000] * 50),
    document(["a" * 998 + "bb" + "c"] * 50),
])
suite.add_many("14_extreme", [
    "a" * (MAXLINE - 4) + "bbcc\n",
    "a" * (MAXLINE - 2) + "bb\n",
])
suite.add("15_envelope", "no_final_newline", "aba\nab", raw=True)
suite.add_many("15_envelope", [
    "aba\t\n",
    "ab  \n",
    "aa\r\nbb\n",
])
suite.skip("16_recursion", "the solution uses no recursion; each line is one flat pass")
suite.add("17_memory", "one_max_line", "a" * MAXLINE + "bb\n")
suite.add_many("18_precision", [
    "a" * 44 + "b" * 14 + "c" * 8 + "\n",
    "a" * 43 + "b" * 14 + "c" * 8 + "\n",
    "A" * 20 + "b" * 20 + "\n",
])
suite.skip("19_collision", "no hashing is involved; letters land in a fixed 26-entry array")
suite.add_many("20_heuristic_trap", [
    "aabbcc\n",
    "aaabbb\n",
    "aaaa\n",
    "aabbccdd\n",
    "abcabc\n",
])

for case in suite.cases:
    for line in lines_of(case["text"]):
        assert formula(line) <= LIMIT, (case["name"], line[:40])

suite.max_input_bytes = max(len(case["text"].encode("utf-8")) for case in suite.cases)
suite.max_output_bytes = max(len(case["expected"].encode("utf-8")) for case in suite.cases)
report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
