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

CODE = "PK11F"
MAX_DICTIONARY = 150000


def parse(text):
    lines = text.split("\n")
    cursor = 0
    near = set()
    while cursor < len(lines) and lines[cursor].strip():
        rule = lines[cursor].strip()
        rule_character = rule[0]
        for paired in rule[1:].strip():
            near.add((rule_character, paired))
            near.add((paired, rule_character))
        cursor += 1
    while cursor < len(lines) and not lines[cursor].strip():
        cursor += 1
    dictionary = []
    while cursor < len(lines) and lines[cursor].strip():
        dictionary.append(lines[cursor].strip())
        cursor += 1
    while cursor < len(lines) and not lines[cursor].strip():
        cursor += 1
    queries = [line.strip() for line in lines[cursor:] if line.strip()]
    return near, dictionary, queries


def substitution(near, first, second):
    if first == second:
        return 0
    return 1 if (first, second) in near else 2


def distance(near, source, target):
    target_length = len(target)
    previous = [2 * column for column in range(target_length + 1)]
    older = previous[:]
    for row in range(1, len(source) + 1):
        current = [0] * (target_length + 1)
        current[0] = 2 * row
        for column in range(1, target_length + 1):
            best = previous[column] + 2
            inserted = current[column - 1] + 2
            if inserted < best:
                best = inserted
            changed = previous[column - 1] + substitution(near, source[row - 1], target[column - 1])
            if changed < best:
                best = changed
            if (row >= 2 and column >= 2 and source[row - 1] == target[column - 2]
                    and source[row - 2] == target[column - 1]):
                swapped = older[column - 2] + 2
                if swapped < best:
                    best = swapped
            current[column] = best
        older = previous
        previous = current
    return previous[target_length]


def brute_line(near, dictionary, query):
    best = None
    matches = []
    for word in dictionary:
        candidate = distance(near, query, word)
        if best is None or candidate < best:
            best = candidate
            matches = [word]
        elif candidate == best:
            matches.append(word)
    matches.sort()
    return f"{query}:{best}:" + " ".join(matches)


def oracle(text):
    near, dictionary, queries = parse(text)
    dictionary_set = set(dictionary)
    if all(query in dictionary_set for query in queries):
        return "".join(f"{query}:0:{query}\n" for query in queries)
    return "\n".join(brute_line(near, dictionary, query) for query in queries) + "\n"


RULES = "a AqQsSzZ\nb BgGvVnN\np P0);:oO[{\nr R4$fFeEtT\nz ZaAxX\n"

SAMPLE = """a AqQsSzZ
b BgGvVnN
p P0);:oO[{
r R4$fFeEtT
z ZaAxX

a
A
b
B
Z
angel
angle
anger
angry
ABC

x
s
z
xx
xxx
angre
angri
angrt
angel
ACB
BAC
CAB
"""
SAMPLE_OUT = """x:2:A B Z a b
s:1:a
z:1:A Z a
xx:4:A B Z a b
xxx:6:A ABC B Z a b
angre:2:anger angle angry
angri:2:angry
angrt:2:anger angry
angel:0:angel
ACB:2:ABC
BAC:2:ABC
CAB:4:A ABC B
"""
assert oracle(SAMPLE) == SAMPLE_OUT

rng_check = random.Random(808)
for _ in range(120):
    words = set()
    while len(words) < 8:
        words.add("".join(rng_check.choice("abc") for _ in range(rng_check.randrange(1, 5))))
    dictionary = sorted(words)
    queries = ["".join(rng_check.choice("abc") for _ in range(rng_check.randrange(1, 5)))
               for _ in range(6)]
    text = "a b\n\n" + "\n".join(dictionary) + "\n\n" + "\n".join(queries) + "\n"
    oracle(text)

alphabet = "abcdefghijklmnopqrstuv"
grid_words = sorted("".join(choice) for choice in itertools.product(alphabet, repeat=4))
big_dictionary = grid_words[:MAX_DICTIONARY]

cases = []


def add_case(cls, label, text, expected=None, raw=False, seed=""):
    cases.append((cls, label, text, expected, raw, seed))


add_case("01_sample", "sample", SAMPLE, SAMPLE_OUT)

for label, text in [
    ("single", "a A\n\nq\n\na\n"),
    ("near", "a A\n\nq\n\na\nA\n"),
    ("far", "a A\n\nq\n\nb\n"),
    ("short", "a A\n\nqq\n\nq\n"),
    ("long", "a A\n\nq\n\nqq\n"),
    ("one_edit", "a A\n\nabc\n\nabc\nabd\n"),
]:
    add_case("02_tiny", label, text)

for label, text in [
    ("max_word", "z Z\n\n" + "a" * 99 + "\n\n" + "a" * 99 + "\n"),
    ("max_word_edit", "z Z\n\n" + "a" * 99 + "\n\n" + "a" * 98 + "b\n"),
    ("hundred", "a A\n\n" + "a" * 100 + "\n\n" + "a" * 100 + "\n"),
    ("hundred_short", "a A\n\n" + "a" * 100 + "\n\n" + "a" * 99 + "\n"),
    ("empty_short", "a A\n\nq\n\n" + "a" * 100 + "\n"),
]:
    add_case("03_boundary", label, text)

for label, text in [
    ("lengths", "a A\n\n" + "\n".join("a" * length for length in range(1, 21)) + "\n\n" + "a" * 10 + "\n"),
    ("tails", "a A\n\n" + "\n".join("a" * 10 + "b" * tail for tail in range(0, 11)) + "\n\n" + "a" * 10 + "\n"),
    ("cluster", "a A\n\nabc abd abe abf abg\n\nabc\n"),
    ("prefixes", "a A\n\n" + "\n".join("abcdefghij"[:length] for length in range(1, 11)) + "\n\nabcdefghij\n"),
]:
    add_case("04_structured", label, text)

