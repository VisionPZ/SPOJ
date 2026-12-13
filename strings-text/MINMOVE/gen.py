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

SAMPLE = "mississippi\n"


def brute_index(text):
    return min(range(len(text)), key=lambda start: text[start:] + text[:start])


def two_pointer_index(text):
    length = len(text)
    first = 0
    second = 1
    matched = 0
    while first < length and second < length and matched < length:
        left = text[(first + matched) % length]
        right = text[(second + matched) % length]
        if left == right:
            matched += 1
        elif left > right:
            first += matched + 1
            if first == second:
                first += 1
            matched = 0
        else:
            second += matched + 1
            if first == second:
                second += 1
            matched = 0
    return min(first, second)


def smallest_period(text):
    length = len(text)
    prefix = [0] * length
    for index in range(1, length):
        border = prefix[index - 1]
        while border > 0 and text[index] != text[border]:
            border = prefix[border - 1]
        if text[index] == text[border]:
            border += 1
        prefix[index] = border
    candidate = length - prefix[-1]
    return candidate if length % candidate == 0 else length


def min_rotations(text):
    if not text:
        return 0
    start = two_pointer_index(text)
    period = smallest_period(text[start:] + text[:start])
    return start % period


def oracle(text):
    tokens = text.split()
    if not tokens:
        return "0\n"
    return f"{min_rotations(tokens[0])}\n"


assert oracle(SAMPLE) == "10\n"
assert oracle("abab\n") == "0\n"
assert oracle("aaaa\n") == "0\n"
assert oracle("aabaca\n") == "5\n"
assert oracle("ba\n") == "1\n"
assert oracle("a" * 100000 + "\n") == "0\n"
assert oracle("c" * 99999 + "a\n") == "99999\n"

for length in range(1, 9):
    for mask in range(1 << length):
        word = "".join("ab"[(mask >> bit) & 1] for bit in range(length))
        assert min_rotations(word) == brute_index(word), word
for length in range(1, 7):
    for mask in range(3 ** length):
        value = mask
        letters = []
        for _ in range(length):
            letters.append("abc"[value % 3])
            value //= 3
        word = "".join(letters)
        assert min_rotations(word) == brute_index(word), word

fibonacci = ["a", "ab"]
while len(fibonacci[-1]) < 100000:
    fibonacci.append(fibonacci[-1] + fibonacci[-2])
fibonacci_word = fibonacci[-1][:100000]

generator = random.Random(20261213)
MAX_INPUT = "".join(generator.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(100000))

suite = Suite("MINMOVE", oracle, ROOT, level=2,
              max_input_bytes=100001,
              max_output_bytes=6)
suite.sample(SAMPLE)
suite.add_many("02_tiny", ["a", "z", "aa", "ab", "ba"])
suite.add_many("03_boundary", [
    "a" * 100000,
    "z" * 100000,
    "az",
    "za",
])
suite.add_many("04_structured", [
    "abcdefghijklmnopqrstuvwxyz",
    "zyxwvutsrqponmlkjihgfedcba",
    "bbbbaaaa",
    "ab" * 50,
    "ba" * 50,
    "a" * 50000 + "b" * 50000,
])
suite.add_many("05_adversarial", [
    "b" * 99999 + "a",
    "a" * 99999 + "b",
    fibonacci_word,
])


def random_string(rng, count):
    alphabet = rng.choice(["ab", "abc", "abcdefghijklmnopqrstuvwxyz"])
    if rng.random() < 0.25:
        length = rng.randint(1000, 5000)
    else:
        length = rng.randint(6, count)
    return "".join(rng.choice(alphabet) for _ in range(length))


suite.random_cases(random_string, seeds=32, per_seed=200)


def exhaustive_blocks():
    for length in range(3, 6):
        for value in range(1 << length):
            word = "".join("ab"[(value >> bit) & 1] for bit in range(length))
            yield f"l{length}_{value:03d}", word


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_random", MAX_INPUT)
suite.add("09_max_output", "last_rotation", "c" * 99999 + "a")
suite.add_many("10_format", [
    "  mississippi",
    "mississippi  ",
    "mississippi\n\n",
])
suite.add_many("11_state", [
    "abcabcabc",
    "aabaabaab",
    "baabaabaa",
])
suite.add("12_numeric", "max_index_minus_one", "b" * 99998 + "aa")
suite.add_many("13_long_run", [
    "mississippi" * 9090,
    "abc" * 33333,
])
suite.add("14_extreme", "combined_maxima", "z" * 99999 + "a")
suite.add("15_envelope", "no_final_newline", "mississippi", raw=True, expected="10\n")
suite.add("15_envelope", "tab_after_string", "mississippi\t")
suite.add("15_envelope", "carriage_return", "mississippi\r\n")
suite.add("15_envelope", "leading_blank_lines", "\n\nmississippi\n")
suite.skip("16_recursion", "the rotation scan is iterative, with no recursive call to bound")
suite.add("17_memory", "largest_table", "qwertyuiopasdfghjklzxcvbnm" * 3846 + "qwer")
suite.skip("18_precision", "the solution compares characters and integer indices, with no floating point")
suite.skip("19_collision", "no hash container is used; characters are compared directly")
suite.add("20_heuristic_trap", "first_minimum_is_wrong", "aabaca")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
