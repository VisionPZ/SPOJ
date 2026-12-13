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

SAMPLE = (
    "8\n"
    "ada 3\n"
    "abc 2\n"
    "r 7\n"
    "rr 5\n"
    "gorego 3\n"
    "abbababbbbababababba 2\n"
    "abcabcabca 3\n"
    "lopadotemachoselachogaleokranioleipsanodrimhypotrimmatosilphioparaomelitokatakechymenokichlepikossyphophattoperisteralektryonoptekephalliokigklopeleiolagoiosiraiobaphetraganopterygon 1\n"
)
SAMPLE_EXPECTED = "7\n6\n7\n6\n14\n36\n16\n182\n"


def longest_border(text):
    failure = [0] * len(text)
    for index in range(1, len(text)):
        border = failure[index - 1]
        while border > 0 and text[index] != text[border]:
            border = failure[border - 1]
        if text[index] == text[border]:
            border += 1
        failure[index] = border
    return failure[-1] if text else 0


def formula(text, repeats):
    length = len(text)
    return length + (repeats - 1) * (length - longest_border(text))


def brute(text, repeats):
    alphabet = sorted(set(text))
    length = len(text)
    for size in range(length, length * repeats + 1):
        for candidate in itertools.product(alphabet, repeat=size):
            joined = "".join(candidate)
            hits = sum(1 for start in range(size - length + 1)
                       if joined[start:start + length] == text)
            if hits >= repeats:
                return size
    return length * repeats


for trial in range(120):
    generator = random.Random(9100 + trial)
    text = "".join(generator.choice("ab") for _ in range(generator.randint(1, 4)))
    repeats = generator.randint(1, 3)
    assert formula(text, repeats) == brute(text, repeats), (text, repeats)


def oracle(document_text):
    tokens = document_text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        text = tokens[position]
        repeats = int(tokens[position + 1])
        position += 2
        lines.append(str(formula(text, repeats)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    for name, repeats in cases:
        text += f"{name} {repeats}\n"
    return text


def fibonacci_word(limit):
    first, second = "a", "ab"
    while len(second) < limit:
        first, second = second, second + first
    return second[:limit]


generator = random.Random(20261213)
TINY = [("a", 1000000)] * 500000
MAX_INPUT = document(TINY)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document(TINY[:-1] + [("b", 1000000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)
assert len(MAX_INPUT.encode("ascii")) == 5000007
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 4000000

suite = Suite("ADAPET", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([("a", 1)]),
    document([("z", 1)]),
    document([("aa", 2)]),
    document([("ab", 1)]),
    document([("a", 1), ("b", 1)]),
    document([("a", 1), ("a", 2), ("a", 3)]),
    document([("ba", 2)]),
])

suite.add_many("03_boundary", [
    document([("a", 1000000)]),
    document([("a" * 500000, 1)]),
    document([("ab" * 250000, 1)]),
    document([("a" * 499999, 1), ("a", 1000000)]),
])

suite.add_many("04_structured", [
    document([("a" * 1000, 1000)]),
    document([("ab" * 500, 1000)]),
    document([("abcdefghijklmnopqrstuvwxyz" * 20, 5)]),
    document([("zyxwvutsrqponmlkjihgfedcba" * 20, 7)]),
    document([("abab", 3)]),
    document([(fibonacci_word(1000), 123456)]),
])

suite.add_many("05_adversarial", [
    document([(fibonacci_word(500000), 1000000)]),
    document([("aab" * 166666 + "aa", 1000000)]),
    document([("ab" * 125000 + "a", 999999)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        alphabet = rng.choice(["a", "ab", "abc", "abcdefghijklmnopqrstuvwxyz"])
        length = rng.randint(1, 400)
        if rng.random() < 0.15:
            length = rng.randint(1000, 5000)
        text = "".join(rng.choice(alphabet) for _ in range(length))
        repeats = rng.choice([1, 2, rng.randint(1, 10), rng.randint(1, 1000000)])
        cases.append((text, repeats))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=6)


def exhaustive_blocks():
    block = []
    for length in (2, 3):
        for bits in itertools.product("ab", repeat=length):
            text = "".join(bits)
            for repeats in (2, 3):
                block.append((text, repeats))
    for index in range(0, len(block), 8):
        yield f"g{index:03d}", document(block[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "five_hundred_thousand_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_output_lines", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1 \n ada   3 \n",
    "1\r\nabc 2\r\n",
    "1\n\nada 3\n\n",
    "2\nada\t3\nabc 2\n",
    "1\nada 0003\n",
])

suite.add_many("11_state", [
    document([("ada", 3), ("ada", 3)]),
    document([("abc", 2), ("ada", 3)]),
    document([("abcabcabca", 3), ("abcabcabca", 3)]),
    document([("a", 5), ("a", 5), ("a", 5)]),
])

suite.add_many("12_numeric", [
    document([("a" * 500000, 999999)]),
    document([("a", 999999), ("a", 1000000)]),
    document([("aa", 500000)]),
    document([("a" * 100000 + "b", 1000000)]),
])

suite.add_many("13_long_run", [
    document([("ab" * 250000, 1000000)]),
    document([("a" * 250000, 1000000), ("a" * 250000, 1000000)]),
    document([("a" * 1000, 1000)] * 500),
])

suite.add("14_extreme", "max_length_max_repeats",
          document([("a" * 500000, 1000000)]))

suite.add("15_envelope", "no_final_newline", "1\nada 3", raw=True)
suite.add_many("15_envelope", [
    "1\nada\t0003\n",
    "1\nada 3   \n",
    "1\r\nada 3\r\n",
    "1\nada 3\n\n\n",
])

suite.skip("16_recursion", "KMP failure links are followed iteratively, so no recursion depth exists")
suite.skip("17_memory", "the largest allocation is the 5*10^5 character buffer, exercised by the max input case")
suite.skip("19_collision", "KMP compares characters directly and never hashes the pattern")

suite.add("18_precision", "above_32_bit",
          document([("a" * 400000 + "b", 1000000)]))

suite.add_many("20_heuristic_trap", [
    document([("aaaa", 1000000)]),
    document([("abababa", 3)]),
    document([("aabaab", 4)]),
    document([("abcab", 3)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
