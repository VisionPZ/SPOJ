#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_left
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE1 = "2 2\n2 1\n1 2\n1 1\n2 2\n"
SAMPLE2 = "4 1\n2 1\n3 1\n1 1\n4 1\n"
SAMPLE3 = "3 2\n3 2\n2 2\n1 1\n3 1\n2 1\n1 2\n"


def document(c, n, cards):
    text = f"{c} {n}\n"
    for color, value in cards:
        text += f"{color} {value}\n"
    return text


def deck(c, n):
    return [(color, value) for color in range(1, c + 1) for value in range(1, n + 1)]


def arrange(cards, c, n):
    best = 0
    for perm in itertools.permutations(range(1, c + 1)):
        position = {color: index for index, color in enumerate(perm)}
        tails = []
        for color, value in cards:
            key = position[color] * n + value
            slot = bisect_left(tails, key)
            if slot == len(tails):
                tails.append(key)
            else:
                tails[slot] = key
        best = max(best, len(tails))
    return c * n - best


def oracle(text):
    tokens = text.split()
    c = int(tokens[0])
    n = int(tokens[1])
    cards = [(int(tokens[2 + 2 * i]), int(tokens[3 + 2 * i])) for i in range(c * n)]
    return f"{arrange(cards, c, n)}\n"


def valid(seq):
    index = 0
    seen = set()
    while index < len(seq):
        color = seq[index][0]
        if color in seen:
            return False
        seen.add(color)
        values = []
        while index < len(seq) and seq[index][0] == color:
            values.append(seq[index][1])
            index += 1
        if values != sorted(values):
            return False
    return True


def brute(cards):
    start = tuple(cards)
    if valid(start):
        return 0
    seen = {start}
    frontier = [start]
    depth = 0
    while frontier:
        depth += 1
        following = []
        for state in frontier:
            size = len(state)
            for source in range(size):
                card = state[source]
                rest = state[:source] + state[source + 1:]
                for target in range(size):
                    candidate = rest[:target] + (card,) + rest[target:]
                    if candidate in seen:
                        continue
                    if valid(candidate):
                        return depth
                    seen.add(candidate)
                    following.append(candidate)
        frontier = following
    return -1


for trial in range(120):
    generator = random.Random(9100 + trial)
    c = generator.randint(1, 3)
    n = generator.randint(1, 6 // c)
    cards = deck(c, n)
    generator.shuffle(cards)
    assert arrange(cards, c, n) == brute(cards), (c, n, cards)

assert oracle(SAMPLE1) == "2\n"
assert oracle(SAMPLE2) == "0\n"
assert oracle(SAMPLE3) == "2\n"

generator = random.Random(20261213)
max_cards = deck(4, 100)
generator.shuffle(max_cards)
MAX_INPUT = document(4, 100, max_cards)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(4, 100, list(reversed(deck(4, 100))))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "396\n"

suite = Suite("MCARDS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE1)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add("01_sample", "sample3", SAMPLE3)

suite.add_many("02_tiny", [
    document(1, 1, [(1, 1)]),
    document(1, 2, [(1, 1), (1, 2)]),
    document(1, 2, [(1, 2), (1, 1)]),
    document(2, 1, [(1, 1), (2, 1)]),
    document(2, 1, [(2, 1), (1, 1)]),
    document(4, 1, [(3, 1), (1, 1), (4, 1), (2, 1)]),
])

suite.add_many("03_boundary", [
    document(1, 100, deck(1, 100)),
    document(1, 100, list(reversed(deck(1, 100)))),
    document(4, 100, deck(4, 100)),
    document(4, 100, [(color, value) for color in range(1, 5)
                      for value in range(100, 0, -1)]),
    document(3, 1, [(2, 1), (3, 1), (1, 1)]),
])

suite.add_many("04_structured", [
    document(4, 5, deck(4, 5)),
    document(4, 5, list(reversed(deck(4, 5)))),
    document(1, 10, [(1, value) for value in (5, 3, 8, 1, 10, 2, 9, 4, 7, 6)]),
    document(2, 5, [(1, 1), (2, 1), (1, 2), (2, 2), (1, 3),
                    (2, 3), (1, 4), (2, 4), (1, 5), (2, 5)]),
    document(2, 4, [(1, 1), (2, 1), (2, 2), (1, 2),
                    (1, 3), (2, 3), (2, 4), (1, 4)]),
    document(4, 3, sorted(deck(4, 3), key=lambda card: (card[1], card[0]))),
])

suite.add_many("05_adversarial", [
    document(2, 3, [(1, 3), (2, 1), (2, 2), (2, 3), (1, 1), (1, 2)]),
    document(4, 4, list(reversed(deck(4, 4)))),
    document(3, 3, [(2, 1), (2, 2), (2, 3), (3, 1), (3, 2),
                    (3, 3), (1, 1), (1, 2), (1, 3)]),
    document(3, 3, [(1, 3), (2, 1), (2, 2), (2, 3), (3, 1),
                    (1, 1), (3, 2), (1, 2), (3, 3)]),
    document(4, 3, [(4, 1), (3, 2), (2, 3), (1, 1),
                    (4, 2), (3, 3), (2, 1), (1, 2),
                    (4, 3), (3, 1), (2, 2), (1, 3)]),
])


def random_block(rng, count):
    c = rng.randint(1, 4)
    n = rng.choice([6, 7, 9, 13, 25, 100])
    cards = deck(c, n)
    rng.shuffle(cards)
    return document(c, n, cards)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cards = deck(2, 2)
    for index, order in enumerate(itertools.permutations(cards)):
        text = document(2, 2, list(order))
        if text == SAMPLE1:
            continue
        yield f"p2x2_{index:03d}", text
    single = deck(1, 3)
    for index, order in enumerate(itertools.permutations(single)):
        yield f"p1x3_{index:03d}", document(1, 3, list(order))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "shuffled_full_deck", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "reversed_full_deck", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "  2   2 \n 2  1 \n 1 2 \n1  1\n2 2 \n",
    "2 2\r\n2 1\r\n1 2\r\n1 1\r\n2 2\r\n",
    "2 2\n\n2 1\n\n1 2\n1 1\n\n2 2\n",
    "2\t2\n2\t1\n1\t2\n1\t1\n2\t2\n",
])

