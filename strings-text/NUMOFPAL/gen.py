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

SAMPLE = "malayalam\n"


def count_palindromes(value):
    total = 0
    for center in range(len(value)):
        left = right = center
        while left >= 0 and right < len(value) and value[left] == value[right]:
            total += 1
            left -= 1
            right += 1
        left, right = center - 1, center
        while left >= 0 and right < len(value) and value[left] == value[right]:
            total += 1
            left -= 1
            right += 1
    return total


def brute(value):
    total = 0
    for start in range(len(value)):
        for end in range(start + 1, len(value) + 1):
            piece = value[start:end]
            if piece == piece[::-1]:
                total += 1
    return total


for length in range(0, 9):
    for characters in itertools.product("abc", repeat=length):
        value = "".join(characters)
        assert count_palindromes(value) == brute(value), value


def oracle(text):
    tokens = text.split()
    if not tokens:
        return "0\n"
    return f"{count_palindromes(tokens[0])}\n"


assert oracle(SAMPLE) == "15\n"


def document(value):
    return value + "\n"


generator = random.Random(20261210)
MAX_INPUT = document("".join(generator.choice("ab") for _ in range(1000)))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document("a" * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NUMOFPAL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("q"),
    document("qq"),
    document("qr"),
    document("qrq"),
])
suite.add_many("03_boundary", [
    document("z"),
    document("a" * 999),
    document("b" * 1000),
])
suite.add_many("04_structured", [
    document("abc" * 333 + "a"),
    document("cba" * 333 + "c"),
    document("aabb" * 250),
])
suite.add_many("05_adversarial", [
    document("ab" * 500),
    document("aab" * 333 + "a"),
    document("aaab" * 250),
])


def random_block(rng, count):
    alphabet = "ab" if rng.random() < 0.7 else "abc"
    length = rng.randint(6, min(1000, count * 50))
    return document("".join(rng.choice(alphabet) for _ in range(length)))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    seen = set()
    values = []
    for alphabet, limit in (("ab", 5), ("abc", 3)):
        for length in range(1, limit + 1):
            for characters in itertools.product(alphabet, repeat=length):
                value = "".join(characters)
                if value not in seen:
                    seen.add(value)
                    values.append(value)
    for index, value in enumerate(values):
        yield f"g{index:03d}", document(value)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " malayalam \n",
    "malayalam\r\n",
    "\n\naa\n",
    "aba\t\n",
])
suite.add("13_long_run", "long_run", document("z" * 1000))
suite.add("14_extreme", "combined_maxima", document("a" * 500 + "b" * 500))
suite.add("15_envelope", "no_final_newline", "madam", raw=True)
suite.add("15_envelope", "tabs", "a\tb\tc\n")
suite.add("15_envelope", "trailing_spaces", "aba   \n")
suite.add("15_envelope", "leading_spaces", "   aba\n")
suite.add_many("20_heuristic_trap", [
    "abbabb\n",
    "abaababaa\n",
])
suite.skip("11_state", "the input is a single string, so no repeated cases can leak state")
suite.skip("12_numeric", "the largest count is 500500, far inside 32-bit range, so no numeric boundary exists")
suite.skip("16_recursion", "center expansion is iterative, with no recursion or call chain")
suite.skip("17_memory", "the only storage is a 1005-byte string buffer and two counters")
suite.skip("18_precision", "the count is exact integer addition with no rounding or precision loss")
suite.skip("19_collision", "characters are compared directly and nothing is hashed")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
