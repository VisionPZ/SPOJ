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

SAMPLE = "1\n11\nmadamimadam\n6\n6 z\n1 a\n11 b\n5 z\n1 b\n7 z\n"
SAMPLE_EXPECTED = "Case 1:\nYES\nNO\nNO\nNO\nNO\nYES\n"

MAX_CASES = 15
MAX_LENGTH = 100000
MAX_QUERIES = 10000


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, case_count + 1):
        length = int(tokens[position])
        position += 1
        chars = list(tokens[position])
        position += 1
        if len(chars) < length:
            chars += ["a"] * (length - len(chars))
        query_count = int(tokens[position])
        position += 1
        pairs = length // 2
        mismatches = sum(1 for left in range(pairs)
                         if chars[left] != chars[length - 1 - left])
        lines.append(f"Case {case}:")
        for _ in range(query_count):
            index = int(tokens[position]) - 1
            position += 1
            value = tokens[position]
            position += 1
            left = min(index, length - 1 - index)
            right = length - 1 - left
            if left != right:
                if chars[left] != chars[right]:
                    mismatches -= 1
                chars[index] = value
                if chars[left] != chars[right]:
                    mismatches += 1
            else:
                chars[index] = value
            lines.append("YES" if mismatches == 0 else "NO")
    return "\n".join(lines) + "\n"


def brute(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, case_count + 1):
        length = int(tokens[position])
        position += 1
        chars = list(tokens[position])
        position += 1
        query_count = int(tokens[position])
        position += 1
        lines.append(f"Case {case}:")
        for _ in range(query_count):
            index = int(tokens[position]) - 1
            position += 1
            value = tokens[position]
            position += 1
            chars[index] = value
            window = chars[:length]
            lines.append("YES" if window == window[::-1] else "NO")
    return "\n".join(lines) + "\n"


def document(cases):
    text = f"{len(cases)}\n"
    for string, queries in cases:
        text += f"{len(string)}\n{string}\n{len(queries)}\n"
        for position, value in queries:
            text += f"{position} {value}\n"
    return text


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def random_case(rng):
    length = rng.randint(1, 200)
    alphabet = "ab" if rng.random() < 0.5 else "abcxyz"
    chars = "".join(rng.choice(alphabet) for _ in range(length))
    queries = [(rng.randint(1, length), rng.choice(alphabet))
               for _ in range(rng.randint(1, 20))]
    return chars, queries


for trial in range(300):
    generator = random.Random(9100 + trial)
    small = document([random_case(generator)
                      for _ in range(generator.randint(1, 5))])
    assert oracle(small) == brute(small), small


def flipped(length, changes):
    chars = ["a"] * length
    for index, value in changes:
        chars[index] = value
    return "".join(chars)


