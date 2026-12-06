#!/usr/bin/env python3
import os
import random

IN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "in")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

def distinct_substrings_oracle(text):
    result = set()
    for i in range(len(text)):
        for j in range(i + 1, len(text) + 1):
            result.add(text[i:j])
    return len(result)

oracle_assertions = [
    ("hello", 14),
    ("aaaa", 4),
    ("ababa", 9),
    ("abc", 6),
    ("a", 1),
]
for text, expected in oracle_assertions:
    assert distinct_substrings_oracle(text) == expected, (text, expected)

def write_case(name, texts):
    with open(os.path.join(IN_DIR, name + ".txt"), "w") as handle:
        handle.write(str(len(texts)) + "\n")
        for text in texts:
            handle.write(text + "\n")
    with open(os.path.join(OUT_DIR, name + ".out"), "w") as handle:
        handle.write("\n".join(str(distinct_substrings_oracle(t)) for t in texts) + "\n")

os.makedirs(IN_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

sample_texts = ["ABABA", "ABC"]
assert distinct_substrings_oracle("ABABA") == 9
assert distinct_substrings_oracle("ABC") == 6
write_case("1_sample", sample_texts)

edge_texts = [
    "a",
    "ab",
    "abcdefghijklmnopqrstuvwxyz",
    "aaaaaaaaab",
    "aaaaaaaaaa",
    "ababababab",
    "zyxwvutsrqponmlkjihgfedcba",
]
write_case("2_edges", edge_texts)

rng = random.Random(20241201)
wide_texts = []
for _ in range(50):
    length = rng.randint(1, 500)
    alphabet_size = rng.randint(2, 26)
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:alphabet_size]
    wide_texts.append("".join(rng.choice(alphabet) for _ in range(length)))
write_case("3_wide", wide_texts)

random_texts = []
for _ in range(500):
    length = rng.randint(1, 100)
    alphabet_size = rng.randint(2, 26)
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:alphabet_size]
    random_texts.append("".join(rng.choice(alphabet) for _ in range(length)))
write_case("4_random", random_texts)

io_texts = []
for _ in range(200):
    length = rng.randint(1, 100)
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    io_texts.append("".join(rng.choice(alphabet) for _ in range(length)))
write_case("5_io", io_texts)

print("gen.py wrote 5 cases")