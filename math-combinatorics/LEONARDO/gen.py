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

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SAMPLE = "2\nQWERTYUIOPASDFGHJKLZXCVBNM\nABCDEFGHIJKLMNOPQRSTUVWXYZ\n"


def is_square(token):
    image = [ord(letter) - ord("A") for letter in token]
    seen = [False] * 26
    lengths = [0] * 27
    for start in range(26):
        if seen[start]:
            continue
        length = 0
        current = start
        while not seen[current]:
            seen[current] = True
            current = image[current]
            length += 1
        lengths[length] += 1
    return all(lengths[length] % 2 == 0 for length in range(2, 27, 2))


def compose(first, second):
    return tuple(first[second[index]] for index in range(len(first)))


for size in range(1, 7):
    permutations = list(itertools.permutations(range(size)))
    squares = {compose(p, p) for p in permutations}
    for p in permutations:
        token = "".join(ALPHABET[index] for index in p) + ALPHABET[size:]
        assert (p in squares) == is_square(token), (size, p)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        token = tokens[position]
        position += 1
        lines.append("Yes" if is_square(token) else "No")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "No\nYes\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(case + "\n" for case in cases)


def from_cycles(lengths, order=None):
    ordered = list(range(26)) if order is None else list(order)
    image = list(range(26))
    position = 0
    for length in lengths:
        indices = ordered[position:position + length]
        position += length
        for offset in range(length):
            image[indices[offset]] = indices[(offset + 1) % length]
    return "".join(ALPHABET[value] for value in image)


def random_permutation(rng):
    letters = list(ALPHABET)
    rng.shuffle(letters)
    return "".join(letters)


generator = random.Random(20261214)
MAX_INPUT = document([random_permutation(generator) for _ in range(500)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([ALPHABET] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LEONARDO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([from_cycles([2])]),
    document([from_cycles([2, 2])]),
    document([from_cycles([3])]),
    document([from_cycles([4])]),
    document([from_cycles([4, 4])]),
])
suite.add_many("03_boundary", [
    document([ALPHABET]),
    document([from_cycles([26])]),
    document([from_cycles([2] * 13)]),
    document([from_cycles([25])]),
])
suite.add_many("04_structured", [
    document([ALPHABET[::-1]]),
    document([ALPHABET[2:] + ALPHABET[:2]]),
    document([ALPHABET[13:] + ALPHABET[:13]]),
    document([ALPHABET[::2] + ALPHABET[1::2]]),
    document(["QWERTYUIOPASDFGHJKLZXCVBNM"]),
])
suite.add_many("05_adversarial", [
    document([from_cycles([8, 2])]),
    document([from_cycles([6, 6])]),
    document([from_cycles([10, 2, 2])]),
    document([from_cycles([4, 4, 2, 2])]),
    document([from_cycles([12, 2])]),
])

suite.random_cases(lambda rng, count: document(
    [random_permutation(rng) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=12)


def exhaustive_blocks():
    shapes = [[length] for length in range(2, 11)]
    shapes += [[first, second] for first in range(2, 7)
               for second in range(first, 11) if first + second <= 12]
    for index in range(0, len(shapes), 8):
        block = shapes[index:index + 8]
        yield f"g{index:03d}", document([from_cycles(parts) for parts in block])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_hundred_permutations", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_hundred_yes", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n  ABCDEFGHIJKLMNOPQRSTUVWXYZ \n QWERTYUIOPASDFGHJKLZXCVBNM \n",
    "1\r\nABCDEFGHIJKLMNOPQRSTUVWXYZ\r\n",
    "2\nABCDEFGHIJKLMNOPQRSTUVWXYZ\n\n\nQWERTYUIOPASDFGHJKLZXCVBNM\n",
    "2\t\nABCDEFGHIJKLMNOPQRSTUVWXYZ\t\nQWERTYUIOPASDFGHJKLZXCVBNM\n",
])
suite.add_many("11_state", [
    document([ALPHABET, from_cycles([2] * 13), ALPHABET, from_cycles([2] * 13)]),
    document([from_cycles([2] * 13), ALPHABET, from_cycles([2] * 13), ALPHABET]),
])
suite.add_many("12_numeric", [
    "0002\nABCDEFGHIJKLMNOPQRSTUVWXYZ\nQWERTYUIOPASDFGHJKLZXCVBNM\n",
    "0500\n" + "".join(
        (ALPHABET if index % 2 == 0 else from_cycles([2] * 13)) + "\n"
        for index in range(500)),
])
suite.add("13_long_run", "five_hundred_rotations",
          document([from_cycles([26])] * 500))
suite.add("14_extreme", "five_hundred_transpositions",
          document([from_cycles([2] * 13)] * 500))
suite.add("15_envelope", "no_final_newline", "1\nABCDEFGHIJKLMNOPQRSTUVWXYZ",
          raw=True)
suite.add_many("15_envelope", [
    "1 \nABCDEFGHIJKLMNOPQRSTUVWXYZ   \n",
    "1\n\tABCDEFGHIJKLMNOPQRSTUVWXYZ\n",
])
suite.add("16_recursion", "reversed_long_cycle",
          document([from_cycles([26], order=range(25, -1, -1))]))
suite.add("17_memory", "five_hundred_pairs",
          document([from_cycles([2] * 12 + [1, 1])] * 500))
suite.skip("18_precision", "no floating point or wide arithmetic: the decision is pure cycle parity")
suite.skip("19_collision", "cycle lengths are counted in a 27-slot array with no hashing")
suite.add_many("20_heuristic_trap", [
    document([from_cycles([4, 2])]),
    document([from_cycles([6, 2])]),
    document([from_cycles([4, 2, 2, 2])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
