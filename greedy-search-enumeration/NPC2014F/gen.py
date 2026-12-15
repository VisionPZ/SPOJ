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

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
MAX_N = 100000
IMPOSSIBLE = "Andy rapopo"

SAMPLE = "5\naabac\n3\n1 a\n1 b\n1 c\n"
SAMPLE_OUT = "3\n"


def answer(field, requirements):
    need = {letter: amount for letter, amount in requirements.items() if amount > 0}
    unsatisfied = len(need)
    counts = {}
    best = len(field) + 1
    left = 0
    for right, letter in enumerate(field):
        counts[letter] = counts.get(letter, 0) + 1
        if letter in need and counts[letter] == need[letter]:
            unsatisfied -= 1
        while unsatisfied == 0:
            best = min(best, right - left + 1)
            out = field[left]
            counts[out] -= 1
            if out in need and counts[out] == need[out] - 1:
                unsatisfied += 1
            left += 1
    return str(best) if best <= len(field) else IMPOSSIBLE


def brute(field, requirements):
    best = None
    for left in range(len(field)):
        counts = {}
        for right in range(left, len(field)):
            letter = field[right]
            counts[letter] = counts.get(letter, 0) + 1
            if all(counts.get(letter, 0) >= amount
                   for letter, amount in requirements.items()):
                length = right - left + 1
                if best is None or length < best:
                    best = length
                break
    return str(best) if best is not None else IMPOSSIBLE


for trial in range(300):
    generator = random.Random(9000 + trial)
    length = generator.randint(1, 14)
    field = "".join(generator.choice("abc") for _ in range(length))
    letters = generator.sample("abc", generator.randint(1, 3))
    requirements = {letter: generator.randint(1, 5) for letter in letters}
    assert answer(field, requirements) == brute(field, requirements), (field, requirements)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    n = int(tokens[0])
    field = tokens[1]
    k = int(tokens[2])
    requirements = {}
    position = 3
    for _ in range(k):
        amount = int(tokens[position])
        letter = tokens[position + 1]
        position += 2
        requirements[letter] = max(requirements.get(letter, 0), amount)
    return answer(field[:n], requirements) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("10\naaxbcxyabc\n3\n1 a\n1 b\n1 c\n") == brute("aaxbcxyabc", {"a": 1, "b": 1, "c": 1}) + "\n"
assert oracle("10\naaxbcxyabc\n3\n2 a\n1 b\n1 c\n") == brute("aaxbcxyabc", {"a": 2, "b": 1, "c": 1}) + "\n"


def document(field, requirements):
    lines = [str(len(field)), field, str(len(requirements))]
    for letter in sorted(requirements):
        lines.append(f"{requirements[letter]} {letter}")
    return "\n".join(lines) + "\n"


max_generator = random.Random(20261214)
MAX_STRING = "".join(max_generator.choices(ALPHABET, k=MAX_N))
MAX_INPUT = document(MAX_STRING, {letter: MAX_N for letter in ALPHABET})
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_DOC = document("a", {"a": 2})
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_DOC)
MAX_INPUT_BYTES = len(MAX_INPUT.encode("ascii"))
MAX_OUTPUT_BYTES = len(MAX_OUTPUT_EXPECTED.encode("ascii"))

CYCLED = ALPHABET * (MAX_N // 26) + ALPHABET[:MAX_N % 26]
CYCLED_COUNTS = {letter: CYCLED.count(letter) for letter in ALPHABET}

suite = Suite("NPC2014F", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document("a", {"a": 1}),
    document("a", {"b": 1}),
    document("ab", {"a": 1, "b": 1}),
    document("aa", {"a": 2}),
    document("abc", {"a": 1, "b": 1, "c": 1}),
    document("z", {"z": 1}),
])

suite.add_many("03_boundary", [
    document("a" * MAX_N, {"a": MAX_N}),
    document("b" + "a" * (MAX_N - 1), {"a": MAX_N - 1}),
    document("a" * (MAX_N - 1) + "b", {"a": MAX_N - 1, "b": 1}),
    document("ab", {"a": 2}),
    document("a", {"a": MAX_N}),
])

