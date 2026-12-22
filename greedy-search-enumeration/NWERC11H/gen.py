#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

RANKS = "23456789TJQKA"
SUITS = "hdcs"
RANK_IDX = {ch: i for i, ch in enumerate(RANKS)}

SAMPLE_IN = (
    "2\n"
    "2h 3c 4d 5d 6s Th Qc Qs Ad Tc Ts 9c 9d\n"
    "2h 3h 4h 5h 6d 7s 8h 8d 8c 8s 9c Td Js\n"
)

SAMPLE_OUT = (
    "4\n"
    "2h 3c 4d 5d 6s\n"
    "Th Ts Tc Qc Qs\n"
    "9d 9c\n"
    "Ad\n"
    "2\n"
    "2h 3h 4h 5h 6d 7s 8d 9c Td Js\n"
    "8h 8s 8c \n"
)

MAX_INPUT_BYTES = 4 + 100 * 39
MAX_OUTPUT_BYTES = 100 * 42


def oracle_partition_counts(counts):
    memo = {(0,) * 13: (0, ())}

    def solve(state):
        if state in memo:
            return memo[state]
        first = 0
        while state[first] == 0:
            first += 1
        cnt = state[first]
        best_cost = 99
        best_move = ()

        lst = list(state)
        lst[first] -= 1
        sub_cost, _ = solve(tuple(lst))
        if 1 + sub_cost < best_cost:
            best_cost = 1 + sub_cost
            best_move = ("group", first, 1)

        if cnt >= 2:
            lst = list(state)
            lst[first] -= 2
            sub_cost, _ = solve(tuple(lst))
            if 1 + sub_cost < best_cost:
                best_cost = 1 + sub_cost
                best_move = ("group", first, 2)
            for other in range(first + 1, 13):
                if state[other] >= 3:
                    lst = list(state)
                    lst[first] -= 2
                    lst[other] -= 3
                    sub_cost, _ = solve(tuple(lst))
                    if 1 + sub_cost < best_cost:
                        best_cost = 1 + sub_cost
                        best_move = ("fh", other, first)

        if cnt >= 3:
            lst = list(state)
            lst[first] -= 3
            sub_cost, _ = solve(tuple(lst))
            if 1 + sub_cost < best_cost:
                best_cost = 1 + sub_cost
                best_move = ("group", first, 3)
            for other in range(first + 1, 13):
                if state[other] >= 2:
                    lst = list(state)
                    lst[first] -= 3
                    lst[other] -= 2
                    sub_cost, _ = solve(tuple(lst))
                    if 1 + sub_cost < best_cost:
                        best_cost = 1 + sub_cost
                        best_move = ("fh", first, other)

        if cnt >= 4:
            lst = list(state)
            lst[first] -= 4
            sub_cost, _ = solve(tuple(lst))
            if 1 + sub_cost < best_cost:
                best_cost = 1 + sub_cost
                best_move = ("group", first, 4)

        end = first
        while end < 13 and state[end] >= 1:
            if end - first >= 4:
                lst = list(state)
                for pos in range(first, end + 1):
                    lst[pos] -= 1
                sub_cost, _ = solve(tuple(lst))
                if 1 + sub_cost < best_cost:
                    best_cost = 1 + sub_cost
                    best_move = ("straight", first, end)
            end += 1

        memo[state] = (best_cost, best_move)
        return memo[state]

    cur = tuple(counts)
    cost, _ = solve(cur)
    moves = []
    while any(cur):
        _, move = memo[cur]
        moves.append(move)
        lst = list(cur)
        kind = move[0]
        if kind == "group":
            lst[move[1]] -= move[2]
        elif kind == "fh":
            lst[move[1]] -= 3
            lst[move[2]] -= 2
        else:
            for pos in range(move[1], move[2] + 1):
                lst[pos] -= 1
        cur = tuple(lst)
    return cost, moves


def oracle_hand_tokens(tokens):
    buckets = [[] for _ in range(13)]
    counts = [0] * 13
    for tok in tokens:
        idx = RANK_IDX[tok[0]]
        buckets[idx].append(tok)
        counts[idx] += 1
    cost, moves = oracle_partition_counts(counts)
    lines = [str(cost)]
    for move in moves:
        kind = move[0]
        if kind == "group":
            rank_i, qty = move[1], move[2]
            cards = [buckets[rank_i].pop() for _ in range(qty)]
        elif kind == "fh":
            triple_r, pair_r = move[1], move[2]
            cards = [buckets[triple_r].pop() for _ in range(3)] + [buckets[pair_r].pop() for _ in range(2)]
        else:
            left_r, right_r = move[1], move[2]
            cards = [buckets[pos].pop() for pos in range(left_r, right_r + 1)]
        lines.append(" ".join(cards))
    return "\n".join(lines)


