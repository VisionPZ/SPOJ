#!/usr/bin/env python3
import itertools
import random
import string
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
          "Computer programmer\n"
          "mature germ romp crop\n"
          "Awaaay\n"
          "away\n"
          "internet\n"
          "web\n"
          "the terminator\n"
          "I'm rotten hater\n")


def counts_of(text):
    counts = [0] * 26
    for char in text:
        if char.isalpha():
            counts[ord(char.lower()) - ord("a")] += 1
    return counts


def smallest_palindrome(diff):
    if sum(count % 2 for count in diff) > 1:
        return None
    half = "".join(chr(ord("a") + index) * (count // 2)
                   for index, count in enumerate(diff))
    middle = "".join(chr(ord("a") + index)
                     for index, count in enumerate(diff) if count % 2)
    return half + middle + half[::-1]


def solve(first, second):
    left = counts_of(first)
    right = counts_of(second)
    if left == right:
        return "YES"
    diff = [b - a for a, b in zip(left, right)]
    if all(value >= 0 for value in diff):
        palindrome = smallest_palindrome(diff)
    elif all(value <= 0 for value in diff):
        palindrome = smallest_palindrome([-value for value in diff])
    else:
        palindrome = None
    return "NO LUCK" if palindrome is None else palindrome


def oracle(text):
    lines = text.split("\n")
    count = int(lines[0])
    position = 1
    answers = []
    for _ in range(count):
        first = lines[position]
        second = lines[position + 1]
        position += 2
        answers.append(solve(first, second))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "YES\naa\nNO LUCK\nYES\n"


def brute(diff):
    letters = []
    for index, count in enumerate(diff):
        letters.extend(chr(ord("a") + index) for _ in range(count))
    if len(letters) > 8:
        return None
    best = None
    for permutation in set(itertools.permutations(letters)):
        if permutation == permutation[::-1]:
            value = "".join(permutation)
            if best is None or value < best:
                best = value
    return best


for trial in range(300):
    generator = random.Random(9100 + trial)
    diff = [generator.randint(0, 2) for _ in range(3)]
    assert smallest_palindrome(diff) == brute(diff), diff


def document(cases):
    text = f"{len(cases)}\n"
    for first, second in cases:
        text += first + "\n" + second + "\n"
    return text


generator = random.Random(20261214)
letters = string.ascii_lowercase

max_cases = []
for index in range(100):
    first = "".join(generator.choice(letters) for _ in range(100))
    second = "".join(generator.choice(letters + " ") for _ in range(100))
    max_cases.append((first, second))
MAX_INPUT = document(max_cases)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

max_output_cases = []
for index in range(100):
    first = "".join(letters[(offset + index) % 25] for offset in range(100))
    max_output_cases.append((first, "."))
MAX_OUTPUT = document(max_output_cases)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANAGR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a", "a")]),
    document([("a", "b")]),
    document([("a", "aa")]),
    document([("ab", "a")]),
    document([("aa", "a")]),
    document([("a", "ab")]),
    document([("!", "?")]),
    document([("a!", "!a")]),
])
suite.add_many("03_boundary", [
    document([("a" * 100, "a" * 99)]),
    document([("a" * 100, "a" * 100)]),
    document([("a" * 100, "b" * 100)]),
    document([("z" * 100, ".")]),
    document([("a", "z" * 100)]),
    document([("a" * 100, "a" * 98 + "b")]),
])
suite.add_many("04_structured", [
    document([("aabbcc", "ccbbaa")]),
    document([("aaaa", "aa")]),
    document([("aabb", "ab")]),
    document([("abab", "ab")]),
    document([("a" * 100, "a" * 50)]),
])
suite.add_many("05_adversarial", [
    document([("ab", ".")]),
    document([(letters, ".")]),
    document([(letters * 2, ".")]),
    document([("az", "a")]),
    document([("az", ".")]),
    document([("zzz", "a")]),
    document([("aab", "b")]),
    document([(".", "aaz")]),
])


def random_string(rng):
    length = rng.randint(1, 100)
    pool = string.ascii_letters + " .,!?'-"
    return "".join(rng.choice(pool) for _ in range(length))


def random_block(rng, count):
    return document([(random_string(rng), random_string(rng)) for _ in range(count)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    universe = [".", "b", "bb", "c", "bc", "bbc", "cc", "bcc", "bbcc"]
    pairs = [(first, second) for first in universe for second in universe]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_palindromes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n Computer Programmer \n mature germ romp crop\t\n Awaaay\r\naway\r\n",
    "1\n!!!\n???\n",
    "1\nA b C\ncBa\n",
    "1\n  a  \n\tb\t\n",
])
suite.add_many("11_state", [
    document([("ab", "a"), ("ab", "a")]),
    document([("ab", "a"), ("a", "ab")]),
])
suite.add("12_numeric", "max_counts",
          document([("a" * 100, "a" * 50), ("a" * 99 + "b", "a" * 99)]))
suite.add("13_long_run", "whole_alphabet",
          document([("".join(letters[index % 25] for index in range(100)), ".")]))
extreme_generator = random.Random(777)
extreme_cases = []
for index in range(100):
    first = "".join(extreme_generator.choice(letters) for _ in range(100))
    pool = list(first)
    extreme_generator.shuffle(pool)
    if index % 4 == 0:
        second = "".join(pool)
    elif index % 4 == 1:
        second = "".join(pool[:50])
    elif index % 4 == 2:
        second = "".join(pool[:50]) + "zzz"
    else:
        second = "."
    extreme_cases.append((first, second))
suite.add("14_extreme", "combined_maxima", document(extreme_cases))
suite.add_many("15_envelope", [
    "1\r\nab\r\na\r\n",
    "1\r\nAwaaay\r\naway\r\n",
    "1\n  Awaaay  \n\taway\t\n",
])
suite.add("15_envelope", "no_final_newline", "1\nab\na", raw=True)
suite.skip("16_recursion", "the statement caps strings at 100 characters and the solution counts letters iteratively")
suite.skip("17_memory", "two 26-entry counters and one short answer string are the whole state")
suite.skip("18_precision", "letter counts are integers at most 100, so no rounding or long arithmetic exists")
suite.skip("19_collision", "no hashing or keyed lookup is used, only direct indexing by letter")
suite.skip("20_heuristic_trap", "the smallest palindrome is exact: sorted halves with the odd letter in the middle")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
