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

LETTERS = "abcdefghijklmnopqrstuvwxyz"

SAMPLE_ONE = "2\nlopta\nkugla\n"
SAMPLE_TWO = "4\nlova\nnovac\naron\nsunce\n"
SAMPLE_THREE = ("14\nbranimir\nvladimir\ntom\nkruz\nbred\npit\nzemlja\nnije\n"
                "ravna\nploca\nko\nje\nzapalio\nzito\n")


def document(words):
    return f"{len(words)}\n" + "\n".join(words) + "\n"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    words = sorted(tokens[1:1 + count])
    reversed_words = [word[::-1] for word in words]
    ordered = sorted(reversed_words)
    rank_of = {word: index + 1 for index, word in enumerate(ordered)}
    tree = [0] * (len(ordered) + 1)
    total = 0
    for index, word in enumerate(reversed_words):
        rank = rank_of[word]
        not_greater = 0
        position = rank
        while position > 0:
            not_greater += tree[position]
            position -= position & -position
        total += index - not_greater
        position = rank
        while position <= len(ordered):
            tree[position] += 1
            position += position & -position
    return f"{total}\n"


def brute(words):
    count = 0
    for first, second in itertools.combinations(words, 2):
        if (first < second) != (first[::-1] < second[::-1]):
            count += 1
    return count


def encode(value, length):
    chars = []
    for _ in range(length):
        chars.append(LETTERS[value % 26])
        value //= 26
    return "".join(reversed(chars))


def inverted_words(count, prefix_length=5):
    suffix_length = 10 - prefix_length
    words = []
    for index in range(count):
        prefix = encode(index, prefix_length)
        descending = encode(count - 1 - index, suffix_length)
        words.append(prefix + descending[::-1])
    return words


def random_words(rng, count, max_length=10):
    seen = set()
    while len(seen) < count:
        length = rng.randint(1, max_length)
        seen.add("".join(rng.choice(LETTERS) for _ in range(length)))
    return list(seen)


for trial in range(300):
    generator = random.Random(9100 + trial)
    pool = random_words(generator, generator.randint(2, 7), max_length=3)
    text = document(pool)
    assert int(oracle(text)) == brute(pool), pool

assert oracle(SAMPLE_ONE) == "0\n"
assert oracle(SAMPLE_TWO) == "3\n"
assert oracle(SAMPLE_THREE) == "48\n"

MAX_INPUT = document(inverted_words(100000, 5))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(inverted_words(100000, 4))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "4999950000\n"

suite = Suite("MCHAOS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_ONE)
suite.add("01_sample", "second", SAMPLE_TWO)
suite.add("01_sample", "third", SAMPLE_THREE)

suite.add_many("02_tiny", [
    document(["a", "z"]),
    document(["z", "a"]),
    document(["m", "n", "o"]),
    document(["ac", "ca"]),
])

suite.add_many("03_boundary", [
    document(["a", "b"]),
    document(["abcdefghij", "abcdefghik"]),
    document(["aaaaaaaaaa", "aaaaaaaaaz"]),
    document(["a", "b", "c"]),
])

ordered_words = ["ant", "bee", "cat", "dog", "eel"]
suite.add_many("04_structured", [
    document(ordered_words),
    document(list(reversed(ordered_words))),
    document(["abc" + letter for letter in "abcde"]),
    document(["ab", "ba", "aa", "bb"]),
])

suite.add_many("05_adversarial", [
    document(inverted_words(5000, 3)),
    document(["aaaaaaaaa" + letter for letter in LETTERS] + ["aaaaaaaa"]),
    document(["z" * length for length in range(1, 11)]),
])


def random_block(rng, count):
    return document(random_words(rng, rng.randint(2, 25)))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pool = ["aa", "ab", "ba", "bb"]
    for size in (2, 3):
        for combo in itertools.combinations(pool, size):
            yield f"set{size}_{''.join(combo)}", document(list(combo))
            if size == 2:
                yield f"set{size}_{''.join(reversed(combo))}", document(list(reversed(combo)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_words", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_inverted", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n lopta \n kugla \n",
    "2\r\nlopta\r\nkugla\r\n",
    "\n\n2\n\nlopta\n\nkugla\n\n",
])
suite.add_many("11_state", [
    document(["ac", "bc", "ca"]),
    document(["ca", "bc", "ac"]),
])
suite.add("12_numeric", "above_int32", document(inverted_words(70000, 4)))
suite.add("13_long_run", "shared_prefix", document(
    ["aaaaa" + encode(index, 5) for index in range(100000)]))
suite.add("14_extreme", "random_max", document(
    random_words(random.Random(777), 100000)))
suite.add("15_envelope", "no_final_newline", "2\nab\ncd", raw=True)
suite.add("15_envelope", "tabs", "2\tab\ncd\n")
suite.add("15_envelope", "trailing_spaces", "2\nab \ncd \n")
suite.skip("16_recursion", "the algorithm is an iterative sort and Fenwick scan with no recursion")
suite.add("17_memory", "max_allocation", document(
    ["zzzzz" + encode(index, 5) for index in range(100000)]))
suite.skip("18_precision", "the answer is an exact 64-bit integer count with no floating point")
suite.add("19_collision", "shared_eight_prefix", document(
    ["aaaaaaaa" + encode(index, 2) for index in range(676)]))
suite.skip("20_heuristic_trap", "no greedy choice exists; every pair is counted exactly by inversion counting")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
