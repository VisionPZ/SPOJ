#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "FALTAENV"
NUMBERS = (1, 2, 3, 4, 5, 6, 7, 10, 11, 12)
SUITS = ("espada", "basto", "copa", "oro")
ALL_CARDS = tuple((number, suit) for suit in SUITS for number in NUMBERS)
SENTINEL = "-1 * -1 * -1 *"
SAMPLE = ("12 espada 10 basto 11 basto\n"
          "7 espada 1 oro 2 oro\n"
          "7 espada 1 oro 6 espada\n"
          "-1 * -1 * -1 *\n")
MAX_INPUT_BYTES = 60000
MAX_OUTPUT_BYTES = 3000


def envido(number):
    return 0 if number >= 10 else number


@lru_cache(maxsize=100000)
def score_cards(cards):
    best = 0
    values_by_suit = {}
    for number, suit in cards:
        value = envido(number)
        if value > best:
            best = value
        values_by_suit.setdefault(suit, []).append(value)
    for values in values_by_suit.values():
        if len(values) >= 2:
            values.sort(reverse=True)
            pair = 20 + values[0] + values[1]
            if pair > best:
                best = pair
    return best


def hand_score(hand):
    return score_cards(tuple(sorted(hand)))


def max_gain(hand):
    original = hand_score(hand)
    hand_cards = set(hand)
    best = 0
    for discard in range(3):
        kept = list(hand[:discard]) + list(hand[discard + 1:])
        for card in ALL_CARDS:
            if card in hand_cards:
                continue
            gain = hand_score(kept + [card]) - original
            if gain > best:
                best = gain
    return best


def oracle(text):
    tokens = text.split()
    answers = []
    index = 0
    while index + 5 < len(tokens):
        if int(tokens[index]) == -1:
            break
        hand = [(int(tokens[index]), tokens[index + 1]),
                (int(tokens[index + 2]), tokens[index + 3]),
                (int(tokens[index + 4]), tokens[index + 5])]
        index += 6
        answers.append(str(max_gain(hand)))
    return "\n".join(answers) + "\n"


def hand_text(hand):
    return " ".join(f"{number} {suit}" for number, suit in hand)


def case_text(hands):
    return "\n".join(hand_text(hand) for hand in hands) + "\n" + SENTINEL + "\n"


def hands_until_bytes(rng, target_bytes):
    hands = []
    total = len(SENTINEL) + 1
    while total < target_bytes:
        hand = rng.sample(ALL_CARDS, 3)
        hands.append(hand)
        total += len(hand_text(hand)) + 1
    return hands


def random_block(rng, per_seed):
    return case_text([rng.sample(ALL_CARDS, 3) for _ in range(per_seed)])


def exhaustive_inputs():
    first_deck = [(number, suit) for suit in ("espada", "oro") for number in (1, 2, 7, 10)]
    yield "two_suits_all_triples", case_text([list(hand) for hand in combinations(first_deck, 3)])
    second_deck = [(number, suit) for suit in ("basto", "copa", "oro") for number in (1, 7, 10)]
    yield "three_suits_all_triples", case_text([list(hand) for hand in combinations(second_deck, 3)])


assert oracle(SAMPLE) == "7\n10\n0\n"
assert hand_score([(7, "espada"), (6, "espada"), (1, "oro")]) == 33
assert hand_score([(7, "espada"), (7, "basto"), (7, "copa")]) == 7
assert hand_score([(10, "espada"), (11, "basto"), (12, "copa")]) == 0
assert max_gain([(10, "espada"), (11, "basto"), (12, "copa")]) == 27
assert max_gain([(12, "espada"), (10, "basto"), (11, "basto")]) == 7

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample(SAMPLE)

suite.add("02_tiny", "three_zeros", case_text([[(10, "espada"), (11, "basto"), (12, "copa")]]))
suite.add("02_tiny", "low_mixed", case_text([[(1, "espada"), (2, "basto"), (3, "copa")]]))
suite.add("02_tiny", "same_number", case_text([[(1, "espada"), (1, "basto"), (1, "copa")]]))
suite.add("02_tiny", "one_suit", case_text([[(7, "oro"), (6, "oro"), (5, "oro")]]))
suite.add("02_tiny", "faces_only", case_text([[(12, "espada"), (12, "basto"), (12, "copa")]]))

suite.add("03_boundary", "top_pair", case_text([[(7, "espada"), (6, "espada"), (10, "oro")]]))
suite.add("03_boundary", "top_triple", case_text([[(7, "espada"), (6, "espada"), (5, "espada")]]))
suite.add("03_boundary", "faces_same_suit", case_text([[(10, "espada"), (11, "espada"), (12, "espada")]]))
suite.add("03_boundary", "one_over_pair", case_text([[(1, "espada"), (1, "oro"), (2, "espada")]]))
suite.add("03_boundary", "three_sevens", case_text([[(7, "espada"), (7, "oro"), (7, "copa")]]))
suite.add("03_boundary", "faces_one_suit", case_text([[(12, "oro"), (11, "oro"), (10, "oro")]]))

