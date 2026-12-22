#!/usr/bin/env python3
from itertools import combinations, permutations
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

CARD_COUNT = 8
HAND_SIZE = 3
MAX_TOTAL_QUERIES = 199
MAX_INPUT_BYTES = len(f"{MAX_TOTAL_QUERIES} 0\n") + MAX_TOTAL_QUERIES * len("1 2 3\n")
MAX_OUTPUT_BYTES = MAX_TOTAL_QUERIES * len("1 2\n")
IRREDUCIBLE_POLY = 0b1011


def gf8_mul(left, right):
    acc = 0
    for bit in range(3):
        if (right >> bit) & 1:
            acc ^= left << bit
    for bit in range(4, 2, -1):
        if (acc >> bit) & 1:
            acc ^= IRREDUCIBLE_POLY << (bit - 3)
    return acc


def build_bijection():
    pair_to_hidden = {}
    triple_to_pair = {}
    for first in range(1, CARD_COUNT + 1):
        for second in range(1, CARD_COUNT + 1):
            if first == second:
                continue
            zero_first = first - 1
            zero_second = second - 1
            diff = zero_first ^ zero_second
            hidden = (zero_first ^ gf8_mul(diff, 2)) + 1
            assert hidden != first and hidden != second, (first, second, hidden)
            assert 1 <= hidden <= CARD_COUNT, hidden
            pair_to_hidden[(first, second)] = hidden
            triple = tuple(sorted((first, second, hidden)))
            assert triple not in triple_to_pair, (triple, triple_to_pair[triple], (first, second))
            triple_to_pair[triple] = (first, second)
    assert len(pair_to_hidden) == 56
    assert len(triple_to_pair) == 56
    all_triples = list(combinations(range(1, CARD_COUNT + 1), HAND_SIZE))
    assert len(all_triples) == 56
    for triple in all_triples:
        shown = triple_to_pair[triple]
        assert set(shown).issubset(triple)
        recovered = pair_to_hidden[shown]
        assert set(shown + (recovered,)) == set(triple)
    return pair_to_hidden, triple_to_pair


PAIR_TO_HIDDEN, TRIPLE_TO_PAIR = build_bijection()
ALL_TRIPLES = list(combinations(range(1, CARD_COUNT + 1), HAND_SIZE))
ALL_PAIRS = [(u, v) for u in range(1, CARD_COUNT + 1) for v in range(1, CARD_COUNT + 1) if u != v]


def verify_known_cases():
    assert PAIR_TO_HIDDEN[(1, 2)] == 3
    assert PAIR_TO_HIDDEN[(2, 1)] == 4
    assert PAIR_TO_HIDDEN[(4, 6)] == 5
    assert TRIPLE_TO_PAIR[(1, 2, 3)] == (1, 2)
    assert TRIPLE_TO_PAIR[(2, 4, 6)] == (2, 4)
    assert TRIPLE_TO_PAIR[(4, 7, 8)] == (7, 4)


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    if not tokens:
        return ""
    mickey_count = tokens[0]
    donald_count = tokens[1]
    cursor = 2
    lines = []
    for _ in range(mickey_count):
        hand = tokens[cursor:cursor + HAND_SIZE]
        cursor += HAND_SIZE
        first, second = TRIPLE_TO_PAIR[tuple(sorted(hand))]
        lines.append(f"{first} {second}")
    for _ in range(donald_count):
        first, second = tokens[cursor:cursor + HAND_SIZE - 1]
        cursor += HAND_SIZE - 1
        lines.append(str(PAIR_TO_HIDDEN[(first, second)]))
    assert cursor == len(tokens), (cursor, len(tokens))
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(mickey_hands, donald_tables):
    lines = [f"{len(mickey_hands)} {len(donald_tables)}"]
    for hand in mickey_hands:
        lines.append(" ".join(str(card) for card in hand))
    for table in donald_tables:
        lines.append(" ".join(str(card) for card in table))
    return "\n".join(lines) + "\n"


def branch_index_for(hand):
    a, b, c = hand
    ordered_checks = [
        (a, b, c),
        (b, a, c),
        (a, c, b),
        (c, a, b),
        (b, c, a),
        (c, b, a),
    ]
    for idx, (u, v, w) in enumerate(ordered_checks):
        if PAIR_TO_HIDDEN[(u, v)] == w:
            return idx
    raise AssertionError(f"no match for {hand}")


