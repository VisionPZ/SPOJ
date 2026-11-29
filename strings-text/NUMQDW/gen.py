#!/usr/bin/env python3
import random
from itertools import product
from math import comb, factorial, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MOD = 4242
LETTERS = "ABCDEF"


def occurrences(word, alphabet_size):
    first = [-1] * alphabet_size
    last = [-1] * alphabet_size
    counts = [0] * alphabet_size
    for index, char in enumerate(word):
        letter = ord(char) - 65
        if 0 <= letter < alphabet_size:
            if first[letter] < 0:
                first[letter] = index
            last[letter] = index
            counts[letter] += 1
    return first, last, counts


def is_chain(subset, first, last):
    for pos, letter_a in enumerate(subset):
        for letter_b in subset[pos + 1:]:
            if (first[letter_a] > last[letter_b]) == (first[letter_b] > last[letter_a]):
                return False
    return True


def chain_count(length, free_count, subset, first, last, counts):
    if not subset:
        return pow(free_count, length, MOD)
    repeatable = [letter for letter in subset if counts[letter] == 1]
    single = len(subset) - len(repeatable)
    block_count = len(subset)
    if not repeatable:
        return comb(length, block_count) * pow(free_count, length - block_count, MOD) % MOD if length >= block_count else 0
    degree = len(repeatable) - 1
    polynomial = lambda value: prod(value - single - 1 - index for index in range(degree))
    work_mod = factorial(degree) * MOD
    differences = []
    current = [polynomial(value) % work_mod for value in range(degree + 1)]
    for _ in range(degree + 1):
        differences.append(current[0])
        current = [current[index + 1] - current[index] for index in range(len(current) - 1)]
    full = 0
    for order, difference in enumerate(differences):
        if order > length:
            continue
        full += difference * comb(length, order) * pow(1 + free_count, length - order, work_mod)
    full %= work_mod
    correction = 0
    for placed in range(min(block_count, length + 1)):
        correction += comb(length, placed) * pow(free_count, length - placed, work_mod) * polynomial(placed)
    correction %= work_mod
    return ((full - correction) % work_mod) // factorial(degree)


def oracle(text):
    lines = text.splitlines()
    cursor = 0
    case_count = int(lines[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        bounds = lines[cursor].split()
        length = int(bounds[0])
        alphabet_size = int(bounds[1])
        cursor += 1
        word = lines[cursor].strip()
        cursor += 1
        first, last, counts = occurrences(word, alphabet_size)
        restricted = [letter for letter in range(alphabet_size) if first[letter] >= 0]
        free_count = alphabet_size - len(restricted)
        total = 0
        for mask in range(1 << len(restricted)):
            subset = [restricted[index] for index in range(len(restricted))
                      if mask & (1 << index)]
            if is_chain(subset, first, last):
                total += chain_count(length, free_count, subset, first, last, counts)
        answers.append(str(total % MOD))
    return "\n".join(answers) + "\n"


def lcs_length(first_word, second_word):
    previous = [0] * (len(second_word) + 1)
    for char_a in first_word:
        current = [0]
        for index, char_b in enumerate(second_word):
            if char_a == char_b:
                current.append(previous[index] + 1)
            else:
                current.append(max(previous[index + 1], current[index]))
        previous = current
    return previous[-1]


def brute(length, alphabet_size, word):
    total = 0
    for candidate in product(LETTERS[:alphabet_size], repeat=length):
        if lcs_length(word, "".join(candidate)) <= 1:
            total += 1
    return total


SAMPLE_IN = "3\n3 3\nABC\n4 4\nCADDCAD\n100 3\nA\n"
SAMPLE_OUT = "10\n13\n2223\n"

assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("1\n0 4\nAAAA\n") == "1\n"
assert oracle("1\n1 6\nABCDEF\n") == "6\n"
for length in range(0, 6):
    for alphabet_size in (1, 2, 3):
        for word in ("A" * min(length + 1, 4), LETTERS[:alphabet_size],
                     "A" * alphabet_size, LETTERS[:alphabet_size][::-1]):
            expected = brute(length, alphabet_size, word)
            assert oracle(f"1\n{length} {alphabet_size}\n{word}\n") == f"{expected}\n"


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(
        f"{length} {alphabet_size}\n{word}\n"
        for length, alphabet_size, word in cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


def build():
    biggest = 2 ** 31 - 1
    write("2_edges", [(0, 1, "A"), (1, 1, "A"), (0, 6, "ABCDEF"),
                      (1, 6, "ABCDEF"), (2, 2, "AB"), (3, 6, "ABBA"),
                      (5, 1, "A"), (biggest, 1, "A")])
    write("3_wide", [(biggest, 6, "ABCDEF"), (biggest, 6, "FEDCBA"),
                     (biggest, 6, "ABABAB"), (biggest, 5, "ABCDE"),
                     (biggest - 1, 6, "AABBCC")])
    rng = random.Random(20261129)
    random_cases = []
    for _ in range(20):
        alphabet_size = rng.randint(1, 6)
        word = "".join(rng.choice(LETTERS[:alphabet_size])
                       for _ in range(rng.randint(1, 12)))
        random_cases.append((rng.randint(0, biggest), alphabet_size, word))
    write("4_random", random_cases)
    io_cases = []
    for _ in range(2000):
        alphabet_size = rng.randint(1, 6)
        word = "".join(rng.choice(LETTERS[:alphabet_size])
                       for _ in range(rng.randint(1, 6)))
        io_cases.append((rng.randint(0, 40), alphabet_size, word))
    write("5_io", io_cases)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", [(3, 3, "ABC"), (4, 4, "CADDCAD"), (100, 3, "A")])
assert (ROOT / "in" / "1_sample.txt").read_text() == SAMPLE_IN
assert (ROOT / "out" / "1_sample.out").read_text() == SAMPLE_OUT
build()