suite.add("04_structured", "ascending_one_suit", case_text([[(1, "copa"), (2, "copa"), (3, "copa")]]))
suite.add("04_structured", "descending_one_suit", case_text([[(7, "basto"), (6, "basto"), (5, "basto")]]))
suite.add("04_structured", "equal_numbers", case_text([[(5, "espada"), (5, "basto"), (5, "copa")]]))
suite.add("04_structured", "alternating_suits", case_text([[(1, "espada"), (2, "oro"), (3, "espada")]]))
suite.add("04_structured", "faces_cluster", case_text([[(10, "oro"), (11, "oro"), (12, "oro")]]))
suite.add("04_structured", "pair_plus_other", case_text([[(7, "copa"), (1, "copa"), (2, "oro")]]))

suite.add("05_adversarial", "one_suit_high", case_text([[(7, "oro"), (6, "oro"), (4, "oro")]]))
suite.add("05_adversarial", "faces_pair_high_single", case_text([[(10, "copa"), (11, "copa"), (7, "espada")]]))
suite.add("05_adversarial", "best_single_not_replaced", case_text([[(7, "espada"), (7, "oro"), (6, "oro")]]))
suite.add("05_adversarial", "pair_rebuild", case_text([[(7, "basto"), (3, "oro"), (4, "oro")]]))
suite.add("05_adversarial", "three_suits_high", case_text([[(7, "espada"), (6, "basto"), (5, "copa")]]))

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_inputs)

suite.add("08_max_input", "full",
          case_text(hands_until_bytes(random.Random(101), MAX_INPUT_BYTES)))

zero_hand = [(10, "espada"), (11, "basto"), (12, "copa")]
suite.add("09_max_output", "many_twenty_sevens", case_text([zero_hand] * 1000))

suite.add("10_format", "extra_spaces", "1  espada   2 oro 3 basto\n-1 * -1 * -1 *\n")
suite.add("10_format", "blank_line_between",
          "1 espada 2 oro 3 basto\n\n7 copa 6 copa 5 oro\n-1 * -1 * -1 *\n")
suite.add("10_format", "carriage_returns",
          "7 copa 6 copa 5 oro\r\n-1 * -1 * -1 *\r\n")
suite.add("10_format", "two_cases_one_line",
          "1 espada 2 oro 3 basto 7 copa 6 copa 5 oro\n-1 * -1 * -1 *\n")
suite.add("10_format", "blank_only_separators", "\n\n1 espada 2 oro 3 basto\n\n-1 * -1 * -1 *\n\n")

suite.add("11_state", "same_case_many",
          case_text([[(5, "espada"), (2, "oro"), (3, "copa")]] * 100))
suite.add("11_state", "alternating",
          case_text([[(4, "basto"), (1, "copa"), (7, "espada")],
                     [(5, "espada"), (2, "oro"), (3, "copa")]] * 100))
suite.add("11_state", "mixed_blocks",
          case_text([[(4, "basto"), (1, "copa"), (7, "espada")]] * 10
                    + [[(5, "espada"), (2, "oro"), (3, "copa")]] * 10
                    + [[(4, "basto"), (1, "copa"), (7, "espada")]] * 10))

suite.add("12_numeric", "pair_and_seven", case_text([[(7, "espada"), (6, "espada"), (7, "oro")]]))
suite.add("12_numeric", "faces_basto", case_text([[(10, "basto"), (11, "basto"), (12, "basto")]]))
suite.add("12_numeric", "low_pair", case_text([[(1, "oro"), (2, "oro"), (3, "oro")]]))
suite.add("12_numeric", "seven_zero_zero", case_text([[(7, "copa"), (10, "copa"), (11, "copa")]]))
suite.add("12_numeric", "zero_plus_low", case_text([[(12, "oro"), (1, "oro"), (2, "oro")]]))

suite.add("13_long_run", "repeated_hand",
          case_text([[(7, "espada"), (1, "oro"), (2, "oro")]] * 2600))

cycle_hands = [[ALL_CARDS[index % 40], ALL_CARDS[(index + 1) % 40], ALL_CARDS[(index + 2) % 40]]
               for index in range(2200)]
suite.add("14_extreme", "combined_maxima", case_text(cycle_hands))

suite.add("15_envelope", "no_trailing_newline", "1 espada 2 oro 3 basto\n-1 * -1 * -1 *", raw=True)
suite.add("15_envelope", "tabs", "1\tespada\t2\toro\t3\tbasto\n-1\t*\t-1\t*\t-1\t*\n", raw=True)
suite.add("15_envelope", "crlf", "1 espada 2 oro 3 basto\r\n-1 * -1 * -1 *\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 espada 2 oro 3 basto   \n-1 * -1 * -1 *   \n", raw=True)
suite.add("15_envelope", "leading_zeros", "01 espada 02 oro 03 basto\n-1 * -1 * -1 *\n", raw=True)
suite.add("15_envelope", "blank_header", "\n\n4 basto 1 copa 7 espada\n\n-1 * -1 * -1 *\n\n", raw=True)

suite.add("17_memory", "large_input",
          case_text(hands_until_bytes(random.Random(777), 52000)))

suite.skip("16_recursion", "the program scans tokens in flat loops over three cards, so it never recurses")
suite.skip("18_precision", "all envido values are small integers and the statement has no floating point")
suite.skip("19_collision", "cards live in fixed arrays compared by value, with no hash container")
suite.skip("20_heuristic_trap", "the search enumerates all 120 legal replacements exactly, so no heuristic is used")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
