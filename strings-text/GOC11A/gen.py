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

LETTERS = "abcdefghijklmnopqrstuvwxyz"
CAP = 100000
MAX_QUERIES = 100000
SAMPLE = "1\na3b2c1\n2\n4\n5\n"


def expand(text):
    result = ""
    for ch in text:
        if ch.isdigit():
            factor = int(ch)
            if factor == 0:
                result = ""
            else:
                result = (result * factor)[:CAP]
        else:
            result = (result + ch)[:CAP]
    return result


def naive(text):
    result = ""
    for ch in text:
        if ch.isdigit():
            result = result * int(ch)
        else:
            result += ch
    return result


assert expand("a3b2c1") == "aaabaaabc"
for trial in range(400):
    generator = random.Random(6100 + trial)
    text = "".join(generator.choice("abc0123")
                   for _ in range(generator.randint(0, 6)))
    if len(naive(text)) > 20000:
        continue
    assert expand(text) == naive(text), text


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        source = tokens[position]
        position += 1
        query_count = int(tokens[position])
        position += 1
        expanded = expand(source)
        assert len(expanded) <= 1000, source
        for _ in range(query_count):
            x = int(tokens[position])
            position += 1
            lines.append(expanded[x - 1] if 1 <= x <= len(expanded) else "-1")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "b\na\n"


def document(cases):
    lines = [str(len(cases))]
    for source, queries in cases:
        lines.append(source)
        lines.append(str(len(queries)))
        lines.extend(str(x) for x in queries)
    return "\n".join(lines) + "\n"


def doc(*cases):
    return document(list(cases))


def legal_string(rng, steps):
    length = 0
    parts = []
    for _ in range(steps):
        if length < 1000 and (length == 0 or rng.random() < 0.5):
            parts.append(rng.choice(LETTERS))
            length += 1
        else:
            allowed = [d for d in range(10) if length * d <= 1000]
            digit = rng.choice(allowed)
            parts.append(str(digit))
            length *= digit
    return "".join(parts), length


def pick_queries(rng, length, count):
    result = []
    for _ in range(count):
        roll = rng.random()
        if length and roll < 0.45:
            result.append(rng.randint(1, length))
        elif roll < 0.6:
            result.append(length + 1)
        elif roll < 0.75:
            result.append(rng.randint(max(1, length + 2), max(2, length + 1000)))
        elif roll < 0.9:
            result.append(rng.randint(1, 2 ** 31))
        else:
            result.append(rng.randint(1, 10 ** 18))
    return result


rng_max = random.Random(20261215)
max_input_cases = []
for _ in range(10):
    source, length = legal_string(rng_max, 12)
    max_input_cases.append(
        (source, [rng_max.randint(1, 2 * 10 ** 9) for _ in range(MAX_QUERIES)]))
MAX_INPUT = document(max_input_cases)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("a", [999] * MAX_QUERIES) for _ in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

rng_ext = random.Random(987654)
EXTREME = document([
    ("a" * 1000, [rng_ext.randint(1, 1000) for _ in range(MAX_QUERIES)])
    for _ in range(10)
])
EXTREME_EXPECTED = oracle(EXTREME)

suite = Suite("GOC11A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    doc(("a", [1])),
    doc(("a", [1, 2])),
    doc(("a0", [1, 2])),
    doc(("z9", [1, 9, 10])),
])
suite.add_many("03_boundary", [
    doc(("a", [1, 3])),
    doc(("a" * 1000, [1, 999, 1000, 1001])),
    doc(("a", [10 ** 18])),
    doc(("a9", [9, 10])),
    doc(("a" + "9" * 3, [1, 729, 730])),
    doc(("a0", [0, 1])),
])
suite.add_many("04_structured", [
    doc(("abcdefghij", [1, 5, 10])),
    doc(("a2b2c2", [1, 4, 7, 14, 15])),
    doc(("a1b1c1d1", [1, 4])),
    doc(("abcabc2", [1, 12])),
    doc(("z9", [1, 5, 9])),
])
suite.add_many("05_adversarial", [
    doc(("a" + "9" * 6 + "0", [1, 2, 10 ** 9])),
    doc(("a" + "9" * 6 + "0b2", [1, 2, 3])),
    doc(("a9999990xyz", [1, 2, 3])),
    doc(("q2" * 8, [510, 511])),
    doc(("a" * 1000, [1000, 1001])),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 3)):
        source, length = legal_string(rng, rng.randint(1, 10))
        cases.append((source, pick_queries(rng, length, rng.randint(1, 15))))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    all_strings = []
    for size in range(1, 4):
        for code in range(4 ** size):
            value = code
            chars = []
            for _ in range(size):
                chars.append("ab20"[value % 4])
                value //= 4
            all_strings.append("".join(chars))
    for index in range(0, len(all_strings), 12):
        block = all_strings[index:index + 12]
        yield f"g{index:03d}", document(
            [(source, [1, 2, 3, 1000, 10 ** 9]) for source in block])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_missing", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n a3b2c1 \n 2 \n 4 \n 5 \n",
    "1\na3b2c1\n2\n 4 \n\t5\t\n",
    "1\na3b2c1\n2\n+4\n05\n",
])
suite.add_many("11_state", [
    document([("a2", [1, 2]), ("a2", [1, 2])]),
    document([("a2", [1, 2]), ("b3", [1, 3])]),
    document([("b3", [1, 3]), ("a2", [1, 2])]),
])
suite.add_many("12_numeric", [
    doc(("a", [2 ** 63 - 1])),
    doc(("a", [2 ** 31 - 1, 2 ** 31, 2 ** 31 + 1])),
    doc(("a2", [2, 3])),
    doc(("a" * 500 + "2", [1000, 1001])),
])
suite.add("13_long_run", "thousand_letters", document(
    [("ab" * 500, [1, 250, 500, 999, 1000]) for _ in range(10)]))
suite.add("14_extreme", "ten_max_cases", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\na3b2c1\n2\n4\n5", raw=True)
suite.add("15_envelope", "tabs", "1\na3b2c1\n2\n4\t5\n")
suite.add("15_envelope", "leading_zeros", "1\na3b2c1\n2\n0004\n00005\n")
suite.add("15_envelope", "crlf", "1\r\na3b2c1\r\n2\r\n4\r\n5\r\n")
suite.skip("16_recursion", "the expansion runs left to right with no recursion or nesting")
suite.skip("17_memory", "the statement caps the expanded string at 1000 characters")
suite.skip("18_precision", "all arithmetic is exact integer indexing, no floating point")
suite.skip("19_collision", "no hashing, maps or keyed lookups appear in the algorithm")
suite.add_many("20_heuristic_trap", [
    doc(("a" + "9" * 7 + "0", [1, 2, 1000])),
    doc(("a" + "9" * 6 + "0z9", [1, 9, 10])),
    doc(("ab2", [4, 5])),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
