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

sys.setrecursionlimit(1000000)

CODE = "CAMELOT"
SAMPLE = ("AAAA222233334444555566667777888899990000JJJJQQQQKKKK\n"
          "JJJJQQQQKKKKA9A9A9A928282828373737374646464655550000\n"
          "JJJJQQQQKKKKA9A9A9A928282828333377774646464655550000\n"
          "28333377774646464655550000JJJJQQQQKKKKA9A9A9A9282828\n"
          "*\n")

VALUE_TO_CHAR = " A23456789" + "0" + "JQK"
ORDERED = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]

POSITIONS = [(r, c) for r in range(4) for c in range(4)]
SLOT_TYPE = []
for r in range(4):
    for c in range(4):
        row_edge = r in (0, 3)
        col_edge = c in (0, 3)
        if not row_edge and not col_edge:
            SLOT_TYPE.append(0)
        elif col_edge and not row_edge:
            SLOT_TYPE.append(1)
        elif row_edge and not col_edge:
            SLOT_TYPE.append(2)
        else:
            SLOT_TYPE.append(3)


def card_value(ch):
    if ch == "0":
        return 10
    if ch == "A":
        return 1
    if ch == "J":
        return 11
    if ch == "Q":
        return 12
    if ch == "K":
        return 13
    return int(ch)


def can_place(card, pos):
    t = SLOT_TYPE[pos]
    if card == 11:
        return t == 1
    if card == 12:
        return t == 2
    if card == 13:
        return t == 3
    return True


def canonical(board):
    groups = {0: [], 1: [], 2: [], 3: []}
    for i in range(16):
        groups[SLOT_TYPE[i]].append(board[i])
    out = []
    for t in range(4):
        out.extend(sorted(groups[t]))
    return tuple(out)


def reduce_counts(counts):
    cnt = list(counts)
    for v in range(1, 6):
        w = 10 - v
        if v == w:
            cnt[v] %= 2
        else:
            m = min(cnt[v], cnt[w])
            cnt[v] -= m
            cnt[w] -= m
    cnt[10] = 0
    return cnt


def relaxed_can_win(deck, start, counts0, jqk0):
    cnt = list(counts0)
    size = sum(cnt[1:11])
    jqk = jqk0
    for i in range(start, len(deck)):
        cap = 16 - jqk
        if size >= cap:
            cnt = reduce_counts(cnt)
            size = sum(cnt[1:11])
            if size >= cap:
                return False
        card = deck[i]
        if card >= 11:
            jqk += 1
        else:
            cnt[card] += 1
            size += 1
    cnt = reduce_counts(cnt)
    return sum(cnt[1:11]) == 0


POSITION_ORDER = list(range(16))


def exact(deck, prune=True):
    memo = {}
    n = len(deck)

    def rec(idx, board):
        key = (idx, canonical(board))
        if key in memo:
            return memo[key]
        counts = [0] * 14
        for x in board:
            counts[x] += 1
        jqk = counts[11] + counts[12] + counts[13]
        if prune and not relaxed_can_win(deck, idx, counts, jqk):
            memo[key] = False
            return False
        filled = sum(1 for x in board if x)
        res = False
        if idx < n and filled < 16:
            card = deck[idx]
            for p in POSITION_ORDER:
                if board[p] == 0 and can_place(card, p):
                    nb = list(board)
                    nb[p] = card
                    if rec(idx + 1, tuple(nb)):
                        res = True
                        break
        else:
            kept = reduce_counts(counts)
            if idx >= n:
                res = all(kept[v] == 0 for v in range(1, 11))
            elif any(kept[v] != counts[v] for v in range(1, 14)):
                positions_of = [[] for _ in range(14)]
                for p in range(16):
                    if board[p]:
                        positions_of[board[p]].append(p)
                terms = []
                work = [0] * 16

                def enum(value):
                    if value == 14:
                        terms.append(tuple(work))
                        return
                    e = kept[value]
                    if e == 0:
                        enum(value + 1)
                        return
                    pos = positions_of[value]
                    c = len(pos)
                    chosen = [0] * e

                    def pick(start, need):
                        if need == 0:
                            for x in chosen:
                                work[x] = value
                            enum(value + 1)
                            for x in chosen:
                                work[x] = 0
                            return
                        for i in range(start, c - need + 1):
                            chosen[e - need] = pos[i]
                            pick(i + 1, need - 1)

                    pick(0, e)

                enum(1)
                for t in terms:
                    if rec(idx, t):
                        res = True
                        break
        memo[key] = res
        return res

    return rec(0, (0,) * 16)


