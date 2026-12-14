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

SAMPLE = "HALO\n4\nH O\nL O\nA O\nO L\n"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def document(text, queries):
    body = text + "\n" + str(len(queries)) + "\n"
    return body + "".join(f"{begin} {end}\n" for begin, end in queries)


def oracle(problem):
    tokens = problem.split()
    text = tokens[0]
    first = {}
    last = {}
    for index, letter in enumerate(text):
        if letter not in first:
            first[letter] = index
        last[letter] = index
    count = int(tokens[1])
    lines = []
    position = 2
    for _ in range(count):
        begin = tokens[position]
        end = tokens[position + 1]
        position += 2
        if begin in first and end in last and first[begin] < last[end]:
            lines.append("YA")
        else:
            lines.append("TIDAK")
    return "\n".join(lines) + "\n"


def brute(problem):
    tokens = problem.split()
    text = tokens[0]
    count = int(tokens[1])
    lines = []
    position = 2
    for _ in range(count):
        begin = tokens[position]
        end = tokens[position + 1]
        position += 2
        found = any(text[index] == begin and end in text[index + 1:]
                    for index in range(len(text)))
        lines.append("YA" if found else "TIDAK")
    return "\n".join(lines) + "\n"


for length in range(1, 5):
    for code in range(3 ** length):
        value = code
        letters = []
        for _ in range(length):
            letters.append("ABC"[value % 3])
            value //= 3
        text = "".join(letters)
        for begin in "ABC":
            for end in "ABC":
                problem = document(text, [(begin, end)])
                assert oracle(problem) == brute(problem), problem

assert oracle(SAMPLE) == "YA\nYA\nYA\nTIDAK\n"

generator = random.Random(20261214)
MAX_TEXT = "".join(generator.choice(ALPHABET) for _ in range(1000000))
MAX_QUERIES = [(generator.choice(ALPHABET), generator.choice(ALPHABET))
               for _ in range(1000000)]
MAX_INPUT = document(MAX_TEXT, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document("A", [("A", "B")] * 1000000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NPC2015A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("A", [("A", "A")]),
    document("A", [("A", "B")]),
    document("B", [("A", "B")]),
    document("AB", [("A", "B"), ("B", "A")]),
    document("BA", [("A", "B"), ("B", "A")]),
    document("AA", [("A", "A"), ("A", "B")]),
    document("ABA", [("A", "A"), ("A", "B"), ("B", "A")]),
])
suite.add_many("03_boundary", [
    document("A" * 1000000, [("A", "A")]),
    document("B" + "A" * 999999, [("A", "B"), ("B", "A"), ("A", "A")]),
    document("A" * 999999 + "B", [("A", "B"), ("B", "A"), ("B", "B")]),
    document("AB", [("A", "A"), ("B", "B")]),
    document("AZ", [("Z", "A")]),
])
suite.add_many("04_structured", [
    document("".join(ALPHABET[index % 26] for index in range(1000)),
             [(begin, end) for begin in ALPHABET for end in ALPHABET]),
    document("".join(ALPHABET[25 - index % 26] for index in range(1000)),
             [(begin, end) for begin in ALPHABET for end in ALPHABET]),
    document("C" * 5000, [("C", "C"), ("A", "C"), ("C", "A"), ("B", "B")]),
    document("AB" * 2500, [("A", "B"), ("B", "A"), ("A", "A"), ("B", "B")]),
    document("AABBCC" * 500, [("A", "C"), ("C", "A"), ("B", "B"), ("C", "C")]),
])
suite.add_many("05_adversarial", [
    document("B" * 500000 + "A" * 500000,
             [("A", "B"), ("B", "A"), ("A", "A"), ("B", "B")]),
    document(ALPHABET, [(begin, end) for begin in ALPHABET for end in ALPHABET]),
    document("A" * 1000 + "B", [("B", "A"), ("A", "B")]),
])


def random_block(rng, count):
    letters = ALPHABET[:rng.randint(2, 26)]
    length = rng.randint(1, 5000)
    text = "".join(rng.choice(letters) for _ in range(length))
    queries = [(rng.choice(ALPHABET), rng.choice(ALPHABET))
               for _ in range(rng.randint(1, count))]
    return document(text, queries)


suite.random_cases(random_block, seeds=32, per_seed=2000)


def exhaustive_blocks():
    for length in range(1, 5):
        for code in range(2 ** length):
            text = "".join("AB"[(code >> index) & 1] for index in range(length))
            yield (f"ab{length}_{code}",
                   document(text, [(begin, end) for begin in "AB" for end in "AB"]))
    for length in range(1, 4):
        for code in range(3 ** length):
            value = code
            letters = []
            for _ in range(length):
                letters.append("ABC"[value % 3])
                value //= 3
            text = "".join(letters)
            yield (f"abc{length}_{code}",
                   document(text, [(begin, end) for begin in "ABC" for end in "ABC"]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_absent", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  HALO  \n4\nH O\nL   O\nA\tO\nO L\n",
    "HALO\r\n2\r\nH O\r\nL O\r\n",
    "AB\n3\n A  B \nA B\nB A\n",
    "A \n1 \nA  A \n",
])
suite.add_many("11_state", [
    document("AB", [("A", "B")] * 500 + [("B", "A")] * 500),
    document("ABC", [("A", "C"), ("C", "A")] * 300),
    document("XYZ", [("X", "Z")] * 2000),
])
suite.add("12_numeric", "million_queries",
          document("AB", [("A", "B"), ("B", "A")] * 500000))
suite.add("13_long_run", "one_letter",
          document("A" * 1000000, [("A", "A")] * 1000000))
suite.add("14_extreme", "combined_maxima",
          document("A" * 999999 + "B", [("B", "A")] * 1000000))
suite.add("15_envelope", "no_final_newline", "HALO\n4\nH O\nL O\nA O\nO L", raw=True)
suite.add("15_envelope", "tabs", "HALO\n2\nH\tO\nO\tL\n")
suite.add("15_envelope", "crlf", "HALO\r\n2\r\nH O\r\nO L\r\n")
suite.add("15_envelope", "spaces", "  HALO  \n 2 \n H  O \n L O \n")
suite.skip("16_recursion", "no recursion is used: the string is scanned once with two small tables")
suite.skip("17_memory", "memory is a one-megabyte string buffer plus two 256-entry position tables")
suite.skip("18_precision", "only integer positions below one million are compared, with no arithmetic")
suite.skip("19_collision", "no hashing is involved: positions live in fixed arrays indexed by letter")
suite.skip("20_heuristic_trap", "the first-position before last-position test is exact, so no heuristic exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
