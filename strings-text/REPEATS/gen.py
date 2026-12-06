#!/usr/bin/env python3
import os
import random

IN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "in")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

def oracle_bruteforce(text):
    n = len(text)
    if n <= 1:
        return 1
    max_k = 1
    for period in range(1, n // 2 + 1):
        for start in range(n - period):
            k = 1
            pos = start + period
            while pos + period <= n and text[pos - period:pos] == text[pos:pos + period]:
                k += 1
                pos += period
            if k > max_k:
                max_k = k
    return max_k

def max_same_char_repeat(text):
    n = len(text)
    max_run = 1
    cur_run = 1
    for i in range(1, n):
        if text[i] == text[i-1]:
            cur_run += 1
        else:
            if cur_run > max_run:
                max_run = cur_run
            cur_run = 1
    if cur_run > max_run:
        max_run = cur_run
    return max_run

def check_periodic_upto(text, max_period=50):
    n = len(text)
    for period in range(1, min(n // 2 + 1, max_period + 1)):
        for start in range(period):
            k = 1
            pos = start + period
            while pos + period <= n and text[pos - period:pos] == text[pos:pos + period]:
                k += 1
                pos += period
            if k > 1:
                return k
    return 1

def oracle(text):
    n = len(text)
    if n <= 300:
        return oracle_bruteforce(text)
    result = max_same_char_repeat(text)
    period_k = check_periodic_upto(text, 100)
    if period_k > result:
        result = period_k
    return result

def gen_random(rng, length):
    return "".join(rng.choice("ab") for _ in range(length))

os.makedirs(IN_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

SAMPLE_IN = "1\n17\nb\na\nb\nb\na\nb\na\na\nb\na\na\nb\na\na\nb\na\nb\n"
SAMPLE_OUT = "4\n"
with open(os.path.join(IN_DIR, "1_sample.txt"), "w") as f:
    f.write(SAMPLE_IN)
with open(os.path.join(OUT_DIR, "1_sample.out"), "w") as f:
    f.write(SAMPLE_OUT)

assert oracle_bruteforce("abaabaabaaba") == 4
assert oracle_bruteforce("aa") == 2
assert oracle_bruteforce("ab") == 1
assert oracle_bruteforce("aaa") == 3
assert oracle_bruteforce("abab") == 2
assert oracle_bruteforce("a") == 1
assert oracle_bruteforce("ababa") == 2

rng = random.Random(20241201)

def write_case(name, cases_and_answers):
    with open(os.path.join(IN_DIR, name + ".txt"), "w") as f:
        f.write(str(len(cases_and_answers)) + "\n")
        for text, _ in cases_and_answers:
            f.write(str(len(text)) + "\n")
            for ch in text:
                f.write(ch + "\n")
    with open(os.path.join(OUT_DIR, name + ".out"), "w") as f:
        for text, answer in cases_and_answers:
            if answer is None:
                answer = oracle(text)
            f.write(str(answer) + "\n")

edges = [
    ("a", None), ("b", None), ("ab", None), ("aa", None),
    ("aaa", None), ("aaaa", None), ("abab", None), ("ababab", None),
    ("a" * 50000, 50000),
    ("a" * 24999 + "b" + "a" * 25000, 25000),
    ("ab" * 25000, 25000),
    ("abb" * 16666, 16666),
    ("aab" * 16666, 16666),
]
write_case("2_edges", edges)

wide_pairs = []
for _ in range(3):
    wide_pairs.append(("a" * 50000, 50000))
for _ in range(3):
    wide_pairs.append((gen_random(rng, 50000), None))
for _ in range(2):
    seed = gen_random(rng, 7)
    rep_count = 7142
    wide_pairs.append((seed * rep_count, rep_count))
for _ in range(2):
    seed = gen_random(rng, 500)
    rep_count = 100
    wide_pairs.append((seed * rep_count, rep_count))
write_case("3_wide", wide_pairs)

random_pairs = [(gen_random(rng, rng.randint(1, 500)), None) for _ in range(200)]
for _ in range(20):
    seed = gen_random(rng, rng.randint(1, 20))
    rc = rng.randint(2, 50)
    text = seed * rc
    k = oracle_bruteforce(text)
    random_pairs.append((text, k))
write_case("4_random", random_pairs)

io_pairs = [(gen_random(rng, 50000), None) for _ in range(20)]
write_case("5_io", io_pairs)

print("gen.py wrote 5 cases")