_ORACLE_CACHE = {}


def deck_answer(deck_text):
    cached = _ORACLE_CACHE.get(deck_text)
    if cached is not None:
        return cached
    answer = exact([card_value(ch) for ch in deck_text])
    _ORACLE_CACHE[deck_text] = answer
    return answer


def oracle(text):
    lines = []
    deck = ""
    finished = False
    for ch in text:
        if finished:
            break
        if ch == "*":
            finished = True
        elif ch == "\n":
            if deck:
                lines.append(deck)
                deck = ""
        elif ch.isalnum():
            deck += ch
    if deck:
        lines.append(deck)
    return "".join("Y\n" if deck_answer(d) else "N\n" for d in lines)


def full_deck():
    values = []
    for v in range(1, 14):
        values.extend([v] * 4)
    return values


def random_deck(rng):
    values = full_deck()
    rng.shuffle(values)
    return "".join(VALUE_TO_CHAR[v] for v in values)


def fixed_blocks(order):
    return "".join(VALUE_TO_CHAR[v] * 4 for v in order)


def assert_full(deck):
    assert sorted(card_value(ch) for ch in deck) == sorted(full_deck()), deck
    return deck


def case_text(decks):
    for deck in decks:
        assert_full(deck)
    return "\n".join(decks) + "\n"


def random_block(rng, per_seed):
    return case_text([random_deck(rng) for _ in range(per_seed)])


