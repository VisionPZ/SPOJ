#!/usr/bin/env python3
import random
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CARD_COUNT = 52


def step_game(decks, counts, players):
    passed = [0] * (players + 1)
    for index in range(players):
        if decks[index]:
            top_card = decks[index][0]
            if top_card == counts[index]:
                decks[index].popleft()
                passed[index + 1] = top_card
            else:
                decks[index].append(decks[index].popleft())
            counts[index] = counts[index] % 13 + 1
    for index in range(1, players):
        if passed[index]:
            decks[index].append(passed[index])
    return passed


def state_key(decks, counts):
    return (tuple(tuple(deck) for deck in decks), tuple(counts))


def simulate(players, cards):
    decks = [deque() for _ in range(players)]
    decks[0].extend(cards)
    counts = [1] * players
    last_cards = [0] * players
    seen = set()
    while True:
        current = state_key(decks, counts)
        if current in seen:
            return None
        seen.add(current)
        passed = step_game(decks, counts, players)
        for index in range(players):
            if passed[index + 1]:
                last_cards[index] = passed[index + 1]
        if sum(len(deck) for deck in decks) == 0:
            return last_cards


def brute_solve(players, cards):
    initial = (tuple([tuple(cards)] + [()] * (players - 1)), (1,) * players)
    path = set()

    def search(state):
        decks_state, counts_state = state
        if all(len(deck) == 0 for deck in decks_state):
            return (0,) * players
        if state in path:
            return None
        path.add(state)
        decks = [deque(deck) for deck in decks_state]
        counts = list(counts_state)
        passed = step_game(decks, counts, players)
        next_state = state_key(decks, counts)
        last_cards = [0] * players
        for index in range(players):
            if passed[index + 1]:
                last_cards[index] = passed[index + 1]
        result = search(next_state)
        path.remove(state)
        if result is None:
            return None
        for index in range(players):
            if result[index]:
                last_cards[index] = result[index]
        return tuple(last_cards)

    answer = search(initial)
    return list(answer) if answer is not None else None


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    lines = []
    for case_index in range(1, case_count + 1):
        players = int(tokens[cursor]); cursor += 1
        cards = [int(tokens[cursor + offset]) for offset in range(CARD_COUNT)]
        cursor += CARD_COUNT
        last_cards = simulate(players, cards)
        if last_cards is None:
            lines.append(f"Case {case_index}: unwinnable")
        else:
            lines.append("Case {}: {}".format(case_index,
                         " ".join(str(card) for card in last_cards)))
    return "\n".join(lines) + "\n"


def write(name, cases):
    lines = []
    for players, cards in cases:
        lines.append(" ".join(str(value) for value in [players] + cards))
    input_text = str(len(cases)) + "\n" + "\n".join(lines) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


SAMPLE_IN = (
    "2\n"
    "4 1 2 3 4 5 6 7 8 9 10 11 12 13 1 2 3 4 5 6 7 8 9 10 11 12 13\n"
    "  1 2 3 4 5 6 7 8 9 10 11 12 13 1 2 3 4 5 6 7 8 9 10 11 12 13\n"
    "4 2 3 4 5 6 7 8 9 10 11 12 13 1 2 3 4 5 6 7 8 9 10 11 12 13 1\n"
    "  2 3 4 5 6 7 8 9 10 11 12 13 1 2 3 4 5 6 7 8 9 10 11 12 13 1\n"
)
SAMPLE_OUT = "Case 1: 13 13 13 13\nCase 2: unwinnable\n"

assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert simulate(4, list(range(1, 14)) * 4) == [13, 13, 13, 13]
offset_deck = (list(range(2, 14)) + [1]) * 4
assert simulate(4, offset_deck) is None
rng = random.Random(1993)
for _ in range(24):
    tiny_players = rng.randint(1, 3)
    tiny_cards = [rng.randint(1, 4) for _ in range(4)]
    assert simulate(tiny_players, tiny_cards) == brute_solve(tiny_players, tiny_cards)

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_IN)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUT)

ordered = list(range(1, 14)) * 4
write("2_edges", [
    (1, ordered),
    (1, offset_deck),
    (2, ordered),
    (2, offset_deck),
    (4, ordered),
    (4, offset_deck),
    (10, ordered),
    (10, offset_deck),
])

write("3_wide", [(10, [rng.randint(1, 13) for _ in range(CARD_COUNT)])
                 for _ in range(60)])

write("4_random", [(rng.randint(1, 10),
                    [rng.randint(1, 13) for _ in range(CARD_COUNT)])
                   for _ in range(120)])

io_cases = []
for case_index in range(2000):
    players = rng.randint(1, 10)
    if case_index % 3 == 0:
        cards = ordered[:]
        rng.shuffle(cards)
    else:
        cards = [rng.randint(1, 13) for _ in range(CARD_COUNT)]
    io_cases.append((players, cards))
write("5_io", io_cases)

print("generated", len(io_cases), "output cases")