suite.add_many("11_state", [
    document(2, 3, deck(2, 3)),
    document(2, 3, list(reversed(deck(2, 3)))),
    document(4, 2, deck(4, 2)),
    document(4, 2, [(2, 1), (4, 2), (1, 1), (3, 2),
                    (4, 1), (2, 2), (1, 2), (3, 1)]),
])

suite.add_many("12_numeric", [
    document(4, 100, sorted(deck(4, 100), key=lambda card: (-card[1], card[0]))),
    document(2, 100, sorted(deck(2, 100), key=lambda card: (-card[1], card[0]))),
])

long_cards = deck(4, 100)
long_cards.append(long_cards.pop(0))
suite.add_many("13_long_run", [
    document(4, 100, [(color, value) for color in (2, 3, 1, 4)
                      for value in range(1, 101)]),
    document(4, 100, long_cards),
])

near_max = list(reversed(deck(4, 100)))
near_max[0], near_max[-1] = near_max[-1], near_max[0]
suite.add_many("14_extreme", [
    document(4, 100, near_max),
    document(4, 100, [(color, value) for value in range(1, 101)
                      for color in range(4, 0, -1)]),
])

suite.add("15_envelope", "no_final_newline",
          "2 2\n2 1\n1 2\n1 1\n2 2", raw=True)
suite.add_many("15_envelope", [
    "2 2\n02 01\n01 02\n01 01\n02 02\n",
    "2 2 \n2 1 \n1 2 \n1 1 \n2 2 \n",
    "2 2\r\n1 1\r\n2 2\r\n2 1\r\n1 2\r\n",
])
suite.skip("16_recursion",
           "no recursion: the statement caps C*N at 400 and the solution "
           "iterates over at most 24 color orders")
suite.skip("17_memory",
           "the statement caps C*N at 400, so the largest allocation is a "
           "few vectors of 400 integers")
suite.skip("18_precision",
           "all values are integers at most 400, so no floating point "
           "arithmetic appears anywhere")
suite.skip("19_collision",
           "no hashing is used: the keys are distinct integers between 1 "
           "and C*N")
suite.add("20_heuristic_trap", "first_card_color",
          document(3, 4, [(1, 4), (2, 1), (2, 2), (2, 3), (2, 4),
                          (3, 1), (3, 2), (3, 3), (3, 4),
                          (1, 1), (1, 2), (1, 3)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