def oracle(text):
    toks = text.split()
    if not toks:
        return ""
    case_count = int(toks[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        hand = toks[pos:pos + 13]
        pos += 13
        out_lines.append(oracle_hand_tokens(hand))
    return "\n".join(out_lines) + "\n"


def counts_to_cards(counts, suit_shift=0):
    assert sum(counts) == 13, f"expected 13 cards, got {sum(counts)}: {counts}"
    cards = []
    for rank_i, qty in enumerate(counts):
        assert 0 <= qty <= 4
        for s in range(qty):
            cards.append(RANKS[rank_i] + SUITS[(s + suit_shift) % 4])
    return cards


def counts_to_line(counts, suit_shift=0, sep=" ", order="asc"):
    cards = counts_to_cards(counts, suit_shift)
    if order == "desc":
        cards = list(reversed(cards))
    return sep.join(cards)


def format_case(lines):
    return f"{len(lines)}\n" + "\n".join(lines) + "\n"


def make_random_hand(rng, biased=False):
    if biased:
        counts = [0] * 13
        mode = rng.randrange(4)
        if mode == 0:
            rem = 13
            while rem > 0:
                idx = rng.randrange(13)
                if counts[idx] < 4:
                    take = min(rem, 4 - counts[idx], rng.choice([1, 2, 3, 4]))
                    counts[idx] += take
                    rem -= take
        elif mode == 1:
            start = rng.randrange(7)
            span = rng.randint(5, 7)
            rem = 13
            for off in range(span):
                counts[start + off] = 1
                rem -= 1
            while rem > 0:
                idx = rng.randint(max(0, start - 1), min(12, start + span))
                if counts[idx] < 4:
                    counts[idx] += 1
                    rem -= 1
        elif mode == 2:
            rem = 13
            while rem > 0:
                idx = rng.randrange(13)
                if counts[idx] < 4 and (counts[idx] > 0 or rem > 8 or rng.random() < 0.3):
                    counts[idx] += 1
                    rem -= 1
        else:
            rem = 13
            while rem > 0:
                idx = rng.randrange(8)
                if counts[idx] < 4:
                    counts[idx] += 1
                    rem -= 1
        cards = []
        for rank_i, qty in enumerate(counts):
            suits = rng.sample(SUITS, qty)
            for suit in suits:
                cards.append(RANKS[rank_i] + suit)
        rng.shuffle(cards)
        return " ".join(cards)
    deck = [RANKS[r] + SUITS[s] for r in range(13) for s in range(4)]
    hand = rng.sample(deck, 13)
    return " ".join(hand)


def run_self_checks():
    assert oracle_partition_counts([1, 1, 1, 1, 1, 0, 0, 2, 3, 0, 2, 0, 1])[0] == 4
    assert oracle_partition_counts([1, 1, 1, 1, 1, 1, 4, 1, 1, 1, 0, 0, 0])[0] == 2
    assert oracle_partition_counts([4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0])[0] == 3
    assert oracle_partition_counts([1, 1, 1, 1, 0, 0, 2, 0, 2, 0, 2, 2, 1])[0] == 9
    assert oracle_partition_counts([1] * 13)[0] == 1
    assert oracle_partition_counts([1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 3])[0] == 11


def build_trace_example():
    lines = []
    for label, counts in [
        ("sample_1", [1, 1, 1, 1, 1, 0, 0, 2, 3, 0, 2, 0, 1]),
        ("sample_2", [1, 1, 1, 1, 1, 1, 4, 1, 1, 1, 0, 0, 0]),
        ("quad_split", [4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0]),
        ("double_straight", [1, 1, 1, 1, 2, 2, 2, 2, 1, 0, 0, 0, 0]),
    ]:
        cost, moves = oracle_partition_counts(counts)
        cards = "".join(RANKS[i] * counts[i] for i in range(13))
        lines.append(f"{label}: {cards} -> {cost} moves: {moves}")
    return "\n".join(lines)


def main():
    run_self_checks()
    if "--trace" in sys.argv:
        print(build_trace_example())
        return

    suite = Suite(
        "NWERC11H",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.add("01_sample", "sample", SAMPLE_IN, expected=SAMPLE_OUT)

    suite.add("02_tiny", "full_straight_13", format_case([counts_to_line([1] * 13)]))
    suite.add("02_tiny", "two_quads_fh", format_case([counts_to_line([4, 0, 4, 0, 3, 0, 2, 0, 0, 0, 0, 0, 0])]))
    suite.add("02_tiny", "quad_split_13", format_case([counts_to_line([4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0])]))
    suite.add("02_tiny", "max_11_hand", format_case([counts_to_line([3, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1])]))

    suite.add("03_boundary", "low_straight_2_to_6", format_case([counts_to_line([1, 1, 1, 1, 1, 0, 0, 4, 0, 0, 0, 0, 4])]))
    suite.add("03_boundary", "high_straight_T_to_A", format_case([counts_to_line([4, 0, 0, 0, 4, 0, 0, 0, 1, 1, 1, 1, 1])]))
    suite.add("03_boundary", "ace_low_no_wrap", format_case([counts_to_line([1, 1, 1, 1, 0, 0, 2, 0, 2, 0, 2, 2, 1])]))
    suite.add("03_boundary", "ace_and_2_quads", format_case([counts_to_line([4, 0, 0, 0, 0, 0, 3, 0, 0, 0, 2, 0, 4])]))
    suite.add("03_boundary", "boundary_9_T_gap", format_case([counts_to_line([1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 2])]))
    suite.add("03_boundary", "split_at_10_cards_plus_3", format_case([counts_to_line([1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 4])]))

    suite.add("04_structured", "sorted_asc", format_case([
        counts_to_line([1, 1, 1, 1, 1, 2, 2, 2, 2, 0, 0, 0, 0], order="asc"),
        counts_to_line([3, 3, 3, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0], order="asc"),
    ]))
    suite.add("04_structured", "sorted_desc", format_case([
        counts_to_line([0, 0, 0, 0, 2, 2, 2, 2, 1, 1, 1, 1, 1], order="desc"),
        counts_to_line([0, 0, 0, 0, 0, 0, 0, 0, 4, 3, 3, 3, 0], order="desc"),
    ]))
    suite.add("04_structured", "all_quads_plus_single", format_case([
        counts_to_line([4, 0, 4, 0, 4, 0, 1, 0, 0, 0, 0, 0, 0]),
        counts_to_line([0, 0, 0, 0, 0, 0, 1, 0, 4, 0, 4, 0, 4]),
    ]))
    suite.add("04_structured", "all_pairs_plus_single", format_case([
        counts_to_line([2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 1]),
    ]))
    suite.add("04_structured", "two_identical_straights", format_case([
        counts_to_line([2, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0, 0, 0]),
        counts_to_line([0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 2]),
    ]))
    suite.add("04_structured", "two_disjoint_straights", format_case([
        counts_to_line([1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 4]),
        counts_to_line([1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 2]),
    ]))
    suite.add("04_structured", "triple_heavy", format_case([
        counts_to_line([3, 0, 3, 0, 3, 0, 3, 0, 1, 0, 0, 0, 0]),
        counts_to_line([3, 0, 3, 0, 3, 0, 2, 0, 2, 0, 0, 0, 0]),
    ]))

    suite.add("05_adversarial", "many_straights_dense", format_case([
        counts_to_line([2, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0, 0, 0]),
        counts_to_line([1, 2, 2, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0]),
        counts_to_line([1, 1, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0, 0]),
        counts_to_line([0, 0, 1, 1, 2, 2, 2, 2, 1, 1, 1, 0, 0]),
        counts_to_line([0, 0, 0, 1, 2, 2, 2, 2, 2, 1, 1, 0, 0]),
    ]))
    suite.add("05_adversarial", "straight_breaks_quad_into_triple", format_case([
        counts_to_line([1, 1, 1, 1, 1, 1, 4, 1, 1, 1, 0, 0, 0]),
        counts_to_line([0, 0, 1, 1, 4, 1, 1, 1, 1, 1, 1, 1, 0]),
    ]))
    suite.add("05_adversarial", "straight_exposes_full_house", format_case([
        counts_to_line([1, 1, 1, 1, 3, 0, 0, 4, 0, 0, 0, 0, 2]),
        counts_to_line([1, 1, 1, 1, 4, 0, 3, 0, 2, 0, 0, 0, 0]),
        counts_to_line([1, 1, 1, 1, 3, 0, 4, 0, 2, 0, 0, 0, 0]),
    ]))
    suite.add("05_adversarial", "quad_split_with_straight", format_case([
        counts_to_line([1, 1, 1, 1, 1, 0, 4, 0, 2, 0, 2, 0, 0]),
        counts_to_line([1, 1, 1, 1, 1, 1, 0, 4, 0, 3, 0, 0, 0]),
        counts_to_line([4, 3, 3, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]),
    ]))

    def make_random_block(rng, per_seed):
        count = min(100, per_seed)
        biased = (rng.randrange(2) == 1)
        lines = [make_random_hand(rng, biased=biased) for _ in range(count)]
        return format_case(lines)

    suite.random_cases(make_random_block, seeds=32, per_seed=100)

    gap_hands_triple = []
    gap_hands_pairs = []
    for a in range(13):
        for b in range(a + 1, 13):
            if max(a, b - a - 1, 12 - b) <= 4:
                cnt = [0 if i in (a, b) else 1 for i in range(13)]
                p1 = next(i for i in range(13) if cnt[i] == 1)
                cnt[p1] = 3
                gap_hands_triple.append(counts_to_line(cnt, suit_shift=(a + b) % 4))
                cnt2 = [0 if i in (a, b) else 1 for i in range(13)]
                p1 = next(i for i in range(13) if cnt2[i] == 1)
                p2 = next(i for i in range(p1 + 1, 13) if cnt2[i] == 1)
                cnt2[p1] = 2
                cnt2[p2] = 2
                gap_hands_pairs.append(counts_to_line(cnt2, suit_shift=(a + b) % 4))

    five_rank_hands = []
    for c0 in range(1, 5):
        for c1 in range(1, 5):
            for c2 in range(1, 5):
                for c3 in range(1, 5):
                    c4 = 13 - (c0 + c1 + c2 + c3)
                    if 1 <= c4 <= 4:
                        cnt = [c0, c1, c2, c3, c4] + [0] * 8
                        five_rank_hands.append(counts_to_line(cnt))

    suite.add("07_exhaustive", "all_11_group_gap_triples", format_case(gap_hands_triple))
    suite.add("07_exhaustive", "all_11_group_gap_pairs", format_case(gap_hands_pairs))
    suite.add("07_exhaustive", "five_rank_part1", format_case(five_rank_hands[:100]))
    suite.add("07_exhaustive", "five_rank_part2", format_case(five_rank_hands[100:]))

    max_in_rng = random.Random(20269991)
    max_in_lines = [make_random_hand(max_in_rng, biased=False) for _ in range(100)]
    suite.add("08_max_input", "t100_random_full", format_case(max_in_lines))

    max_out_lines = []
    gap_pool = [
        (3, 8), (4, 8), (4, 9),
    ]
    for i in range(100):
        a, b = gap_pool[i % len(gap_pool)]
        cnt = [0 if k in (a, b) else 1 for k in range(13)]
        if i % 2 == 0:
            pick = [k for k in range(13) if cnt[k] == 1][(i // 2) % 11]
            cnt[pick] = 3
        else:
            nz = [k for k in range(13) if cnt[k] == 1]
            p1 = nz[(i // 2) % 11]
            p2 = nz[(i // 2 + 1) % 11]
            cnt[p1] = 2
            cnt[p2] = 2
        max_out_lines.append(counts_to_line(cnt, suit_shift=i % 4))
    suite.add("09_max_output", "t100_all_11_groups", format_case(max_out_lines))

    suite.add("10_format", "blank_lines_and_spaces",
              "  2  \n\n   2h   3c  4d 5d 6s Th  Qc Qs Ad Tc Ts 9c 9d   \n\n"
              "2h 3h 4h 5h 6d 7s 8h 8d 8c 8s 9c Td Js  \n\n")
    suite.add("10_format", "crlf_line_endings",
              "2\r\n" + counts_to_line([1] * 13) + "\r\n" +
              counts_to_line([4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0]) + "\r\n", raw=True,
              expected=oracle("2\n" + counts_to_line([1] * 13) + "\n" +
                              counts_to_line([4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0]) + "\n"))

    suite.add("11_state", "repeated_sample2_t100",
              format_case([counts_to_line([1, 1, 1, 1, 1, 1, 4, 1, 1, 1, 0, 0, 0], suit_shift=i % 4) for i in range(100)]))
    state_mix = [
        counts_to_line([1] * 13),
        counts_to_line([4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0]),
        counts_to_line([1, 1, 1, 1, 2, 2, 2, 2, 1, 0, 0, 0, 0]),
        counts_to_line([3, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1]),
    ]
    suite.add("11_state", "mixed_reset_t100", format_case([state_mix[i % 4] for i in range(100)]))

    suite.add("12_numeric", "t1_min_cases", format_case([counts_to_line([4, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 1, 4])]))
    suite.add("12_numeric", "all_numeric_ranks_2_to_9", format_case([
        counts_to_line([2, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0, 0, 0]),
        counts_to_line([4, 4, 4, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    ]))
    suite.add("12_numeric", "all_face_ranks_T_to_A", format_case([
        counts_to_line([0, 0, 0, 0, 0, 0, 0, 0, 4, 3, 3, 2, 1]),
        counts_to_line([0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 3, 3, 3]),
    ]))

    long_run_pool = [
        [2, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0, 0, 0],
        [1, 2, 2, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0],
        [1, 1, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0, 0],
        [1, 1, 1, 2, 2, 2, 2, 2, 0, 0, 0, 0, 0],
        [0, 1, 1, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0],
        [0, 0, 1, 2, 2, 2, 2, 2, 1, 1, 0, 0, 0],
        [0, 0, 0, 1, 2, 2, 2, 2, 2, 1, 1, 0, 0],
        [0, 0, 0, 0, 1, 2, 2, 2, 2, 2, 1, 1, 0],
        [0, 0, 0, 0, 0, 1, 2, 2, 2, 2, 2, 1, 1],
        [1, 1, 1, 1, 2, 2, 2, 2, 1, 0, 0, 0, 0],
    ]
    suite.add("13_long_run", "t100_max_branching",
              format_case([counts_to_line(long_run_pool[i % len(long_run_pool)], suit_shift=i % 4) for i in range(100)]))

    extreme_lines = []
    for i in range(100):
        if i % 3 == 0:
            extreme_lines.append(counts_to_line(long_run_pool[i % len(long_run_pool)], suit_shift=i % 4))
        elif i % 3 == 1:
            cnt = [0 if k in (4, 9) else 1 for k in range(13)]
            nz = [k for k in range(13) if cnt[k] == 1]
            cnt[nz[i % 11]] = 3
            extreme_lines.append(counts_to_line(cnt, suit_shift=i % 4))
        else:
            extreme_lines.append(counts_to_line([4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0], suit_shift=i % 4))
    suite.add("14_extreme", "t100_combined_worst", format_case(extreme_lines))

    no_nl_body = "1\n" + counts_to_line([1, 1, 1, 1, 1, 0, 0, 2, 3, 0, 2, 0, 1])
    suite.add("15_envelope", "no_trailing_newline", no_nl_body, raw=True, expected=oracle(no_nl_body))
    leading_zero_body = "002\n" + counts_to_line([1] * 13) + "\n" + counts_to_line([4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0]) + "\n"
    suite.add("15_envelope", "leading_zeros_on_t", leading_zero_body)
    tab_body = "1\t\n\t" + counts_to_line([1, 1, 1, 1, 2, 2, 2, 2, 1, 0, 0, 0, 0], sep="\t") + "\t\r\n"
    suite.add("15_envelope", "tabs_and_trailing_ws", tab_body, raw=True, expected=oracle(tab_body))
    blank_sep_body = "\n\n1\n\n\n" + counts_to_line([3, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1]) + "   \n\n"
    suite.add("15_envelope", "blank_separators", blank_sep_body)

    suite.skip(
        "16_recursion",
        "each test case is a fixed 13-card hand with no tree, graph, or recursive input structure; depth is bounded by constant 13",
    )
    suite.skip(
        "17_memory",
        "the statement limits input to at most 100 fixed 13-card hands (under 4 KB) and uses constant-size rank arrays of length 13",
    )
    suite.skip(
        "18_precision",
        "all inputs are discrete card ranks and suits and all outputs are integer counts and card lists with no floating-point values",
    )
    suite.skip(
        "19_collision",
        "ranks map directly to fixed array indices 0..12 and no hash map or hash set is used anywhere in the problem or solution",
    )

    suite.add("20_heuristic_trap", "longest_straight_fails", format_case([
        counts_to_line([1, 1, 1, 1, 2, 2, 2, 2, 1, 0, 0, 0, 0]),
        counts_to_line([0, 0, 0, 0, 1, 2, 2, 2, 2, 1, 1, 1, 1]),
    ]))
    suite.add("20_heuristic_trap", "quad_split_saves_group", format_case([
        counts_to_line([4, 0, 3, 0, 3, 0, 3, 0, 0, 0, 0, 0, 0]),
        counts_to_line([1, 0, 0, 4, 0, 3, 0, 3, 0, 1, 0, 1, 0]),
    ]))
    suite.add("20_heuristic_trap", "fh_first_fails", format_case([
        counts_to_line([3, 3, 2, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0]),
        counts_to_line([1, 0, 0, 0, 0, 1, 2, 1, 3, 2, 3, 0, 0]),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