def make_random_block(rng, count):
    mode = rng.randrange(4)
    if mode == 0:
        mickey_count = count
        donald_count = 0
    elif mode == 1:
        mickey_count = 0
        donald_count = count
    elif mode == 2:
        mickey_count = rng.randint(1, count - 1)
        donald_count = count - mickey_count
    else:
        mickey_count = count // 2
        donald_count = count - mickey_count
    mickey_hands = [
        tuple(rng.sample(range(1, CARD_COUNT + 1), HAND_SIZE))
        for _ in range(mickey_count)
    ]
    donald_tables = [
        tuple(rng.sample(range(1, CARD_COUNT + 1), HAND_SIZE - 1))
        for _ in range(donald_count)
    ]
    if mode == 3 and mickey_hands and donald_tables:
        for idx in range(min(len(mickey_hands), len(donald_tables))):
            donald_tables[idx] = TRIPLE_TO_PAIR[tuple(sorted(mickey_hands[idx]))]
    return format_case(mickey_hands, donald_tables)


def build_suite():
    verify_known_cases()
    suite = Suite(
        "MMMAGIC3",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3 0\n1 2 3\n4 6 2\n8 7 4\n")

    suite.add("02_tiny", "zero_queries", "0 0\n")
    suite.add("02_tiny", "one_mickey", format_case([(1, 2, 3)], []))
    suite.add("02_tiny", "one_donald", format_case([], [(1, 2)]))
    suite.add("02_tiny", "one_each", format_case([(1, 2, 3)], [(2, 1)]))

    suite.add("03_boundary", "low_endpoints", format_case([(1, 2, 4), (1, 2, 5), (1, 2, 8)], [(1, 3), (3, 1)]))
    suite.add("03_boundary", "high_endpoints", format_case([(6, 7, 8), (5, 7, 8), (1, 7, 8)], [(7, 8), (8, 7)]))
    suite.add("03_boundary", "max_m_zero_d", format_case([ALL_TRIPLES[i % 56] for i in range(MAX_TOTAL_QUERIES)], []))
    suite.add("03_boundary", "zero_m_max_d", format_case([], [ALL_PAIRS[i % 56] for i in range(MAX_TOTAL_QUERIES)]))
    suite.add(
        "03_boundary",
        "mixed_100_99",
        format_case([ALL_TRIPLES[i % 56] for i in range(100)], [ALL_PAIRS[i % 56] for i in range(99)]),
    )
    suite.add(
        "03_boundary",
        "mixed_99_100",
        format_case([ALL_TRIPLES[(i * 5) % 56] for i in range(99)], [ALL_PAIRS[(i * 3) % 56] for i in range(100)]),
    )

    suite.add(
        "04_structured",
        "all_6_perms_of_123",
        format_case(list(permutations((1, 2, 3))), [(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)]),
    )
    suite.add(
        "04_structured",
        "reverse_order",
        format_case([tuple(reversed(t)) for t in reversed(ALL_TRIPLES)], [tuple(reversed(p)) for p in reversed(ALL_PAIRS)]),
    )
    suite.add(
        "04_structured",
        "roundtrip_all_56",
        format_case(ALL_TRIPLES, [TRIPLE_TO_PAIR[t] for t in ALL_TRIPLES]),
    )
    suite.add(
        "04_structured",
        "fixed_card_1",
        format_case([t for t in ALL_TRIPLES if 1 in t], [p for p in ALL_PAIRS if 1 in p]),
    )
    suite.add(
        "04_structured",
        "fixed_card_8",
        format_case([t for t in ALL_TRIPLES if 8 in t], [p for p in ALL_PAIRS if 8 in p]),
    )
    suite.add(
        "04_structured",
        "consecutive_triples",
        format_case([(i, i + 1, i + 2) for i in range(1, 7)], [(i, i + 1) for i in range(1, 8)]),
    )

    branch_examples = [None] * 6
    for hand in permutations((1, 2, 3)):
        branch_examples[branch_index_for(hand)] = hand
    assert all(item is not None for item in branch_examples)
    all_else_hands = [
        next(p for p in permutations(t) if branch_index_for(p) == 5)
        for t in ALL_TRIPLES
    ]
    all_first_hands = [
        next(p for p in permutations(t) if branch_index_for(p) == 0)
        for t in ALL_TRIPLES
    ]
    suite.add("05_adversarial", "all_6_branches", format_case(branch_examples * 3, [(1, 2), (2, 1)]))
    suite.add("05_adversarial", "all_else_branch_199", format_case([all_else_hands[i % 56] for i in range(MAX_TOTAL_QUERIES)], []))
    suite.add("05_adversarial", "all_first_branch_199", format_case([all_first_hands[i % 56] for i in range(MAX_TOTAL_QUERIES)], []))
    sample_triples = [(1, 2, 3), (4, 6, 2), (8, 7, 4)]
    sample_pairs = [p for t in sample_triples for p in permutations(t, 2)]
    suite.add("05_adversarial", "sample_all_subpairs", format_case(sample_triples, sample_pairs))

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_TOTAL_QUERIES)

    all_ordered_triples = [p for t in ALL_TRIPLES for p in permutations(t)]
    assert len(all_ordered_triples) == 336
    suite.exhaustive_cases(lambda: [
        ("all_56_mickey_sorted", format_case(ALL_TRIPLES, [])),
        ("all_56_donald_pairs", format_case([], ALL_PAIRS)),
        ("ordered_triples_part1", format_case(all_ordered_triples[:168], [])),
        ("ordered_triples_part2", format_case(all_ordered_triples[168:], [])),
    ])

    suite.add(
        "08_max_input",
        "max_199_mickey",
        format_case([ALL_TRIPLES[(i * 7 + 3) % 56] for i in range(MAX_TOTAL_QUERIES)], []),
    )
    suite.add(
        "09_max_output",
        "max_199_mickey_out",
        format_case([all_ordered_triples[(i * 11) % 336] for i in range(MAX_TOTAL_QUERIES)], []),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "   3   2  \n\n  1   2   3 \n\n4  6   2\n  8  7  4 \n\n  2   1 \n4   6\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_lines",
        "3 2\r\n1 2 3\r\n4 6 2\r\n8 7 4\r\n2 1\r\n4 6\r\n",
        expected=oracle("3 2 1 2 3 4 6 2 8 7 4 2 1 4 6"),
        raw=True,
    )

    suite.add(
        "11_state",
        "repeated_identical_blocks",
        format_case([(1, 2, 3), (4, 6, 2), (8, 7, 4)] * 33, [(2, 1), (4, 6), (8, 7)] * 33),
    )
    suite.add(
        "11_state",
        "mixed_duplicates",
        format_case([(5, 1, 8)] * 25 + ALL_TRIPLES + [(3, 7, 2)] * 25, [(5, 8)] * 20 + [(8, 5)] * 20),
    )

    endpoint_triples = [
        p
        for mid in range(2, 8)
        for p in permutations((1, mid, 8))
    ]
    endpoint_pairs = [p for p in ALL_PAIRS if 1 in p or 8 in p]
    suite.add("12_numeric", "min_max_endpoints", format_case(endpoint_triples, endpoint_pairs))
    suite.add(
        "12_numeric",
        "all_xor_diffs",
        format_case(
            [],
            [(u + 1, (u ^ d) + 1) for d in range(1, 8) for u in range(8)],
        ),
    )

    suite.add(
        "13_long_run",
        "max_199_reversed_all_else",
        format_case([all_else_hands[(55 - i) % 56] for i in range(MAX_TOTAL_QUERIES)], []),
    )
    suite.add(
        "13_long_run",
        "max_199_mixed_120_79",
        format_case([all_ordered_triples[(i * 13) % 336] for i in range(120)], [ALL_PAIRS[(i * 17) % 56] for i in range(79)]),
    )

    suite.add(
        "14_extreme",
        "combined_199_mickey_all_56",
        format_case([all_ordered_triples[(i * 19 + 5) % 336] for i in range(MAX_TOTAL_QUERIES)], []),
    )
    suite.add(
        "14_extreme",
        "combined_199_donald_all_56",
        format_case([], [ALL_PAIRS[(i * 13 + 7) % 56] for i in range(MAX_TOTAL_QUERIES)]),
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3 2\n1 2 3\n4 6 2\n8 7 4\n2 1\n4 6",
        expected=oracle("3 2 1 2 3 4 6 2 8 7 4 2 1 4 6"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "  \t\r\n003\t002 \r\n\n01\t02\t03\r\n  004 006 002  \r\n08\t07\t04\r\n\t02 01\r\n04\t06  ",
        expected=oracle("3 2 1 2 3 4 6 2 8 7 4 2 1 4 6"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "huge_leading_zero_chunk_boundary",
        ("0" * 300_000) + "2 1\n" + ("0" * 5000) + "1 2 3\n4 6 2\n2 1\n",
        expected=oracle("2 1 1 2 3 4 6 2 2 1"),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Statement fixes n=8, k=3 with independent card queries and no graph, tree, or recursive depth; solution is purely iterative.",
    )
    suite.skip(
        "17_memory",
        "Statement bounds total queries at M+D<200 with fixed n=8 and k=3; solution uses constant fixed-size arrays and I/O buffers.",
    )
    suite.skip(
        "18_precision",
        "Statement uses only distinct integers from 1 to 8 with exact card matching and no floating-point math, rounding, or tolerances.",
    )
    suite.skip(
        "19_collision",
        "Statement has no arbitrary keys, strings, or hash lookups; solution indexes a fixed 8-entry array by XOR difference in 0..7.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Statement asks for an exact coherent bijection between triples and ordered pairs with no greedy score or approximation objective.",
    )

    return suite


if __name__ == "__main__":
    suite = build_suite()
    report = suite.write()
    print(f"wrote {report['case_count']} cases ({report['total_input_bytes']}B in, {report['total_output_bytes']}B out)")