MAX_STRINGS = [
    "a" * MAX_LENGTH,
    "z" * MAX_LENGTH,
    "ab" * (MAX_LENGTH // 2),
    "a" * (MAX_LENGTH // 2) + "b" * (MAX_LENGTH // 2),
    flipped(MAX_LENGTH, [(0, "b"), (MAX_LENGTH - 1, "c")]),
]
MAX_INPUT = document([
    (MAX_STRINGS[case % len(MAX_STRINGS)], [(MAX_LENGTH, "z")] * MAX_QUERIES)
    for case in range(MAX_CASES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_INPUT = document([
    ("a" * MAX_LENGTH, [(1, "a")] * MAX_QUERIES) for _ in range(MAX_CASES)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("PLNDROME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([("a", [(1, "a")])]),
    document([("a", [(1, "b"), (1, "a")])]),
    document([("ab", [(1, "b"), (2, "a")])]),
    document([("aa", [(2, "b"), (2, "a")])]),
    document([("z", [(1, "z")] * 3)]),
])

suite.add_many("03_boundary", [
    document([("a" * MAX_LENGTH, [(MAX_LENGTH, "z")])]),
    document([("a" * MAX_LENGTH, [(1, "z"), (MAX_LENGTH, "z")])]),
    document([("a" * (MAX_LENGTH - 1) + "b", [(MAX_LENGTH, "a")])]),
    document([("a" * MAX_LENGTH, [(MAX_LENGTH // 2, "z"),
                                 (MAX_LENGTH // 2 + 1, "z")])]),
    document([("a", [(1, "a")] * MAX_QUERIES)]),
])

suite.add_many("04_structured", [
    document([("a" * MAX_LENGTH, [(1, "a")])]),
    document([("a" * (MAX_LENGTH // 2) + "b" * (MAX_LENGTH // 2),
               [(1, "b"), (MAX_LENGTH, "a")])]),
    document([("ab" * (MAX_LENGTH // 2), [(1, "b"), (2, "a")])]),
    document([("ba" * (MAX_LENGTH // 2), [(MAX_LENGTH, "b")])]),
    document([("abc" * (MAX_LENGTH // 3) + "a", [(1, "a"), (MAX_LENGTH, "a")])]),
    document([("a" * 25000 + "b" + "a" * 25000, [(25001, "c")])]),
    document([("z" * MAX_LENGTH, [(50000, "a"), (50001, "a")])]),
])

suite.add_many("05_adversarial", [
    document([(flipped(MAX_LENGTH, [(0, "b")]), [(MAX_LENGTH, "b"), (1, "c")])]),
    document([(flipped(MAX_LENGTH, [(0, "b"), (MAX_LENGTH - 1, "c")]),
               [(0 + 1, "c"), (MAX_LENGTH, "b")])]),
    document([(flipped(100001, [(50000, "b")]),
               [(50001, "b"), (50001, "c"), (50001, "b")])]),
    document([("a" * MAX_LENGTH, [(50000, "b"), (50000, "a"),
                                 (50000, "b"), (50000, "a")])]),
    document([("a" * 100000, [(100000, "a"), (100000, "b"), (100000, "a")])]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(4)]), seeds=32)


def exhaustive_blocks():
    cases = []
    for length in range(1, 4):
        for mask in range(2 ** length):
            chars = "".join("ab"[(mask >> offset) & 1] for offset in range(length))
            for index in range(1, length + 1):
                for value in "ab":
                    cases.append((chars, [(index, value)]))
    for start in range(0, len(cases), 10):
        yield f"g{start:03d}", document(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1 \n 3 \n abc \n 2 \n 1 a \n 3 c \n",
    "1\r\n4\r\nabca\r\n2\r\n1 b\r\n4 a\r\n",
    "\n\n1\n\n3\nabc\n\n2\n\n1 a\n\n3 c\n\n",
    "1\n3\nabc\n2\n1\t a\n3\tc\n",
])

suite.add_many("11_state", [
    document([("ab", [(1, "b")]), ("ab", [(1, "b")])]),
    document([("ab", [(1, "b")]), ("ab", [(1, "c")])]),
    document([("aab", [(1, "b")]), ("aab", [(1, "a")])]),
    document([("abc", [(1, "c")]), ("cba", [(1, "a")])]),
])

suite.add_many("12_numeric", [
    document([("a", [(1, "z")])]),
    document([("a" * MAX_LENGTH, [(MAX_LENGTH, "z"), (1, "z"),
                                  (MAX_LENGTH // 2, "z")])]),
    document([("a" * (MAX_LENGTH // 2) + "b" * (MAX_LENGTH // 2),
               [(1, "b"), (MAX_LENGTH, "a"), (MAX_LENGTH // 2, "b"),
                (MAX_LENGTH // 2 + 1, "a")])]),
])

suite.add("13_long_run", "fifteen_max_cases", document([
    ("".join("abcdefghijklmnopqrstuvwxyz"[index % 26]
              for index in range(MAX_LENGTH)), [(1, "a")] * MAX_QUERIES)
    for _ in range(MAX_CASES)]))

suite.add("14_extreme", "combined_maxima", document([
    ("a" * 50000 + "b" + "a" * 49999,
     [((query * 50000) % MAX_LENGTH + 1, "ab"[query % 2])
      for query in range(MAX_QUERIES)])
    for _ in range(MAX_CASES)]))

suite.add("15_envelope", "no_final_newline", "1\n3\nabc\n2\n1 a\n3 c", raw=True)
suite.add("15_envelope", "tabs", "1\n3\nabc\n2\n1\ta\n3\tc\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\nabc\r\n2\r\n1 a\r\n3 c\r\n")
suite.add("15_envelope", "leading_zeros", "01\n003\nabc\n02\n001 a\n003 c\n")
suite.add("15_envelope", "trailing_spaces", "1 \n3 \nabc \n2 \n1 a \n3 c \n")

suite.add("20_heuristic_trap", "two_mismatches",
           document([(flipped(MAX_LENGTH, [(0, "b"), (MAX_LENGTH - 1, "c"),
                                          (1, "d"), (MAX_LENGTH - 2, "e")]),
                      [(1, "c"), (MAX_LENGTH, "b"), (2, "e"),
                       (MAX_LENGTH - 1, "d")])]))

suite.skip("16_recursion", "the statement has no recursive structure: queries only replace one character")
suite.skip("17_memory", "a single N-byte string buffer is the only allocation, already exercised at maximum size")
suite.skip("18_precision", "only exact integer comparisons and a mismatch counter are used, so no rounding exists")
suite.skip("19_collision", "the exact mismatch counter stores no hashes, so adversarial collisions cannot occur")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
