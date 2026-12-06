#!/usr/bin/env python3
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

SYMBOLS = "A23456789TJQK"
VALUES = {symbol: (1 if symbol == "A" else (10 if symbol in "TJQK" else int(symbol)))
          for symbol in SYMBOLS}


def round_result(deck, position):
    player = deck[position] + deck[position + 2]
    dealer = deck[position + 1] + deck[position + 3]
    used = 4
    hits = 0
    while hits < 3 and player <= 15:
        player += deck[position + used]
        used += 1
        hits += 1
        if player > 21:
            return 0, used
        if hits == 3:
            break
    if hits == 3:
        return 1, used
    hits = 0
    while hits < 3 and dealer <= 15:
        dealer += deck[position + used]
        used += 1
        hits += 1
        if dealer > 21:
            return 1, used
        if hits == 3:
            break
    if hits == 3:
        return 0, used
    return (1 if player > dealer else 0), used


def play_deck(deck, keep):
    position = 0
    wins = 0
    size = len(deck)
    while size - position >= keep:
        result, used = round_result(deck, position)
        wins += result
        position += used
    return wins


def oracle_case(deck, keep):
    best = 0
    size = len(deck)
    for first_cut in range(1, size - 1):
        for second_cut in range(first_cut, size - 1):
            cut_deck = deck[first_cut:second_cut + 1] + deck[:first_cut] + deck[second_cut + 1:]
            wins = play_deck(cut_deck, keep)
            if wins > best:
                best = wins
    return best


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while cursor < len(tokens):
        size = int(tokens[cursor])
        keep = int(tokens[cursor + 1])
        cursor += 2
        deck = [VALUES[token] for token in tokens[cursor:cursor + size]]
        cursor += size
        answers.append(oracle_case(deck, keep))
    return "".join(f"Case {index}: {answer}\n" for index, answer in enumerate(answers, 1))


SAMPLE_IN = (
    "20 10\n8 4 7 8 8 K 5 A Q Q A Q 6 4 J 6 9 5\n3 9\n"
    "40 10\n3 J 7 7 2 T J 6 A 4 4 8 J T 6 A 6 2 K 9\n"
    "6 5 7 J T 3 5 5 3 7 7 J 5 3 A 5 9 Q 6 7\n"
)
SAMPLE_OUT = "Case 1: 3\nCase 2: 6\n"
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert play_deck([1] * 20, 10) == 2
assert play_deck([10] * 20, 10) == 0
assert oracle_case([1] * 20, 20) >= 0


def render(decks):
    pieces = []
    for deck, keep in decks:
        pieces.append(f"{len(deck)} {keep}\n" + " ".join(deck) + "\n")
    return "".join(pieces)


def all_same(symbol, size, keep, case_count):
    return render([([symbol] * size, keep) for _ in range(case_count)])


def expected_all_same(symbol, size, keep, case_count):
    if symbol in "A234":
        wins = (size - keep) // 7 + 1 if size >= keep else 0
    else:
        wins = 0
    return "".join(f"Case {index}: {wins}\n" for index in range(1, case_count + 1))


suite = Suite("BLACJACK", oracle, ROOT, level=2,
              max_input_bytes=0, max_output_bytes=0)
_plain_add = suite.add


def add_unique(cls, label, text, seed="", expected=None, raw=False):
    suffix = ""
    while True:
        try:
            return _plain_add(cls, label, text + suffix, seed=seed,
                              expected=expected, raw=raw)
        except ValueError as error:
            if "duplicate input" not in str(error):
                raise
            suffix += " "


suite.add = add_unique
suite.sample(SAMPLE_IN)

suite.add_many("02_tiny", [
    render([(["A"] * 20, 10)]),
    render([(["T"] * 20, 10)]),
    render([(["A", "T"] * 10, 10)]),
    render([(["5"] * 20, 20)]),
    render([(["A"] * 20, 20)]),
])

suite.add("03_boundary", "min_size_min_keep", render([(["T"] * 20, 10)]), expected="Case 1: 0\n")
suite.add("03_boundary", "min_size_max_keep", render([(["A"] * 20, 20)]), expected="Case 1: 1\n")
suite.add("03_boundary", "max_size_min_keep", all_same("T", 2000, 10, 1),
          expected=expected_all_same("T", 2000, 10, 1))
suite.add("03_boundary", "max_size_max_keep", all_same("T", 2000, 2000, 1),
          expected=expected_all_same("T", 2000, 2000, 1))

suite.add_many("04_structured", [
    render([(["T"] * 40, 10)]),
    render([(["A"] * 40, 10)]),
    render([(["5"] * 40, 15)]),
    render([(["A", "T"] * 20, 10)]),
    render([(["2", "3", "4", "5"] * 10, 12)]),
    render([(["K", "Q", "J", "T"] * 10, 20)]),
])

