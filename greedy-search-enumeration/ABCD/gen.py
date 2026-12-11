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

COLORS = "ABCD"
SAMPLE = "1\nCB\n"


def valid(first, second):
    if len(second) != len(first):
        return False
    n = len(first) // 2
    counts = [0] * 4
    for a, b in zip(first, second):
        if a == b or not ('A' <= b <= 'D'):
            return False
        counts[ord(a) - 65] += 1
        counts[ord(b) - 65] += 1
    if any(count != n for count in counts):
        return False
    return all(second[index] != second[index - 1] for index in range(1, len(second)))


def construct(first):
    previous = -1
    out = []
    for pair in range(len(first) // 2):
        left = ord(first[2 * pair]) - 65
        right = ord(first[2 * pair + 1]) - 65
        complement = [color for color in range(4) if color != left and color != right]
        low, high = complement
        if low != previous:
            out += [low, high]
            previous = high
        else:
            out += [high, low]
            previous = low
    return ''.join(COLORS[color] for color in out)


def brute(first):
    n = len(first) // 2
    need = [n] * 4
    for character in first:
        need[ord(character) - 65] -= 1
    memo = {}

    def solve(position, previous, state):
        if position == len(first):
            return all(value == 0 for value in state)
        key = (position, previous, state)
        if key in memo:
            return memo[key]
        forbidden = ord(first[position]) - 65
        found = False
        for color in range(4):
            if color == forbidden or color == previous or state[color] <= 0:
                continue
            following = list(state)
            following[color] -= 1
            if solve(position + 1, color, tuple(following)):
                found = True
                break
        memo[key] = found
        return found

    return solve(0, -1, tuple(need))


def legal_rows(length):
    for characters in itertools.product(COLORS, repeat=length):
        if all(characters[index] != characters[index - 1] for index in range(1, length)):
            yield ''.join(characters)


for length in (2, 4, 6, 8):
    for first in legal_rows(length):
        second = construct(first)
        assert valid(first, second), (first, second)
        assert brute(first), first


def oracle(text):
    tokens = text.split()
    lines = []
    position = 0
    while position < len(tokens):
        n = int(tokens[position])
        first = tokens[position + 1]
        position += 2
        assert len(first) == 2 * n, (n, first)
        lines.append(construct(first))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "AD\n"


def document(first):
    return f"{len(first) // 2}\n{first}\n"


def random_first_row(generator, length):
    row = [generator.choice(COLORS)]
    while len(row) < length:
        row.append(generator.choice([color for color in COLORS if color != row[-1]]))
    return ''.join(row)


generator = random.Random(20261211)

MAX_INPUT = document(random_first_row(generator, 100000))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document("AB" * 50000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ABCD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("AB"),
    document("AC"),
    document("CD"),
])
suite.add_many("03_boundary", [
    document("ABCD" * 25000),
    document("AC" * 50000),
    document("ABC" * 33333 + "A"),
])
suite.add_many("04_structured", [
    document("ABABABAB"),
    document("ABCDABCD"),
    document("ABACABAC"),
])
suite.add_many("05_adversarial", [
    document("ABACAD"),
    document("ABABCBCD"),
])
suite.random_cases(lambda rng, count: document(
    random_first_row(rng, 2 * rng.randint(1, 50000))), seeds=32, per_seed=1)


def exhaustive_rows():
    index = 0
    for length in (4, 6):
        for first in legal_rows(length):
            if all(character in "ABC" for character in first):
                yield f"g{index:03d}", document(first)
                index += 1


suite.exhaustive_cases(exhaustive_rows)
suite.add("08_max_input", "max_row", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n CB \n",
    "1\r\nCB\r\n",
    "01\nCB\n",
    "2\tABAD\t\n",
])
suite.add_many("12_numeric", [
    document("AD"),
    document(random_first_row(random.Random(777), 100000)),
])
suite.add("13_long_run", "repeated_block", document("ACBD" * 25000))
suite.add("14_extreme", "combined_maxima",
          document(random_first_row(random.Random(424242), 100000)))
suite.add("15_envelope", "no_final_newline", "1\nCB", raw=True)
suite.add("15_envelope", "tabs", "1\tCB\n")
suite.skip("11_state", "the judge runs one table per file, so no state can leak between cases")
suite.skip("16_recursion", "the construction is a single iterative pass over 2N columns")
suite.skip("17_memory", "two static rows of 100000 characters are the whole state")
suite.skip("18_precision", "the construction uses only colour indices, no arithmetic")
suite.skip("19_collision", "no hashing or keyed lookup in the construction")
suite.add_many("20_heuristic_trap", [
    document("ACBD"),
    document("ABABACAD"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
