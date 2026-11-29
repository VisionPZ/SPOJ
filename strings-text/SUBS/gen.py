#!/usr/bin/env python3
import random
from pathlib import Path
from bisect import bisect_right

ROOT = Path(__file__).resolve().parent
LETTERS = "abcdefghijklmnopqrstuvwxyz"


def is_subsequence(target, source):
    cursor = 0
    for ch in source:
        if cursor < len(target) and ch == target[cursor]:
            cursor += 1
    return cursor == len(target)


def brute_force(pattern, source):
    copies = 0
    while True:
        expanded = "".join(ch * (copies + 1) for ch in pattern)
        if not is_subsequence(expanded, source):
            return copies
        copies += 1


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        pattern = tokens[cursor]
        source = tokens[cursor + 1]
        cursor += 2
        positions = {letter: [] for letter in set(pattern)}
        for index, ch in enumerate(source):
            if ch in positions:
                positions[ch].append(index)
        high = len(source) // len(pattern)
        for ch in set(pattern):
            high = min(high, len(positions[ch]) // pattern.count(ch))
        low = 0
        while low < high:
            middle = (low + high + 1) // 2
            source_pos = -1
            possible = True
            for ch in pattern:
                occurrences = positions[ch]
                for _ in range(middle):
                    rank = bisect_right(occurrences, source_pos)
                    if rank == len(occurrences):
                        possible = False
                        break
                    source_pos = occurrences[rank]
                if not possible:
                    break
            if possible:
                low = middle
            else:
                high = middle - 1
        answers.append(str(low))
    return "\n".join(answers) + "\n"


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(
        f"{pattern}\n{source}\n" for pattern, source in cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


SAMPLE = [("abc", "aabbcc"), ("abc", "bbccc"), ("abcdef", "abc")]
assert oracle("3\nabc\naabbcc\nabc\nbbccc\nabcdef\nabc\n") == "2\n0\n0\n"
assert oracle("1\na\naaa\n") == "3\n"
assert oracle("1\naa\naaa\n") == "1\n"
assert oracle("1\nabc\naaabbzbccc\n") == "3\n"

random.seed(20261129)
for _ in range(400):
    pattern = "".join(random.choice("abc") for _ in range(random.randint(1, 5)))
    source = "".join(random.choice("abc") for _ in range(random.randint(1, 12)))
    text = f"1\n{pattern}\n{source}\n"
    assert oracle(text).strip() == str(brute_force(pattern, source))


def build():
    write("2_edges", [
        ("a", "a"), ("a", "zzzzz"), ("z", "abc"), ("aa", "aaa"),
        ("aba", "aabaa"), ("abc", "aabbcc"), ("abab", "abababab"),
        ("zyx", "xxyyzz"), ("abcdef", "abc"), ("q", "q" * 500),
    ])
    wide_pattern = "".join(LETTERS[index % 26] for index in range(1000))
    wide_source = "".join(LETTERS[index % 26] for index in range(500010))
    write("3_wide", [(wide_pattern, wide_source), ("a" * 2000, "a" * 500010)])
    rng = random.Random(77341)
    random_cases = []
    for _ in range(8):
        pattern = "".join(rng.choice("abcde") for _ in range(rng.randint(1, 40)))
        source = "".join(rng.choice("abcde") for _ in range(rng.randint(1, 20000)))
        random_cases.append((pattern, source))
    write("4_random", random_cases)
    io_cases = []
    for case_index in range(20):
        pattern = "".join(rng.choice(LETTERS[:10]) for _ in range(200))
        source = "".join(rng.choice(LETTERS[:10]) for _ in range(100000))
        io_cases.append((pattern, source))
    write("5_io", io_cases)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", SAMPLE)
build()