suite.add_many("04_structured", [
    document("a" * 500 + "b" * 500 + "c" * 500, {"a": 1, "b": 1, "c": 1}),
    document("c" * 500 + "b" * 500 + "a" * 500, {"a": 1, "b": 1, "c": 1}),
    document("ab" * 500, {"a": 1, "b": 1}),
    document("a" * 1000 + "b" * 1000, {"a": 1000, "b": 1}),
    document(ALPHABET * 100, {letter: 100 for letter in ALPHABET}),
])

suite.add_many("05_adversarial", [
    document("a" * (MAX_N - 1) + "c", {"a": MAX_N - 1, "c": 1}),
    document("b" + "a" * (MAX_N - 1), {"a": MAX_N - 1, "b": 1}),
    document("ab" * (MAX_N // 2), {"a": MAX_N // 2, "b": MAX_N // 2}),
    document(("a" * 99 + "b") * 1000, {"a": 990, "b": 10}),
    document("c" * 25000 + "a" * 25000 + "b" * 25000 + "a" * 25000,
             {"a": 50000, "b": 1}),
])


def random_block(generator, count):
    style = generator.randrange(4)
    if style == 0:
        letters = ALPHABET[: generator.randint(1, 3)]
        length = generator.randint(2, 12)
    elif style == 1:
        letters = ALPHABET[: generator.randint(2, 6)]
        length = generator.randint(13, 200)
    elif style == 2:
        letters = ALPHABET[: generator.randint(3, 10)]
        length = generator.randint(201, 5000)
    else:
        letters = ALPHABET
        length = generator.randint(5001, 50000)
    field = "".join(generator.choices(letters, k=length))
    chosen = generator.sample(letters, generator.randint(1, min(count, 4, len(letters))))
    requirements = {}
    for letter in chosen:
        requirements[letter] = generator.randint(1, min(MAX_N, length + 10))
    return document(field, requirements)


suite.random_cases(random_block, seeds=32, per_seed=6)


def exhaustive_blocks():
    index = 0
    for length in (2, 3):
        for bits in range(2 ** length):
            field = "".join("ab"[(bits >> position) & 1] for position in range(length))
            for requirements in ({"a": 1}, {"b": 1}, {"a": 1, "b": 2}, {"b": 3}):
                yield f"g{index:03d}", document(field, requirements)
                index += 1


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "full_alphabet", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "impossible", MAX_OUTPUT_DOC, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 5 \n aabac \n 3 \n 1 a \n 1 b \n 1 c \n",
    "5\r\naabac\r\n3\r\n1 a\r\n1 b\r\n1 c\r\n",
    "6\naabaca\n3\n1 a\n1 b\n1 c",
])

suite.skip("11_state", "the statement defines one test case per run, so no state can leak between cases")

suite.add_many("12_numeric", [
    document("a" * MAX_N, {"a": MAX_N - 1}),
    document("b" * MAX_N, {"b": MAX_N, "a": 1}),
    document("ab" * (MAX_N // 2), {"a": MAX_N // 2}),
])

suite.add("13_long_run", "one_letter", document("y" * MAX_N, {"y": MAX_N}))
suite.add("14_extreme", "exact_counts", document(CYCLED, CYCLED_COUNTS))

suite.add("15_envelope", "no_final_newline", "5\naabac\n3\n1 a\n1 b\n1 c", raw=True)
suite.add("15_envelope", "tabs", "5\naabac\n3\n1\ta\n1\tb\n1\tc\n")
suite.add("15_envelope", "leading_zeros", "00005\naabac\n03\n01 a\n1 b\n1 c\n")
suite.add("15_envelope", "trailing_spaces", "5 \naabac \n3 \n1 a \n1 b \n1 c \n")

suite.skip("16_recursion", "the algorithm is a flat index loop over the string, so no recursion exists to deepen")

suite.add("17_memory", "largest_string", document("m" * MAX_N, {"m": 1}))

suite.skip("18_precision", "all quantities are whole letter counts below 100001, exact in 32-bit integers")
suite.skip("19_collision", "the solution indexes a fixed 26-slot array, so no hash key can collide")

suite.add_many("20_heuristic_trap", [
    document("baab", {"a": 2}),
    document("cbacbab", {"a": 2, "b": 1}),
    document("x" * 10 + "a" * 5 + "b" + "a" * 5, {"a": 10, "b": 1}),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
