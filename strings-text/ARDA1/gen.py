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

SAMPLE = """3 3
aba
bab
aba
7 6
aababa
ababab
bababa
ababab
ababab
bababa
ababab
"""


def find_matches(pattern, text):
    n1 = len(pattern)
    n2 = len(pattern[0])
    m1 = len(text)
    m2 = len(text[0])
    positions = []
    for start_row in range(m1 - n1 + 1):
        for start_col in range(m2 - n2 + 1):
            matches = True
            for row in range(n1):
                for col in range(n2):
                    if text[start_row + row][start_col + col] != pattern[row][col]:
                        matches = False
                        break
                if not matches:
                    break
            if matches:
                positions.append((start_row + 1, start_col + 1))
    return positions


def slice_matches(pattern, text):
    n1 = len(pattern)
    n2 = len(pattern[0])
    m1 = len(text)
    m2 = len(text[0])
    positions = []
    for start_row in range(m1 - n1 + 1):
        for start_col in range(m2 - n2 + 1):
            block = [text[start_row + row][start_col:start_col + n2]
                     for row in range(n1)]
            if block == pattern:
                positions.append((start_row + 1, start_col + 1))
    return positions


for trial in range(300):
    generator = random.Random(4400 + trial)
    n1 = generator.randint(1, 3)
    n2 = generator.randint(1, 3)
    m1 = generator.randint(n1, 6)
    m2 = generator.randint(n2, 6)
    alphabet = "ab" if trial % 2 else "abc"
    pattern = ["".join(generator.choice(alphabet) for _ in range(n2))
               for _ in range(n1)]
    text = ["".join(generator.choice(alphabet) for _ in range(m2))
            for _ in range(m1)]
    assert find_matches(pattern, text) == slice_matches(pattern, text), (pattern, text)


def oracle(document_text):
    tokens = document_text.split()
    position = 0
    n1 = int(tokens[position])
    n2 = int(tokens[position + 1])
    position += 2
    pattern = tokens[position:position + n1]
    position += n1
    m1 = int(tokens[position])
    m2 = int(tokens[position + 1])
    position += 2
    text = tokens[position:position + m1]
    positions = find_matches(pattern, text)
    if not positions:
        return "NO MATCH FOUND...\n"
    return "".join(f"({row},{col})\n" for row, col in positions)


assert oracle(SAMPLE) == "(1,2)\n(1,4)\n(2,1)\n(2,3)\n(5,1)\n(5,3)\n"


def document(pattern, text):
    return (f"{len(pattern)} {len(pattern[0])}\n" + "\n".join(pattern) +
            f"\n{len(text)} {len(text[0])}\n" + "\n".join(text) + "\n")


def digit_prefix(limit):
    result = [0] * (limit + 1)
    for value in range(1, limit + 1):
        result[value] = result[value - 1] + len(str(value))
    return result


MAX_SIDE = 2000
digit_sum = digit_prefix(MAX_SIDE)
max_input_bytes = 0
max_input_dims = (1, 1, 1, 1)
max_output_bytes = 0
max_output_dims = (1, 1)
for m1 in range(1, MAX_SIDE + 1):
    for m2 in range(1, MAX_SIDE // m1 + 1):
        n1 = min(300, m1)
        n2 = min(300, m2)
        input_bytes = (len(str(n1)) + 1 + len(str(n2)) + 1 + n1 * (n2 + 1) +
                       len(str(m1)) + 1 + len(str(m2)) + 1 + m1 * (m2 + 1))
        if input_bytes > max_input_bytes:
            max_input_bytes = input_bytes
            max_input_dims = (n1, n2, m1, m2)
        output_bytes = (m2 * (digit_sum[m1] + 4 * m1) + m1 * digit_sum[m2])
        if output_bytes > max_output_bytes:
            max_output_bytes = output_bytes
            max_output_dims = (m1, m2)

MAX_INPUT = document(["a" * max_input_dims[1]] * max_input_dims[0],
                     ["a" * max_input_dims[3]] * max_input_dims[2])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["a"], ["a" * max_output_dims[1]] * max_output_dims[0])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == max_input_bytes
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == max_output_bytes