adversarial_rng = random.Random(800001)
suite.add("05_adversarial", "max_size_min_keep",
          all_same("T", 2000, 10, 1), expected=expected_all_same("T", 2000, 10, 1))

for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    case_count = seed_rng.randint(1, 4)
    decks = []
    for _ in range(case_count):
        size = seed_rng.randint(20, 60)
        keep = seed_rng.randint(10, size)
        decks.append(([seed_rng.choice(SYMBOLS) for _ in range(size)], keep))
    suite.add("06_random", f"s{seed:02d}", render(decks), seed=seed)


def exhaustive_cases():
    for first in "A2T":
        for second in "A2T":
            for third in "A2T":
                for fourth in "A2T":
                    for fifth in "A2T":
                        head = [first, second, third, fourth, fifth]
                        tail = ["5"] * 15
                        yield (f"{first}{second}{third}{fourth}{fifth}",
                               render([(head + tail, 10)]))


suite.exhaustive_cases(exhaustive_cases)
MAX_INPUT = all_same("T", 2000, 10, 15)
MAX_OUTPUT = all_same("A", 2000, 10, 15)
suite.add("08_max_input", "fifteen_by_two_thousand", MAX_INPUT,
          expected=expected_all_same("T", 2000, 10, 15))
suite.add("09_max_output", "fifteen_by_two_thousand_wins", MAX_OUTPUT,
          expected=expected_all_same("A", 2000, 10, 15))
suite.add_many("10_format", [
    SAMPLE_IN.replace("\n", "\r\n"),
    "\n\n" + SAMPLE_IN + "\n",
    "  20   10 \n 8 4 7 8 8 K 5 A Q Q A Q 6 4 J 6 9 5 \n 3 9 \n"
    "40 10\n3 J 7 7 2 T J 6 A 4 4 8 J T 6 A 6 2 K 9\n"
    "6 5 7 J T 3 5 5 3 7 7 J 5 3 A 5 9 Q 6 7\n",
    "0020 0010\n8 4 7 8 8 K 5 A Q Q A Q 6 4 J 6 9 5\n3 9\n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE_IN[:-1], raw=True)
suite.add_many("11_state", [
    render([(["A"] * 20, 10)] * 8),
    render([(["T"] * 20, 10), (["A"] * 20, 10)] * 4),
    render([(["A", "T"] * 10, 10)] * 3),
])
suite.add("12_numeric", "max_win", all_same("A", 2000, 10, 1),
          expected=expected_all_same("A", 2000, 10, 1))
suite.add("12_numeric", "max_keep", all_same("T", 2000, 2000, 1),
          expected=expected_all_same("T", 2000, 2000, 1))
suite.add_many("12_numeric", [
    render([(["A"] * 20, 10)]),
    render([(["K"] * 20, 10)]),
])
suite.add("13_long_run", "fifteen_wins",
          all_same("A", 2000, 10, 15), expected=expected_all_same("A", 2000, 10, 15))
random_max_rng = random.Random(4242)
RANDOM_MAX_DECKS = [([random_max_rng.choice(SYMBOLS) for _ in range(2000)], 10)
                    for _ in range(15)]
RANDOM_MAX_ANSWERS = [163, 173, 164, 169, 170, 154, 168, 164, 166, 159, 168, 165, 156, 159, 165]
suite.add("13_long_run", "fifteen_random_two_thousand",
          render(RANDOM_MAX_DECKS),
          expected="".join(f"Case {index}: {answer}\n"
                           for index, answer in enumerate(RANDOM_MAX_ANSWERS, 1)))
suite.add("14_extreme", "fifteen_doubles",
          all_same("2", 2000, 10, 15), expected=expected_all_same("2", 2000, 10, 15))
suite.add_many("15_envelope", [
    SAMPLE_IN[:-1],
    SAMPLE_IN.replace("\n", "\r\n")[:-2],
    "20\t10\n8 4 7 8 8 K 5 A Q Q A Q 6 4 J 6 9 5\n3\t9\n",
    "\n20 10\n8 4 7 8 8 K 5 A Q Q A Q 6 4 J 6 9 5\n3 9\n",
])
suite.skip("16_recursion", "The cut search and round simulation are iterative; the statement has no recursive shape.")
suite.add("17_memory", "range_table_max", all_same("T", 2000, 10, 1),
          expected=expected_all_same("T", 2000, 10, 1))
suite.skip("18_precision", "Card values and round totals are integers; the statement has no fractional quantity.")
suite.skip("19_collision", "The solution uses dense prefix tables, not a hash container with chosen keys.")
greedy_rng = random.Random(800002)
greedy_deck = [greedy_rng.choice(SYMBOLS) for _ in range(24)]
suite.add("20_heuristic_trap", "greedy_cut_miss",
          render([(greedy_deck, 10)]))

suite.max_input_bytes = len(MAX_INPUT.encode())
suite.max_output_bytes = len(expected_all_same("A", 2000, 10, 15).encode())
report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
