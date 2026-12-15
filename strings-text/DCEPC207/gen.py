#!/usr/bin/env python3
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\nabcdd abccd cccd\naabb aabcc aaa adaa\n"
SAMPLE_EXPECTED = "Case #1:\nabccd\ncccd\nCase #2:\naaa\nadaa\n"
MAX_LINE_LENGTH = 10000
MAX_CASES = 100


def best_letter(counts):
    return min(counts, key=lambda letter: (-counts[letter], letter))


def eligible_names(line):
    names = line.split()
    overall = Counter("".join(names))
    if not overall:
        return []
    top_letter = best_letter(overall)
    chosen = []
    for name in names:
        ranked = Counter(name).most_common(2)
        if ranked[0][0] != top_letter:
            continue
        if len(ranked) > 1 and ranked[1][1] == ranked[0][1]:
            continue
        chosen.append(name)
    return chosen


def oracle(text):
    lines = text.splitlines()
    case_count = int(lines[0])
    output = []
    for index in range(1, case_count + 1):
        line = lines[index] if index < len(lines) else ""
        output.append(f"Case #{index}:")
        output.extend(eligible_names(line))
    return "\n".join(output) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED
assert eligible_names("abcdd abccd cccd") == ["abccd", "cccd"]
assert eligible_names("aabb aabcc aaa adaa") == ["aaa", "adaa"]
assert eligible_names("ab aaa") == ["aaa"]


def document(lines):
    return f"{len(lines)}\n" + "".join(line + "\n" for line in lines)


def unique_top(text):
    counts = Counter(text.replace(" ", "").replace("\t", ""))
    top = max(counts.values())
    return sum(1 for value in counts.values() if value == top) == 1


def make_line(rng, length, alphabet="abcde", space_rate=0.2):
    while True:
        symbols = [rng.choice(alphabet) for _ in range(length)]
        previous_space = False
        for position in range(1, length - 1):
            if not previous_space and rng.random() < space_rate:
                symbols[position] = " "
                previous_space = True
            else:
                previous_space = False
        text = "".join(symbols)
        if unique_top(text):
            return text


def random_line(rng):
    alphabet = "abcde"[:rng.randint(2, 5)]
    while True:
        words = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 12)))
                 for _ in range(rng.randint(1, 8))]
        line = " ".join(words)
        if len(line) <= MAX_LINE_LENGTH and unique_top(line):
            return line


MAX_INPUT = document([make_line(random.Random(20261214 + index), MAX_LINE_LENGTH)
                      for index in range(MAX_CASES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_INPUT_BYTES = len(f"{MAX_CASES}\n") + MAX_CASES * (MAX_LINE_LENGTH + 1)
assert len(MAX_INPUT.encode("ascii")) == MAX_INPUT_BYTES
assert unique_top("\n".join(MAX_INPUT.splitlines()[1:]))

MAX_OUTPUT_LINE = "a " * 4999 + "aa"
MAX_OUTPUT = document([MAX_OUTPUT_LINE] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
MAX_OUTPUT_BYTES = len(MAX_OUTPUT_EXPECTED.encode("ascii"))
assert len(MAX_OUTPUT_LINE) == MAX_LINE_LENGTH
assert MAX_OUTPUT_EXPECTED.count("\n") == MAX_CASES * (4999 + 1 + 1)

suite = Suite("DCEPC207", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"]),
    document(["z"]),
    document(["aa"]),
    document(["a b"]),
    document(["ab a"]),
    document(["aa baa"]),
    document(["a a a"]),
])
suite.add_many("03_boundary", [
    document(["b"]),
    document(["a" * MAX_LINE_LENGTH]),
    document(["a" * (MAX_LINE_LENGTH - 2) + " b"]),
    document(["abcdefghijklmnopqrstuvwxyz"]),
    document(["a b c d e f g h i j k l m n o p q r s t u v w x y z a"]),
    document(["z" * 5000 + " " + "z" * 4999]),
])
suite.add_many("04_structured", [
    document(["abcde abcde abcde"]),
    document(["edcba edcba edcba"]),
    document(["abc abc abc"]),
    document(["ab ab ab ab"]),
    document(["a a a b b"]),
    document(["aba aba abba"]),
])
suite.add_many("05_adversarial", [
    document(["ab aaa"]),
    document(["zzzzzz a"]),
    document(["aab bbb"]),
    document(["aa b c"]),
    document(["baa baa abb"]),
])
suite.random_cases(lambda rng, count: document(
    [random_line(rng) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    lines = []
    for first in "abc":
        for length_one in range(1, 4):
            for length_two in range(1, 4):
                for second in "abc":
                    word = first * length_one + second * length_two
                    if unique_top(word):
                        lines.append(word)
    for index in range(0, len(lines), 10):
        yield f"g{index:03d}", document(lines[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_full_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_eligible", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n a \n",
    document(["  a   b  "]),
    document(["a\tb\tc"]),
    "1\r\nab aaa\r\n",
    "1\na b\n\n",
])
suite.add_many("11_state", [
    document(["a b", "b a"]),
    document(["aaa bb", "aaa bb"]),
    document(["a b", "a b"]),
])
suite.add_many("12_numeric", [
    document(["a" * 9998 + " aa"]),
    document([("a" * 9999) + " b"]),
    document(["abcdefghijklmnopqrstuvwxyz" + "a"]),
    document(["ab " * 3332 + "ab"]),
])
suite.add("13_long_run", "repeated_full_line",
          document([MAX_OUTPUT_LINE] + ["a" * 5000 + " " + "a" * 4999] * 99))
suite.add("14_extreme", "full_alphabet_lines",
          document([make_line(random.Random(777 + index), MAX_LINE_LENGTH,
                              alphabet="abcdefghijklmnopqrstuvwxyz", space_rate=0.05)
                    for index in range(MAX_CASES)]))
suite.add("15_envelope", "no_final_newline", "1\naaa bb", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "1\n\t aaa\tbb  \n")
suite.add("15_envelope", "crlf_document", "2\r\naaa bb\r\na b\r\n")
suite.skip("16_recursion", "the input is a flat list of lines with no recursive structure")
suite.add("17_memory", "largest_lines", document(
    [make_line(random.Random(4242 + index), MAX_LINE_LENGTH, alphabet="abcdefgh",
               space_rate=0.1) for index in range(MAX_CASES)]))
suite.skip("18_precision", "the statement has only integer character counts, no floating point")
suite.skip("19_collision", "the solution uses fixed 256-entry count arrays and no hashing")
suite.add_many("20_heuristic_trap", [
    document(["ab aaa", "ab ba"]),
    document(["aab ab aaa"]),
    document(["abb aaa bab"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
