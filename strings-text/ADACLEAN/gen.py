#!/usr/bin/env python3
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

SAMPLE = ("5\n3 2\naaa\n5 1\nabcba\n4 2\nabac\n10 2\nabbaaaabba\n"
          "7 3\ndogodog\n")
LETTERS = string.ascii_lowercase


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        length = int(tokens[position])
        width = int(tokens[position + 1])
        position += 2
        word = tokens[position]
        position += 1
        lines.append(str(len({word[start:start + width] for start in range(length - width + 1)})))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n3\n3\n4\n4\n"


def document(cases):
    text = f"{len(cases)}\n"
    for length, width, word in cases:
        text += f"{length} {width}\n{word}\n"
    return text


def random_word(rng, length):
    return "".join(rng.choice(LETTERS) for _ in range(length))


generator = random.Random(20261212)
MAX_CASES = [(10, 1, random_word(generator, 10)) for _ in range(30000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
NEAR_MAX_CASES = MAX_CASES[:29999]
NEAR_MAX_INPUT = document(NEAR_MAX_CASES)
NEAR_MAX_EXPECTED = oracle(NEAR_MAX_INPUT)

suite = Suite("ADACLEAN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, "a")]),
    document([(2, 1, "ab")]),
    document([(2, 2, "ab")]),
    document([(3, 3, "aaa")]),
])
suite.add_many("03_boundary", [
    document([(1, 1, "z")]),
    document([(5, 5, "abcde")]),
    document([(6, 1, "aaaaaa")]),
    document([(100000, 100000, "a" * 100000)]),
])
suite.add_many("04_structured", [
    document([(1000, 10, "".join(LETTERS[index % 26] for index in range(1000)))]),
    document([(1000, 10, "".join(LETTERS[25 - index % 26] for index in range(1000)))]),
    document([(1000, 250, "a" * 1000)]),
    document([(1000, 10, "ab" * 500)]),
    document([(1001, 10, "abc" * 333 + "ab")]),
])
suite.add_many("05_adversarial", [
    document([(10000, 5000, "a" * 10000)]),
    document([(10000, 1, "ab" * 5000)]),
    document([(9999, 9999, "ab" * 4999 + "a")]),
])
suite.random_cases(lambda rng, count: document(
    [(lambda length: (length, rng.randint(1, length), random_word(rng, length)))(
        rng.randint(1, 50)) for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 5):
        for mask in range(1 << length):
            word = "".join("ab"[(mask >> bit) & 1] for bit in range(length))
            for width in range(1, length + 1):
                cases.append((length, width, word))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_single_char_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_max_cases", NEAR_MAX_INPUT, expected=NEAR_MAX_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 2 \n aba \n",
    "1\r\n3 2\r\naba\r\n",
])
suite.add_many("11_state", [
    document([(3, 2, "aba"), (3, 2, "aba")]),
    document([(3, 2, "aba"), (3, 2, "bab")]),
])
suite.add_many("12_numeric", [
    document([(100000, 10, random_word(generator, 100000))]),
    document([(99999, 10, random_word(generator, 99999))]),
])
suite.add("13_long_run", "three_max_strings", document(
    [(100000, 1, random_word(generator, 100000)) for _ in range(3)]))
suite.add("14_extreme", "combined_maxima", document(
    [(100000, 10, random_word(generator, 100000)),
     (100000, 2, random_word(generator, 100000)),
     (100000, 1, random_word(generator, 100000))]))
suite.add("15_envelope", "no_final_newline", "1\n5\t2\nababa", raw=True)
suite.add("15_envelope", "tabs", "1\n5\t2\nababa\n")
suite.add("15_envelope", "leading_zeros", "1\n005 002\nababa\n")
suite.skip("16_recursion", "the suffix automaton is built with iterative loops only")
suite.add("17_memory", "largest_automaton", document([(100000, 100000, "ab" * 50000)]))
suite.skip("18_precision", "the automaton counts states exactly, with no floating point")
suite.add("19_collision", "repeated_pair_pattern", document([(50000, 50, "ab" * 25000)]))
suite.add("20_heuristic_trap", "single_letter_run", document([(1000, 500, "a" * 1000)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
