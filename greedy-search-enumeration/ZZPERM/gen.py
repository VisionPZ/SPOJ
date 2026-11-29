#!/usr/bin/env python3
import itertools
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALPHABET = "abcdefghij"


def is_zigzag(word):
    if len(word) == 1:
        return True
    if word[0] == word[1]:
        return False
    rising = word[0] < word[1]
    for index in range(1, len(word) - 1):
        if word[index] == word[index + 1]:
            return False
        current = word[index] < word[index + 1]
        if current == rising:
            return False
        rising = current
    return True


def enumerate_zigzags(word):
    counts = [0] * 10
    for ch in word:
        counts[ord(ch) - 97] += 1
    length = len(word)
    found = []
    current = []

    def walk(position, last, direction):
        if position == length:
            found.append("".join(current))
            return
        for letter in range(10):
            if counts[letter] == 0:
                continue
            if position == 0:
                counts[letter] -= 1
                current.append(chr(97 + letter))
                walk(1, letter, 0)
                current.pop()
                counts[letter] += 1
            elif position == 1:
                if letter == last:
                    continue
                after = -1 if letter > last else 1
                counts[letter] -= 1
                current.append(chr(97 + letter))
                walk(2, letter, after)
                current.pop()
                counts[letter] += 1
            else:
                allowed = (direction == 1 and letter > last) or (direction == -1 and letter < last)
                if not allowed:
                    continue
                counts[letter] -= 1
                current.append(chr(97 + letter))
                walk(position + 1, letter, -direction)
                current.pop()
                counts[letter] += 1

    walk(0, -1, 0)
    return found


def oracle_case(word, divisor):
    words = enumerate_zigzags(word)
    selected = [item for rank, item in enumerate(words, 1) if rank % divisor == 0]
    return "\n".join(selected + [str(len(words)), ""])


def oracle(text):
    cases = []
    for line in text.splitlines():
        fields = line.split()
        if len(fields) == 2:
            cases.append((fields[0], int(fields[1])))
    return "\n".join(oracle_case(word, divisor) for word, divisor in cases) + "\n"


def brute_force(word, divisor):
    unique = sorted(set("".join(parts) for parts in itertools.permutations(word)))
    words = [item for item in unique if is_zigzag(item)]
    selected = [item for rank, item in enumerate(words, 1) if rank % divisor == 0]
    return "\n".join(selected + [str(len(words)), ""])


SAMPLE_INPUT = (
    "j 1\n"
    "abc 2\n"
    "aaabc 1\n"
    "aaabb 2\n"
    "aaaaaaaaaaaaaaaaabbbbbbbbbbbbbbbcccdd 123456\n"
)
SAMPLE_OUTPUT = (
    "j\n1\n\n"
    "bac\ncab\n4\n\n"
    "abaca\nacaba\n2\n\n"
    "1\n\n"
    "babacbcabacabadabababababababababadab\n213216\n\n"
)
assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle_case("a", 2) == "1\n"
assert oracle_case("ab", 1) == "ab\nba\n2\n"
assert oracle_case("aa", 1) == "0\n"

rng = random.Random(50512)
for _ in range(120):
    size = rng.randint(1, 8)
    word = "".join(rng.choice("abcde") for _ in range(size))
    divisor = rng.randint(1, 5)
    assert oracle_case(word, divisor) == brute_force(word, divisor)


def write(name, cases):
    input_text = "".join(f"{word} {divisor}\n" for word, divisor in cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


def build():
    write("2_edges", [
        ("a", 1), ("a", 2), ("ab", 1), ("ba", 3), ("aa", 1),
        ("abc", 2), ("aab", 1), ("abcdef", 100), ("aaabb", 2),
    ])
    write("3_wide", [
        ("aaabc", 1), ("aaabb", 2), ("abcde", 3),
        ("aabbcc", 7), ("aaaabbbcc", 25), ("aabbccddee", 50),
    ])
    random_cases = []
    for _ in range(20):
        size = rng.randint(1, 12)
        word = "".join(rng.choice("abcde") for _ in range(size))
        divisor = rng.randint(1, 30)
        random_cases.append((word, divisor))
    write("4_random", random_cases)
    io_cases = [
        ("aaaaaaaaaaaaaaaaabbbbbbbbbbbbbbbcccdd", 123456),
        ("aabbccddeeff", 1000),
        ("abcdeabcdeabcde", 5000),
        ("aaabbbcccdddeee", 1000),
    ]
    write("5_io", io_cases)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)
build()