def main():
    assert oracle(SAMPLE) == "N\nY\nN\nY\n"
    sample_decks = [line for line in SAMPLE.split("\n") if line and line != "*"]
    for line in sample_decks:
        values = [card_value(ch) for ch in line]
        assert exact(values, prune=True) == exact(values, prune=False), line

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=53000, max_output_bytes=2000)

    suite.sample(SAMPLE)

    rng0 = random.Random(2026)
    sorted_deck = fixed_blocks(ORDERED)
    reversed_deck = fixed_blocks(ORDERED[::-1])

    suite.add("02_tiny", "single_case", case_text([sorted_deck]))
    suite.add("02_tiny", "single_case_reversed", case_text([reversed_deck]))
    suite.add("02_tiny", "two_cases", case_text([sorted_deck, reversed_deck]))

    suite.add("03_boundary", "jqk_first",
              case_text([fixed_blocks([11, 12, 13]) + fixed_blocks(list(range(1, 11)))]))
    suite.add("03_boundary", "jqk_last",
              case_text([fixed_blocks(list(range(1, 11))) + fixed_blocks([13, 11, 12])]))
    suite.add("03_boundary", "fives_and_tens_last",
              case_text([fixed_blocks([1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13]) + fixed_blocks([5, 10])]))

    suite.add("04_structured", "pairs_adjacent",
              case_text(["".join(VALUE_TO_CHAR[v] * 4 + VALUE_TO_CHAR[10 - v] * 4
                                 for v in [1, 2, 3, 4]) + fixed_blocks([5, 10, 11, 12, 13])]))
    suite.add("04_structured", "reverse_pairs",
              case_text(["".join(VALUE_TO_CHAR[10 - v] * 4 + VALUE_TO_CHAR[v] * 4
                                 for v in [1, 2, 3, 4]) + fixed_blocks([11, 12, 13, 5, 10])]))
    suite.add("04_structured", "three_random",
              case_text([random_deck(rng0) for _ in range(3)]))

    suite.add("05_adversarial", "plain_then_jqk",
              case_text([fixed_blocks(list(range(1, 11))) + fixed_blocks([12, 13, 11])]))
    suite.add("05_adversarial", "pair_interleaved",
              case_text(["".join((VALUE_TO_CHAR[v] + VALUE_TO_CHAR[10 - v]) * 4
                                 for v in [1, 2, 3, 4]) + "55" * 2 + "0000" + fixed_blocks([11, 12, 13])]))
    suite.add("05_adversarial", "spread_complements",
              case_text([fixed_blocks([1, 2, 3, 4]) + fixed_blocks([6, 7, 8, 9]) +
                         fixed_blocks([5, 10, 11, 12, 13])]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    perm_source = [1, 2, 11, 12]
    for index, perm in enumerate(itertools.permutations(perm_source)):
        rest = [v for v in ORDERED if v not in perm_source]
        suite.add("07_exhaustive", f"block_order_{index:02d}",
                  case_text([fixed_blocks(list(perm) + rest)]))

    rng8 = random.Random(8808)
    suite.add("08_max_input", "thousand_decks",
              case_text([random_deck(rng8) for _ in range(1000)]))

    rng9 = random.Random(9909)
    suite.add("09_max_output", "thousand_answers",
              case_text([random_deck(rng9) for _ in range(1000)]))

    suite.add("10_format", "leading_and_trailing_spaces",
              "  " + sorted_deck + "  \n" + reversed_deck + " \n", raw=True)
    suite.add("10_format", "carriage_returns",
              (sorted_deck + "\r\n") * 2, raw=True)
    suite.add("10_format", "blank_lines_between",
              "\n" + sorted_deck + "\n\n" + reversed_deck + "\n\n", raw=True)
    suite.add("10_format", "repeated_cases",
              "\n".join([sorted_deck] * 5) + "\n")

    state_deck = fixed_blocks([5, 1, 10, 9, 2, 8, 3, 7, 4, 6, 11, 12, 13])
    suite.add("11_state", "same_deck_many_times", "\n".join([state_deck] * 8) + "\n")
    suite.add("11_state", "mixed_blocks",
              case_text([sorted_deck, reversed_deck, sorted_deck, reversed_deck]))

    suite.add("12_numeric", "fives_and_tens",
              case_text([fixed_blocks([5, 10]) + fixed_blocks([1, 9, 2, 8, 3, 7, 4, 6, 11, 12, 13])]))
    suite.add("12_numeric", "extremes_alternating",
              case_text([fixed_blocks([13, 1, 12, 2, 11, 3, 10, 4, 9, 5, 8, 6, 7])]))

    long_deck = fixed_blocks([3, 7, 4, 6, 1, 9, 2, 8, 5, 10, 11, 12, 13])
    suite.add("13_long_run", "repeated_slow_deck", "\n".join([long_deck] * 150) + "\n")
    suite.add("13_long_run", "repeated_mixed",
              "\n".join([long_deck, sorted_deck] * 100) + "\n")

    rng14 = random.Random(1414)
    extreme_decks = []
    for i in range(500):
        if i % 3 == 0:
            extreme_decks.append(fixed_blocks(ORDERED if i % 2 else ORDERED[::-1]))
        else:
            extreme_decks.append(random_deck(rng14))
    suite.add("14_extreme", "five_hundred_mixed", case_text(extreme_decks))

    suite.add("15_envelope", "no_trailing_newline", sorted_deck, raw=True)
    suite.add("15_envelope", "tabs_around",
              "\t" + sorted_deck + "\t\n\t" + reversed_deck + "\n", raw=True)
    suite.add("15_envelope", "crlf",
              sorted_deck + "\r\n" + reversed_deck + "\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
              sorted_deck + "   \n" + reversed_deck + " \n", raw=True)

    rng17 = random.Random(1717)
    suite.add("17_memory", "five_hundred_decks",
              case_text([random_deck(rng17) for _ in range(300)]))

    trap_values = [9, 6, 8, 5, 4, 12, 6, 2, 6, 10, 7, 7, 13, 3, 3, 1, 13, 7, 8, 10, 11, 6,
                   13, 12, 9, 10, 9, 5, 4, 3, 10, 2, 11, 2, 2, 3, 1, 4, 1, 13, 7, 8, 9, 12,
                   8, 11, 4, 12, 11, 5, 1, 5]
    trap_deck = "".join(VALUE_TO_CHAR[v] for v in trap_values)
    assert deck_answer(trap_deck)
    suite.add("20_heuristic_trap", "eager_removal_loses", case_text([trap_deck]))

    suite.skip("16_recursion",
               "the solution scans the deck in flat loops and never recurses")
    suite.skip("18_precision",
               "the solution tracks integer card counts only; there is no floating point")
    suite.skip("19_collision",
               "the solution uses a fixed counter array and never hashes any key")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
