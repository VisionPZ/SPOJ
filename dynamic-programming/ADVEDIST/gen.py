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

SAMPLE = "pantera aorta\nzero zero\n* *\n"
ALPHABET = "abc"


def advanced_distance(first, second):
    n = len(first)
    m = len(second)
    width = m + 2
    table = [0] * ((n + 2) * width)
    inf = n + m
    table[0] = inf
    for i in range(n + 1):
        table[(i + 1) * width] = inf
        table[(i + 1) * width + 1] = i
    for j in range(m + 1):
        table[j + 1] = inf
        table[width + j + 1] = j
    last_in_first = [0] * 26
    codes_first = [ord(letter) - 97 for letter in first]
    codes_second = [ord(letter) - 97 for letter in second]
    for i in range(1, n + 1):
        last_in_second = 0
        row = (i + 1) * width
        previous = i * width
        character = codes_first[i - 1]
        for j in range(1, m + 1):
            i1 = last_in_first[codes_second[j - 1]]
            j1 = last_in_second
            cost = 1
            if character == codes_second[j - 1]:
                cost = 0
                last_in_second = j
            best = table[previous + j] + cost
            candidate = table[row + j] + 1
            if candidate < best:
                best = candidate
            candidate = table[previous + j + 1] + 1
            if candidate < best:
                best = candidate
            candidate = table[i1 * width + j1] + (i - i1 - 1) + 1 + (j - j1 - 1)
            if candidate < best:
                best = candidate
            table[row + j + 1] = best
        last_in_first[character] = i
    return table[(n + 1) * width + m + 1]


def brute(first, second):
    limit = max(len(first), len(second)) + 1
    seen = {first}
    frontier = [first]
    steps = 0
    while frontier:
        if second in seen:
            return steps
        following = []
        for word in frontier:
            for index in range(len(word)):
                following.append(word[:index] + word[index + 1:])
                for letter in ALPHABET:
                    following.append(word[:index] + letter + word[index + 1:])
                if index + 1 < len(word):
                    following.append(
                        word[:index] + word[index + 1] + word[index] + word[index + 2:])
            if len(word) < limit:
                for index in range(len(word) + 1):
                    for letter in ALPHABET:
                        following.append(word[:index] + letter + word[index:])
        frontier = []
        for word in following:
            if len(word) <= limit and word not in seen:
                seen.add(word)
                frontier.append(word)
        steps += 1
    return -1


for trial in range(160):
    generator = random.Random(4100 + trial)
    first = "".join(generator.choice(ALPHABET)
                    for _ in range(generator.randint(1, 4)))
    second = "".join(generator.choice(ALPHABET)
                     for _ in range(generator.randint(1, 4)))
    assert advanced_distance(first, second) == brute(first, second), (first, second)
    assert advanced_distance(first, second) == advanced_distance(second, first)


def oracle(text):
    tokens = text.split()
    lines = []
    position = 0
    while position + 1 < len(tokens):
        first = tokens[position]
        second = tokens[position + 1]
        position += 2
        if first == "*" and second == "*":
            break
        lines.append(str(advanced_distance(first, second)))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "4\n0\n"


def document(pairs):
    text = "".join(f"{first} {second}\n" for first, second in pairs)
    return text + "* *\n"


cycle = ("abcdefghijklmnopqrstuvwxyz" * 39)[:1000]
MAX_INPUT = document([
    ("a" * 1000, "a" * 1000),
    ("a" * 1000, "b" * 1000),
    ("ab" * 500, "ba" * 500),
    (cycle, cycle[::-1]),
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("a" * 1000, "b" * 1000)] * 4)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADVEDIST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a", "a")]),
    document([("a", "b")]),
    document([("ab", "a")]),
    document([("a", "ab")]),
    document([("ab", "ba")]),
])
suite.add_many("03_boundary", [
    document([("a" * 1000, "a" * 1000)]),
    document([("a", "a" * 1000)]),
    document([("a" * 1000, "a")]),
    document([("a" * 999, "a" * 1000)]),
    document([("a" * 1000, "a" * 999)]),
    document([("a" * 1000, "b")]),
])
suite.add_many("04_structured", [
    document([(cycle, cycle)]),
    document([(cycle, cycle[::-1])]),
    document([("aabb" * 250, "bbaa" * 250)]),
    document([("a" * 500 + "b" * 500, "b" * 500 + "a" * 500)]),
    document([("ab" * 500, "ba" * 500)]),
])
suite.add_many("05_adversarial", [
    document([("ca", "abc")]),
    document([("abcdefghij" * 100, "badcfehgji" * 100)]),
    document([("a" * 1000, "ab" * 500)]),
])


def random_block(rng, count):
    pairs = []
    for _ in range(count):
        first = "".join(rng.choice("abcd")
                        for _ in range(rng.randint(1, 120)))
        second = "".join(rng.choice("abcd")
                         for _ in range(rng.randint(1, 120)))
        pairs.append((first, second))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=4)


def exhaustive_blocks():
    words = ["a", "b", "aa", "ab", "ba", "bb",
             "aaa", "aab", "aba", "abb", "baa", "bab", "bba", "bbb"]
    pairs = [(first, second) for first in words for second in words]
    for index in range(0, len(pairs), 40):
        yield f"g{index:03d}", document(pairs[index:index + 40])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "four_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "distance_thousand", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  pantera   aorta  \nzero zero\n* *\n",
    "pantera\taorta\r\nzero zero\r\n* *\r\n",
    document([("pantera", "aorta")]) + "   \n",
])
suite.add_many("11_state", [
    document([("ab", "ba"), ("ab", "ba")]),
    document([("ab", "ba"), ("ba", "ab")]),
    document([("abc", "cba"), ("cba", "abc"), ("abc", "cba")]),
])
suite.add("12_numeric", "distance_zero", document([("z" * 1000, "z" * 1000)]))
suite.add("12_numeric", "distance_thousand", document([("z" * 1000, "y" * 1000)]))
suite.add("13_long_run", "shifted_blocks", document([
    ("abcdefghij" * 100, "bcdefghija" * 100),
    ("abcdefghij" * 100, "cdefghijab" * 100),
    ("abcdefghij" * 100, "defghijabc" * 100),
]))
suite.add("14_extreme", "combined_maxima", document([
    ("a" * 500 + "b" * 500, "b" * 500 + "a" * 500),
    ("abcdefghij" * 100, ("badcfehgji" * 100)[::-1]),
]))
suite.add("15_envelope", "no_final_newline", "pantera aorta\n* *", raw=True)
suite.add("15_envelope", "tabs", "pantera\taorta\n* *\n")
suite.add("15_envelope", "trailing_spaces", "pantera aorta   \n* *   \n")
suite.skip("16_recursion",
           "the DP over at most 1000 by 1000 cells is iterative, with no "
           "recursion required by the statement")
suite.add("17_memory", "full_matrix", document([("mn" * 500, "nm" * 500)]))
suite.skip("18_precision",
           "distances stay below 2000, so every value is exact in 32-bit integers")
suite.skip("19_collision",
           "the DP indexes letters by their 26 alphabet positions, with no hashing")
suite.add_many("20_heuristic_trap", [
    document([("abc", "ca")]),
    document([("badc", "abcd")]),
    document([("aab", "baa")]),
    document([("abab", "baba")]),
    document([("acb", "abc")]),
    document([("abcd" * 250, "badc" * 250)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
