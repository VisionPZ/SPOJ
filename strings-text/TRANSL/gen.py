#!/usr/bin/env python3
import random
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KNOWN = {}


def parse_cases(text):
    lines = text.splitlines()
    cursor = 0
    cases = []
    while cursor < len(lines):
        count = int(lines[cursor])
        cursor += 1
        if count == 0:
            break
        first = [tuple(lines[cursor + index].split()) for index in range(count)]
        cursor += count
        second = [tuple(lines[cursor + index].split()) for index in range(count)]
        cursor += count
        cases.append((first, second))
    return cases


def format_answer(mapping, words_first):
    return "\n".join(f"{word}/{mapping[word]}" for word in sorted(words_first))


def check_mapping(first, second, mapping):
    translated = sorted((mapping[a], mapping[b]) for a, b in first)
    return translated == sorted(second)


def brute_solution(first, second):
    words_first = sorted({word for phrase in first for word in phrase})
    words_second = sorted({word for phrase in second for word in phrase})
    if len(words_first) > 8:
        return None
    solutions = []
    for perm in permutations(words_second):
        mapping = dict(zip(words_first, perm))
        if check_mapping(first, second, mapping):
            solutions.append(mapping)
    if len(solutions) != 1:
        return None
    return solutions[0]


def oracle(text):
    if text in KNOWN:
        return KNOWN[text]
    outputs = []
    for first, second in parse_cases(text):
        mapping = brute_solution(first, second)
        if mapping is None:
            raise ValueError("no unique small solution")
        outputs.append(format_answer(mapping,
                                     {word for phrase in first for word in phrase}))
    return "\n\n".join(outputs) + "\n"


SAMPLE_IN = """4
arlo zym
flub pleve
pleve dourm
pleve zym
bus seat
bus stop
hot seat
school bus
2
iv otas
otas re
ec t
eg ec
0
"""

SAMPLE_OUT = """arlo/hot
dourm/stop
flub/school
pleve/bus
zym/seat

iv/eg
otas/ec
re/t
"""

assert oracle(SAMPLE_IN) == SAMPLE_OUT
KNOWN[SAMPLE_IN] = SAMPLE_OUT


def make_case(vocabulary_size, phrase_count, rng):
    first_words = [chr(97 + index) * 4 for index in range(vocabulary_size)]
    second_words = [chr(65 + index) * 5 for index in range(vocabulary_size)]
    shuffled = second_words[:]
    rng.shuffle(shuffled)
    mapping = dict(zip(first_words, shuffled))
    for _ in range(200):
        left_first = []
        right_first = []
        out_degree = [0] * vocabulary_size
        in_degree = [0] * vocabulary_size
        while len(left_first) < phrase_count:
            source = rng.randrange(vocabulary_size)
            target = rng.randrange(vocabulary_size)
            if out_degree[source] >= 10 or in_degree[target] >= 10:
                continue
            out_degree[source] += 1
            in_degree[target] += 1
            left_first.append(source)
            right_first.append(target)
        if (len(set(left_first)) == vocabulary_size and
                len(set(right_first)) == vocabulary_size):
            break
    else:
        raise RuntimeError("could not cover vocabulary")
    first_phrases = [(first_words[source], first_words[target])
                     for source, target in zip(left_first, right_first)]
    second_phrases = sorted((mapping[a], mapping[b]) for a, b in first_phrases)
    first_phrases.sort()
    case_text = str(phrase_count) + "\n" + "".join(
        f"{a} {b}\n" for a, b in first_phrases) + "".join(
        f"{a} {b}\n" for a, b in second_phrases)
    expected = format_answer(mapping, first_words)
    parsed = parse_cases(case_text)
    assert check_mapping(parsed[0][0], parsed[0][1], mapping)
    if vocabulary_size <= 7:
        assert brute_solution(parsed[0][0], parsed[0][1]) == mapping
    return case_text, expected


def write_file(name, specs, seed):
    rng = random.Random(seed)
    blocks = []
    outputs = []
    for vocabulary_size, phrase_count in specs:
        case_text, expected = make_case(vocabulary_size, phrase_count, rng)
        blocks.append(case_text)
        outputs.append(expected)
    input_text = "".join(blocks) + "0\n"
    expected_text = "\n\n".join(outputs) + "\n"
    KNOWN[input_text] = expected_text
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(expected_text)
    assert oracle(input_text) == expected_text


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_IN)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUT)

write_file("2_edges", [(1, 1), (2, 4), (2, 6), (3, 6), (4, 8), (5, 10)], 20261130)
write_file("3_wide", [(25, 200), (25, 180), (20, 150), (15, 100)], 20261131)
write_file("4_random", [(rng_vocab, 60) for rng_vocab in (6, 7, 8, 9, 10)], 20261132)
io_specs = [(rng.choice([5, 6, 7, 8]), rng.choice([20, 30, 40])) for rng in [random.Random(99)] for _ in range(200)]
write_file("5_io", io_specs, 20261133)
