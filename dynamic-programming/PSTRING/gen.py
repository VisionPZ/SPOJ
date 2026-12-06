#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent

def build_prefix_function(pattern):
    pattern_len = len(pattern)
    pi = [0] * pattern_len
    for idx in range(1, pattern_len):
        match_len = pi[idx - 1]
        while match_len > 0 and pattern[idx] != pattern[match_len]:
            match_len = pi[match_len - 1]
        if pattern[idx] == pattern[match_len]:
            match_len += 1
        pi[idx] = match_len
    return pi

def min_deletions(text, pattern):
    text_len = len(text)
    pattern_len = len(pattern)
    if pattern_len == 0:
        return 0
    pi = build_prefix_function(pattern)
    trans = [[0] * 26 for _ in range(pattern_len + 1)]
    for state in range(pattern_len + 1):
        for letter in range(26):
            ch = chr(ord('a') + letter)
            if state < pattern_len and ch == pattern[state]:
                trans[state][letter] = state + 1
            elif state == 0:
                trans[state][letter] = 0
            else:
                fallback = pi[state - 1]
                while fallback > 0 and pattern[fallback] != ch:
                    fallback = pi[fallback - 1]
                if pattern[fallback] == ch:
                    fallback += 1
                trans[state][letter] = fallback
    for letter in range(26):
        trans[pattern_len][letter] = pattern_len
    INF = 10 ** 9
    current = [INF] * (pattern_len + 1)
    current[0] = 0
    for idx in range(text_len):
        letter = ord(text[idx]) - ord('a')
        nxt = [INF] * (pattern_len + 1)
        for state in range(pattern_len):
            if current[state] >= INF:
                continue
            keep_state = trans[state][letter]
            if keep_state < pattern_len:
                if current[state] < nxt[keep_state]:
                    nxt[keep_state] = current[state]
            delete_cost = current[state] + 1
            if delete_cost < nxt[state]:
                nxt[state] = delete_cost
        current = nxt
    answer = INF
    for state in range(pattern_len):
        if current[state] < answer:
            answer = current[state]
    return answer

def oracle(text):
    lines = text.strip().splitlines()
    if not lines:
        return ""
    out_lines = []
    idx = 0
    while idx < len(lines):
        x = lines[idx].strip()
        if not x:
            idx += 1
            continue
        if idx + 1 >= len(lines):
            break
        y = lines[idx + 1].strip()
        if not y:
            idx += 2
            continue
        out_lines.append(str(min_deletions(x, y)))
        idx += 2
    return "\n".join(out_lines) + ("\n" if out_lines else "")

assert min_deletions("abcd", "abc") == 1
assert min_deletions("abcde", "xyz") == 0
assert min_deletions("aaaaa", "aa") == 4
assert min_deletions("ababab", "aba") == 1
assert min_deletions("abcabc", "abc") == 2
assert min_deletions("a", "a") == 1

def write_case(name, pairs):
    text = "\n".join(f"{x}\n{y}" for x, y in pairs) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(text))

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

write_case("1_sample", [
    ("abcd", "abc"),
    ("abcde", "xyz"),
    ("aaaaa", "aa"),
    ("abcabc", "abc"),
])

write_case("2_edges", [
    ("a", "a"),
    ("a", "b"),
    ("b", "a"),
    ("aaaa", "aaaa"),
    ("ababa", "aba"),
    ("aaaaaaaaaa", "aaaaaaaaab"),
    ("abcde", "cdef"),
    ("aaaa", "aa"),
    ("z", "zz"),
])

rng = random.Random(2026)
letters = "abcdefghijklmnopqrstuvwxyz"

def make_random(rng, length):
    return "".join(rng.choice(letters) for _ in range(length))

def make_with_pattern(rng, length, pattern):
    plen = len(pattern)
    result = []
    pos = 0
    while pos < length:
        if rng.random() < 0.3 and pos + plen <= length:
            result.append(pattern)
            pos += plen
        else:
            result.append(rng.choice(letters))
            pos += 1
    return "".join(result)

wide_pairs = []
for _ in range(10):
    x = make_random(rng, 200)
    y = make_random(rng, 20)
    wide_pairs.append((x, y))
for _ in range(5):
    y = make_random(rng, 10)
    x = make_with_pattern(rng, 200, y)
    wide_pairs.append((x, y))
for _ in range(5):
    y = make_random(rng, 50)
    x = make_random(rng, 200)
    wide_pairs.append((x, y))
write_case("3_wide", wide_pairs)

random_pairs = []
for _ in range(100):
    xlen = rng.randint(10, 200)
    ylen = rng.randint(1, min(20, xlen))
    x = make_random(rng, xlen)
    y = make_random(rng, ylen)
    if rng.random() < 0.2:
        idx = rng.randint(0, xlen - ylen)
        x = x[:idx] + y + x[idx + ylen:]
    random_pairs.append((x, y))
write_case("4_random", random_pairs)

io_pairs = []
for _ in range(1000):
    xlen = rng.randint(50, 100)
    ylen = rng.randint(1, 10)
    x = make_random(rng, xlen)
    y = make_random(rng, ylen)
    io_pairs.append((x, y))
write_case("5_io", io_pairs)