suite = Suite("ARDA1", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"], ["c", "a"]),
    document(["a"], ["b", "c"]),
    document(["ab"], ["ab"]),
    document(["a", "b"], ["a", "b"]),
    document(["ab", "ba"], ["ab", "ba"]),
    document(["z"], ["az", "zz"]),
])
suite.add_many("03_boundary", [
    document(["a"] * 300, ["a"] * 300),
    document(["a" * 300], ["a" * 300]),
    document(["ab", "ba"], ["abc", "bac", "cab"]),
    document(["ab", "ba"], ["abx", "bay"]),
    document(["a"] * 300, ["a"] * 301),
    document(["a" * 300], ["a" * 301]),
])
suite.add_many("04_structured", [
    document(["cde"], ["abcdefghij"]),
    document(["hgf"], ["jihgfedcba"]),
    document(["aa", "aa"], ["aaaa", "aaaa", "aaaa"]),
    document(["ab", "ba"], ["abab", "baba", "abab"]),
    document(["xy", "xy"], ["xyxy", "xyxy", "yxyx"]),
])
suite.add_many("05_adversarial", [
    document(["a"] * 299,
             ["b" if (index + 1) % 299 == 0 else "a" for index in range(1999)]),
    document(["a" * 299],
             ["b" if (index + 1) % 299 == 0 else "a" for index in range(1999)]),
    document(["ab"] * 150, ["ab"] * 300),
])


def random_document(rng, count):
    m1 = rng.randint(1, 25)
    m2 = rng.randint(1, 2000 // m1)
    n1 = rng.randint(1, min(300, m1))
    n2 = rng.randint(1, min(300, m2))
    alphabet = "abcdefghijklmnopqrstuvwxyz"[:rng.choice([1, 2, 3, 26])]
    pattern = ["".join(rng.choice(alphabet) for _ in range(n2))
               for _ in range(n1)]
    text = ["".join(rng.choice(alphabet) for _ in range(m2))
            for _ in range(m1)]
    if rng.random() < 0.5:
        start_row = rng.randint(0, m1 - n1)
        start_col = rng.randint(0, m2 - n2)
        for row in range(n1):
            line = list(text[start_row + row])
            for col in range(n2):
                line[start_col + col] = pattern[row][col]
            text[start_row + row] = "".join(line)
    return document(pattern, text)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    for symbol in ("a", "b"):
        for m1, m2 in ((1, 1), (1, 2), (2, 1), (2, 2)):
            for bits in range(1 << (m1 * m2)):
                text = ["".join("ab"[(bits >> (row * m2 + col)) & 1]
                                for col in range(m2)) for row in range(m1)]
                yield f"p{symbol}_{m1}x{m2}_{bits:02d}", document([symbol], text)
    for pattern in ("aa", "ab", "ba", "bb"):
        for bits in range(1 << 3):
            text = ["".join("ab"[(bits >> col) & 1] for col in range(3))]
            yield f"w{pattern}_{bits}", document([pattern], text)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_matches", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  3   3 \naba\nbab\naba\n\n7 6\naababa\nababab\nbababa\nababab\nababab\nbababa\nababab\n",
    "3 3\r\naba\r\nbab\r\naba\r\n7 6\r\naababa\r\nababab\r\nbababa\r\nababab\r\nababab\r\nbababa\r\nababab\r\n",
    "3\t3\naba\nbab\naba\n7\t6\naababa\nababab\nbababa\nababab\nababab\nbababa\nababab\n",
    "3 3   \naba   \nbab   \naba   \n7 6   \naababa   \nababab   \nbababa   \nababab   \nababab   \nbababa   \nababab   \n",
])
suite.skip("11_state", "the statement defines one pattern and one map per file, so no case repeats")
suite.add_many("12_numeric", [
    document(["a" * 300] * 2, ["a" * 1000] * 2),
    document(["a" * 2] * 300, ["a" * 2] * 1000),
])
suite.add("13_long_run", "alternating_column",
          document(["a"], ["a" if index % 2 == 0 else "b" for index in range(2000)]))
suite.add("14_extreme", "wide_text", document(["a" * 300], ["a" * 2000]))
suite.add("15_envelope", "no_final_newline", "1 2\nab\n1 3\nabc", raw=True)
suite.add("15_envelope", "tabs", "1\t2\nab\n2\t3\nabc\nabc\n")
suite.add("15_envelope", "leading_blanks", "\n\n1 2\nab\n2 3\nxab\naby\n\n")
suite.add("15_envelope", "crlf", "1 2\r\nab\r\n2 3\r\nxab\r\naby\r\n")
suite.skip("16_recursion", "the matcher is a flat iterative scan over rows and columns, with no recursion")
suite.add("17_memory", "wide_allocation", document(["b"], ["a"] * 2000))
suite.skip("18_precision", "the code only compares characters and never does arithmetic that could round")
suite.skip("19_collision", "the matcher compares characters directly and uses no hashing")
suite.add("20_heuristic_trap", "overlapping_matches", document(["aa"], ["aaaaa"]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
