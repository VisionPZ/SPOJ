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

SAMPLE = "BATMAN\nCONSTANTINOPLE\n*END*\n"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def near_formula(word):
    mismatches = 0
    left, right = 0, len(word) - 1
    while left < right:
        if word[left] != word[right]:
            mismatches += 1
        left += 1
        right -= 1
    if len(word) % 2 == 1:
        return mismatches <= 1
    return mismatches == 1


def near_brute(word):
    for index in range(len(word)):
        for letter in ALPHABET:
            if letter == word[index]:
                continue
            candidate = word[:index] + letter + word[index + 1:]
            if candidate == candidate[::-1]:
                return True
    return False


for length in range(1, 6):
    for letters in itertools.product("ABC", repeat=length):
        word = "".join(letters)
        assert near_formula(word) == near_brute(word), word


def double_formula(word):
    return any(near_formula(word[:split]) and near_formula(word[split:])
               for split in range(1, len(word)))


def double_brute(word):
    return any(near_brute(word[:split]) and near_brute(word[split:])
               for split in range(1, len(word)))


for length in range(1, 7):
    for letters in itertools.product("AB", repeat=length):
        word = "".join(letters)
        assert double_formula(word) == double_brute(word), word


def oracle(text):
    lines = []
    for token in text.split():
        if token == "*END*":
            break
        verdict = "" if double_formula(token) else " not"
        lines.append(f"{token} is{verdict} a double near palindrome.")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == (
    "BATMAN is a double near palindrome.\n"
    "CONSTANTINOPLE is not a double near palindrome.\n")
assert oracle("*END*\n") == ""
assert oracle("AB\n*END*\n") == "AB is a double near palindrome.\n"
assert oracle("AA\n*END*\n") == "AA is a double near palindrome.\n"
assert not near_formula("PEEP")
assert oracle("PEEP\n*END*\n") == "PEEP is a double near palindrome.\n"


def document(words, ending="*END*\n", separator="\n"):
    body = separator.join(words)
    if body:
        body += separator
    return body + ending


generator = random.Random(20261210)
MAX_WORDS = ["".join(generator.choice(ALPHABET) for _ in range(25))
             for _ in range(8000)]
MAX_INPUT = document(MAX_WORDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_WORDS = []
while len(MAX_OUTPUT_WORDS) < 8000:
    candidate = "".join(generator.choice(ALPHABET) for _ in range(25))
    if not double_formula(candidate):
        MAX_OUTPUT_WORDS.append(candidate)
MAX_OUTPUT = document(MAX_OUTPUT_WORDS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) >= len(MAX_INPUT_EXPECTED)

suite = Suite("DNPALIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([]),
    document(["A"]),
    document(["AB"]),
    document(["AA"]),
    document(["Z", "Q"]),
])
suite.add_many("03_boundary", [
    document(["A" * 25]),
    document(["A" * 24]),
    document(["AB" * 12 + "A"]),
    document(["AB" * 12]),
    document(["A" * 25, "B" * 25]),
])
suite.add_many("04_structured", [
    document(["ABCDEFGHIJKLMNOPQRSTUVWXY"]),
    document(["YXWVUTSRQPONMLKJIHGFEDCBA"]),
    document(["AB"] * 10),
    document(["BABABABABABABABABABABABAB"]),
    document(["ABC"] * 8),
])
suite.add_many("05_adversarial", [
    document(["ABBA"]),
    document(["PEEP"]),
    document(["BAT"]),
    document(["ABA"]),
    document(["A" * 12 + "B" + "A" * 12]),
    document(["A" * 24 + "B"]),
    document(["B" + "A" * 24]),
])


def random_block(rng, count):
    words = []
    for _ in range(count):
        length = rng.randint(1, 25)
        alphabet = rng.choice(["AB", "ABC", "AAAB", ALPHABET])
        words.append("".join(rng.choice(alphabet) for _ in range(length)))
    return document(words)


suite.random_cases(random_block, seeds=32, per_seed=12)


def exhaustive_blocks():
    words = ["".join(chars) for length in range(1, 5)
             for chars in itertools.product("ABC", repeat=length)]
    for index in range(0, len(words), 30):
        yield f"g{index:03d}", document(words[index:index + 30])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_max_words", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_negative", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  BATMAN   CONSTANTINOPLE  \n\n *END* \n",
    "BATMAN\tCONSTANTINOPLE\t*END*\n",
    "\n\nBATMAN\n\n\n*END*\n\n",
])
suite.add_many("11_state", [
    document(["BATMAN", "BATMAN"]),
    document(["ABA", "PEEP", "ABA"]),
    document(["AB", "BA", "AB"]),
])
suite.skip("12_numeric",
           "words are capital letters only; no numeric value appears in the input")
suite.add("13_long_run", "repeat_max_word",
          document(["ABCDEFGHIJKLMNOPQRSTUVWXY"] * 400))
suite.add("14_extreme", "combined_maxima", document(["Q" * 25] * 4000))
suite.add("15_envelope", "no_final_newline",
          "BATMAN\nCONSTANTINOPLE\n*END*", raw=True)
suite.add("15_envelope", "tabs_and_spaces", " \tBATMAN\t\n \t*END*\t \n")
suite.add("15_envelope", "crlf", "BATMAN\r\nCONSTANTINOPLE\r\n*END*\r\n")
suite.add("16_recursion", "split_chain",
          document(["AB" * 12 + "A", "A" + "BA" * 12, "ABBA" * 6 + "A"]))
suite.skip("17_memory",
           "the program keeps one fixed word buffer, so memory does not grow")
suite.skip("18_precision",
           "only letters are compared and indices stay below 128, so nothing rounds")
suite.skip("19_collision",
           "letters are compared directly; no hashing or keyed structure is used")
suite.add("20_heuristic_trap", "statement_examples",
          document(["BAT", "PEEP", "BATMAN", "ABA", "ABBA", "PEEPBAT"]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
