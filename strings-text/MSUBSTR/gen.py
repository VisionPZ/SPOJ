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

SAMPLE = "3\nlalit\nabedcdetr\nabcde\n"


def brute(text):
    best = 0
    count = 0
    for start in range(len(text)):
        for end in range(start, len(text)):
            piece = text[start:end + 1]
            if piece == piece[::-1]:
                size = len(piece)
                if size > best:
                    best = size
                    count = 1
                elif size == best:
                    count += 1
    return best, count


def fast(text):
    length = len(text)
    odd = [0] * length
    even = [0] * length
    left, right = 0, -1
    for index in range(length):
        radius = 1 if index > right else min(
            odd[left + right - index], right - index + 1)
        while (index - radius >= 0 and index + radius < length
               and text[index - radius] == text[index + radius]):
            radius += 1
        odd[index] = radius
        if index + radius - 1 > right:
            left = index - radius + 1
            right = index + radius - 1
    left, right = 0, -1
    for index in range(length):
        radius = 0 if index > right else min(
            even[left + right - index + 1], right - index + 1)
        while (index - radius - 1 >= 0 and index + radius < length
               and text[index - radius - 1] == text[index + radius]):
            radius += 1
        even[index] = radius
        if index + radius - 1 > right:
            left = index - radius
            right = index + radius - 1
    best = max([2 * value - 1 for value in odd] + [2 * value for value in even])
    count = sum(1 for value in odd if 2 * value - 1 == best) + sum(
        1 for value in even if 2 * value == best)
    return best, count


for trial in range(400):
    generator = random.Random(9100 + trial)
    length = generator.randint(1, 12)
    text = "".join(generator.choice("ab") for _ in range(length))
    assert fast(text) == brute(text), text


def oracle(document):
    tokens = document.split()
    case_count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(case_count):
        text = tokens[position]
        position += 1
        best, count = fast(text)
        lines.append(f"{best} {count}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3 1\n5 1\n1 5\n"


def document(strings):
    return f"{len(strings)}\n" + "".join(text + "\n" for text in strings)


generator = random.Random(20261213)
MAX_INPUT = document([
    "".join(generator.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(3000))
    for _ in range(200)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["abc" * 1000 for _ in range(200)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1 3000\n" * 200

suite = Suite("MSUBSTR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"]),
    document(["a", "b"]),
    document(["aa"]),
    document(["ab"]),
    document(["aab"]),
])
suite.add_many("03_boundary", [
    document(["a" * 3000]),
    document(["a" * 2999]),
    document(["z"] * 200),
    document(["a" + "b" * 2998 + "a"]),
])
alphabet = "abcdefghijklmnopqrstuvwxyz"
suite.add_many("04_structured", [
    document(["a" * 1500]),
    document(["ab" * 750]),
    document([alphabet * 100]),
    document([alphabet[::-1] * 100]),
    document(["a" * 1000 + "b" * 1000 + "a" * 1000]),
])
fib = ["a", "ab"]
while len(fib[-1]) < 3000:
    fib.append(fib[-1] + fib[-2])
suite.add_many("05_adversarial", [
    document(["a" * 2999 + "b"]),
    document([fib[-1][:3000]]),
    document(["aab" * 1000]),
    document(["aba" * 1000]),
])
suite.random_cases(
    lambda rng, count: document([
        "".join(rng.choice("abcd") for _ in range(rng.randint(1, 3000)))
        for _ in range(count)
    ]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 9):
        for value in range(2 ** length):
            cases.append("".join(
                "ab"[(value >> position) & 1] for position in range(length)))
    for index in range(0, len(cases), 51):
        yield f"g{index:03d}", document(cases[index:index + 51])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "shortest_palindromes", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n abc \n",
    "1\r\nabc\r\n",
    "2\nabc\tabd\n",
    "3\nabc\nabd\naab\n\n",
    "2 abc\nabd\n",
])
suite.add_many("11_state", [
    document(["aba", "aba"]),
    document(["baa", "aab"]),
    document(["a" * 100, "b" * 100, "a" * 100]),
])
suite.add_many("12_numeric", [
    document(["a" * 3000, "z" * 3000]),
    document(["z" * 1500 + "a" + "z" * 1499]),
])
suite.add("13_long_run", "all_equal", document(["a" * 3000] * 200))
suite.add("14_extreme", "combined",
          document(["ab" * 1500] * 100 + ["ba" * 1500] * 100))
suite.add("15_envelope", "no_final_newline", "1\nabc", raw=True)
suite.add("15_envelope", "tabs", "3\nabc\tabd\taab\n")
suite.add("15_envelope", "trailing_spaces", "1\nabc   \n")
suite.skip("16_recursion",
           "the scan is iterative over at most 3000 characters with no recursion")
suite.skip("17_memory",
           "two fixed 3005 element arrays are the whole state, far below 1536 MB")
suite.skip("18_precision",
           "only integer lengths and counts are computed, with no rounding")
suite.skip("19_collision",
           "no hashing or keyed lookup exists anywhere in the palindrome scan")
suite.add_many("20_heuristic_trap", [
    document(["abacdfgdcaba"]),
    document(["forgeeksskeegfor"]),
    document(["abacabacabad"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