shared = ["prefix" + "aa" + chr(97 + index // 26) + chr(97 + index % 26) for index in range(200)]
add_case("05_adversarial", "shared_prefixes",
         RULES + "\n" + "\n".join(shared) + "\n\n" +
         "\n".join("prefix" + "ab" + chr(97 + index // 26) + chr(97 + index % 26) for index in range(100)) + "\n")
add_case("05_adversarial", "near_chain",
         "a b\nb c\nc d\n\nabcd\n\nabce\nabde\nacde\n")
add_case("05_adversarial", "single_letters",
         RULES + "\n" + "\n".join(chr(97 + index) for index in range(26)) + "\n\n" +
         "\n".join(chr(97 + index) for index in range(0, 26, 2)) + "\n")


def random_text(rng, count):
    words = set()
    while len(words) < 40:
        words.add("".join(rng.choice("abcdef") for _ in range(rng.randrange(2, 8))))
    dictionary = sorted(words)
    queries = ["".join(rng.choice("abcdef") for _ in range(rng.randrange(2, 8)))
               for _ in range(25)]
    return RULES + "\n" + "\n".join(dictionary) + "\n\n" + "\n".join(queries) + "\n"


rng_random = random.Random(909)
for seed in range(32):
    add_case("06_random", f"s{seed:02d}",
             random_text(random.Random(20260000 + seed * 7919), 200), seed=str(seed))

for count in range(1, 6):
    for query in ("a", "b", "c", "ab", "ba"):
        add_case("07_exhaustive", f"d{count}{query}",
                 "a b\n\n" + "\n".join(["a", "b", "c", "ab", "ba"][:count]) + "\n\n" + query + "\n")

max_queries = [big_dictionary[(index * 29) % len(big_dictionary)] for index in range(3000)]
max_text = RULES + "\n" + "\n".join(big_dictionary) + "\n\n" + "\n".join(max_queries) + "\n"
add_case("08_max_input", "exact_lookup", max_text)

base_word = "a" * 100
far_letters = "bcdefghijklmnop"
mutation_words = []
for position in range(80):
    for letter in far_letters:
        mutation_words.append(base_word[:position] + letter + base_word[position + 1:])
add_case("09_max_output", "many_matches",
         RULES + "\n" + "\n".join(mutation_words) + "\n\n" + base_word + "\n")

for label, text in [
    ("blank", "a A\n\nq\n\n\nabc\n"),
    ("spaces", " a  A \n\n q \n\n abc \n"),
    ("tab", "a\tA\n\nq\n\nabc\n"),
    ("crlf", "a A\r\n\r\nq\r\n\r\nabc\r\n"),
    ("around", "\n\na A\n\nq\n\nabc\n\n"),
]:
    add_case("10_format", label, text, raw=True)

add_case("11_state", "ten_same", "a A\n\nq qq qqq\n\n" + "q\n" * 10)
add_case("11_state", "mixed",
         "\n".join([RULES, "", "abc", "abd", "abe", "", "abc", "abf", "abc", ""]))

for label, text in [
    ("max_far", "a A\n\nq\n\n" + "z" * 99 + "\n"),
    ("max_both", "a A\n\n" + "z" * 99 + "\n\n" + "a" * 99 + "\n"),
    ("swap", "a A\n\nab\n\nba\n"),
    ("swap_long", "a A\n\nabc\n\nacb\n"),
]:
    add_case("12_numeric", label, text)

add_case("13_long_run", "many_exact_queries",
         RULES + "\n" + "\n".join(big_dictionary) + "\n\n" +
         "\n".join(big_dictionary[(index * 7) % len(big_dictionary)] for index in range(10000)) + "\n")
add_case("14_extreme", "large_dictionary",
         RULES + "\n" + "\n".join(grid_words[10000:130000]) + "\n\n" +
         "\n".join(grid_words[10000 + (index * 13) % 120000] for index in range(2000)) + "\n")

for label, text in [
    ("no_newline", "a A\n\nq\n\nabc"),
    ("leading_zeros", "a A\n\nq\n\nabc\n"),
    ("trailing_spaces", "a A\n\nq\n\nabc   "),
    ("crlf_no_newline", "a A\r\n\r\nq\r\n\r\nabc"),
]:
    add_case("15_envelope", label, text, raw=True)

add_case("17_memory", "max_dictionary",
         RULES + "\n" + "\n".join(big_dictionary) + "\n\n" + "\n".join(max_queries[:100]) + "\n")
add_case("19_collision", "common_prefix",
         RULES + "\n" + "\n".join("shared" + "a" * 90 + chr(97 + index % 26)
                                  for index in range(400)) + "\n\nshared" + "a" * 90 + "a\n")
add_case("20_heuristic_trap", "transposition",
         "a A\nb B\n\nabcd\n\nabdc\n")

outputs = [oracle(text) for _, _, text, _, _, _ in cases]
max_input = max(len(text) for _, _, text, _, _, _ in cases)
max_output = max(len(output) for output in outputs)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=max_input, max_output_bytes=max_output)
for (cls, label, text, expected, raw, seed), output in zip(cases, outputs):
    suite.add(cls, label, text, expected=expected if expected is not None else output,
              raw=raw, seed=seed)

suite.skip("16_recursion",
           "The trie walk is bounded by the word length and the statement exposes no deeper recursion.")
suite.skip("18_precision",
           "Every cost and distance is a small exact integer; the statement has no floating-point value.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
