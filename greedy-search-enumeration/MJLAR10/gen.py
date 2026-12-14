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

SAMPLE = "28 51 29 50 52\n50 26 19 10 27\n10 20 30 24 26\n46 48 49 47 50\n0 0 0 0 0\n"
SAMPLE_OUTPUT = "30\n-1\n21\n51\n"


def princess_wins(princess, prince):
    queen = sorted(princess)
    king = sorted(prince)
    wins = 0
    index = 0
    for card in king:
        while index < 3 and queen[index] <= card:
            index += 1
        if index < 3:
            wins += 1
            index += 1
    return wins


def brute_wins(princess, prince):
    best = 0
    for order in itertools.permutations(princess):
        wins = sum(1 for left, right in zip(order, prince) if left > right)
        best = max(best, wins)
    return best


def solve_case(cards):
    a, b, c, x, y = cards
    used = {a, b, c, x, y}
    for z in range(1, 53):
        if z in used:
            continue
        if princess_wins((a, b, c), (x, y, z)) <= 1:
            return z
    return -1


def naive_sorted_answer(cards):
    a, b, c, x, y = cards
    used = {a, b, c, x, y}
    for z in range(1, 53):
        if z in used:
            continue
        queen = sorted((a, b, c))
        king = sorted((x, y, z))
        wins = sum(1 for left, right in zip(queen, king) if left > right)
        if wins <= 1:
            return z
    return -1


def naive_tianji_answer(cards):
    a, b, c, x, y = cards
    used = {a, b, c, x, y}
    for z in range(1, 53):
        if z in used:
            continue
        queen = sorted((a, b, c))
        king = sorted((x, y, z))
        wins = int(queen[0] > king[2]) + int(queen[2] > king[1]) + int(queen[1] > king[0])
        if wins <= 1:
            return z
    return -1


for trial in range(300):
    check = random.Random(9100 + trial)
    hand = check.sample(range(1, 53), 5)
    expected = -1
    for candidate_card in range(1, 53):
        if candidate_card in hand:
            continue
        if brute_wins(hand[:3], (hand[3], hand[4], candidate_card)) <= 1:
            expected = candidate_card
            break
    assert solve_case(hand) == expected, hand


def document(cases):
    text = "".join(" ".join(str(card) for card in case) + "\n" for case in cases)
    return text + "0 0 0 0 0\n"


def oracle(text):
    values = [int(token) for token in text.split()]
    lines = []
    index = 0
    while index + 4 < len(values):
        cards = values[index:index + 5]
        index += 5
        if cards == [0, 0, 0, 0, 0]:
            break
        lines.append(str(solve_case(cards)))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_OUTPUT

generator = random.Random(20261214)
seen = set()
max_cases = []
while len(max_cases) < 21000:
    hand = tuple(generator.sample(range(1, 53), 5))
    if hand in seen:
        continue
    seen.add(hand)
    max_cases.append(list(hand))
MAX_INPUT = document(max_cases)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

seen = set()
max_output_cases = []
while len(max_output_cases) < 21000:
    hand = tuple(generator.sample(range(10, 20), 3) + generator.sample(range(1, 10), 2))
    if hand in seen:
        continue
    seen.add(hand)
    max_output_cases.append(list(hand))
MAX_OUTPUT = document(max_output_cases)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert set(MAX_OUTPUT_EXPECTED.split()) == {"-1"}

suite = Suite("MJLAR10", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0 0 0 0 0\n",
    document([[1, 2, 3, 4, 5]]),
    document([[52, 51, 50, 49, 48]]),
    document([[1, 52, 2, 51, 3]]),
])
suite.add_many("03_boundary", [
    document([[48, 49, 50, 51, 52]]),
    document([[50, 51, 52, 1, 2]]),
    document([[1, 2, 3, 50, 51]]),
    document([[52, 1, 2, 3, 4]]),
    document([[1, 3, 5, 2, 4]]),
    document([[2, 4, 6, 1, 3]]),
])
suite.add_many("04_structured", [
    document([[1, 2, 3, 52, 51], [4, 5, 6, 50, 49], [7, 8, 9, 48, 47]]),
    document([[52, 51, 50, 1, 2], [49, 48, 47, 3, 4], [46, 45, 44, 5, 6]]),
    document([[10, 30, 20, 40, 50], [20, 10, 30, 50, 40], [30, 20, 10, 40, 50]]),
    document([[13, 26, 39, 5, 18], [26, 39, 13, 18, 5]]),
])
suite.add_many("05_adversarial", [
    document([[10, 11, 12, 13, 14]]),
    document([[10, 12, 14, 11, 13]]),
    document([[20, 21, 22, 23, 24]]),
    document([[30, 31, 32, 29, 33]]),
    document([[40, 42, 44, 41, 43]]),
    document([[47, 49, 51, 48, 50]]),
])

suite.random_cases(lambda rng, count: document(
    [rng.sample(range(1, 53), 5) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [list(perm) for perm in itertools.permutations(range(1, 6))]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_minus_one", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  1   2  3   4  5  \n0 0 0 0 0\n",
    "01 02 03 04 05\n0 0 0 0 0\n",
    "1\t2\t3\t4\t5\n0 0 0 0 0\n",
    "1 2 3 4 5\r\n0 0 0 0 0\r\n",
    "\n1 2 3 4 5\n\n0 0 0 0 0\n",
    "1 2 3 4 5 6 7 8 9 10\n0 0 0 0 0\n",
])
suite.add_many("11_state", [
    document([[1, 2, 3, 4, 5], [1, 2, 3, 4, 5]]),
    document([[1, 2, 3, 4, 5], [5, 4, 3, 2, 1]]),
    document([[10, 20, 30, 40, 50], [10, 20, 30, 40, 50]]),
])
suite.add_many("12_numeric", [
    document([[52, 51, 50, 1, 2]]),
    document([[1, 52, 51, 50, 49]]),
    document([[52, 1, 51, 2, 50]]),
    document([[51, 52, 50, 49, 1]]),
])
suite.add("13_long_run", "repeated_case", document([[10, 20, 30, 40, 50]] * 15000))
suite.add("14_extreme", "combined_maxima",
          document([[52, 51, 50, 49, 48], [1, 2, 3, 4, 5], [52, 1, 51, 2, 50]]))
suite.add("15_envelope", "no_final_newline", "1 2 3 4 5", raw=True)
suite.add_many("15_envelope", [
    "1 2 3 4 5\n",
    "1 2 3 4 5   \n0 0 0 0 0\n",
    "28 51 29 50 52\r\n50 26 19 10 27\r\n0 0 0 0 0\r\n",
    "001 002 003 004 005\n0 0 0 0 0\n",
])

traps = []
trap_seen = set()
trap_rng = random.Random(424242)
for _ in range(200000):
    if len(traps) >= 20:
        break
    hand = tuple(trap_rng.sample(range(1, 53), 5))
    if hand in trap_seen:
        continue
    trap_seen.add(hand)
    exact = solve_case(hand)
    if exact != naive_sorted_answer(hand) or exact != naive_tianji_answer(hand):
        traps.append(list(hand))
assert traps, "no heuristic trap found"
suite.add("20_heuristic_trap", "greedy_choice_wrong", document(traps))

suite.skip("16_recursion", "the whole search is a fixed matching over three cards, with no recursion or chain depth")
suite.skip("17_memory", "three-card hands only need a 52-entry deck table, so there is no large allocation")
suite.skip("18_precision", "card ranks are small integers compared directly, with no rounding or long arithmetic")
suite.skip("19_collision", "no hashing or key clustering is used anywhere in the matching")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
