#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

VALUE_CAP = 100000000
MAX_VALUE = VALUE_CAP - 1
BFS_LIMIT = 4096
NO_TABLET = "No accounting tablet"
SAMPLE_INPUT = """10000 1000 22000
24 13 2
5100 700 200
54 16 158
360 6 72
25 10 5
0 0 0
"""
SAMPLE_OUTPUT = """4
No accounting tablet
3
No accounting tablet
16
1
"""


def build_unit_distances(limit):
    distances = [-1] * (limit + 1)
    distances[0] = 0
    queue = deque([0])
    while queue:
        unit = queue.popleft()
        for step in (1, 2, 3):
            for neighbour in (unit + step, max(0, unit - step)):
                if neighbour <= limit and distances[neighbour] < 0:
                    distances[neighbour] = distances[unit] + 1
                    queue.append(neighbour)
    return distances


UNIT_DISTANCES = build_unit_distances(BFS_LIMIT)


def minimum_players(units):
    distance = abs(units)
    if distance <= BFS_LIMIT:
        return UNIT_DISTANCES[distance]
    blocks, remainder = divmod(distance, 3)
    players = blocks + UNIT_DISTANCES[remainder]
    assert players * 3 >= distance
    assert (players - 1) * 3 < distance
    return players


def exact_players(initial_pot, bet, final_pot):
    """Statement-faithful BFS: a turn may start under the bet, then the game ends."""
    if initial_pot == final_pot:
        return 0
    limit = max(initial_pot, final_pot) + 3 * bet
    distances = {initial_pot: 0}
    queue = deque([initial_pot])
    while queue:
        pot = queue.popleft()
        depth = distances[pot]
        if depth > 0 and pot < bet:
            continue
        for label in (1, 2, 3):
            raised = pot + label * bet
            capped = pot - min(label, pot // bet) * bet
            for neighbour in (raised, capped):
                if neighbour > limit or neighbour in distances:
                    continue
                distances[neighbour] = depth + 1
                if neighbour == final_pot:
                    return depth + 1
                queue.append(neighbour)
    return None


def answer_for(initial_pot, bet, final_pot):
    if bet <= 0:
        return NO_TABLET
    difference = final_pot - initial_pot
    if difference % bet != 0:
        return NO_TABLET
    return str(minimum_players(difference // bet))


def parse_numbers(text):
    for line in text.splitlines():
        for token in line.split():
            yield int(token)


def oracle(text):
    numbers = parse_numbers(text)
    lines = []
    while True:
        try:
            initial_pot = next(numbers)
        except StopIteration:
            break
        bet = next(numbers)
        final_pot = next(numbers)
        if bet == 0:
            break
        lines.append(answer_for(initial_pot, bet, final_pot))
    return "".join(line + "\n" for line in lines)


def format_cases(cases):
    body = "".join(f"{initial_pot} {bet} {final_pot}\n"
                   for initial_pot, bet, final_pot in cases)
    return body + "0 0 0\n"


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("3 1 3\n3 4 3\n3 4 7\n0 0 0\n") == "0\n0\n1\n"
assert oracle("10000 1500 11500\n0 0 0\n") == "1\n"
assert oracle("1 2 2\n0 0 0\n") == NO_TABLET + "\n"

for tiny_initial in range(1, 26):
    for tiny_bet in range(1, 13):
        for tiny_final in range(0, 51):
            direct = exact_players(tiny_initial, tiny_bet, tiny_final)
            expected = NO_TABLET if direct is None else str(direct)
            assert expected == answer_for(tiny_initial, tiny_bet, tiny_final), (
                tiny_initial, tiny_bet, tiny_final)


def tiny_blocks():
    return [
        [(1, 1, 1)],
        [(1, 1, 0)],
        [(1, 1, 2)],
        [(1, 1, 4)],
        [(1, 2, 1)],
        [(1, 2, 3)],
        [(1, 2, 0)],
        [(1, 2, 7)],
        [(2, 1, 0)],
        [(1, 3, 4)],
        [(1, 3, 5)],
        [(2, 2, 3)],
        [(1, 1, 3), (3, 1, 1), (2, 2, 2)],
        [(1, 2, 2), (2, 2, 1), (3, 2, 4)],
        [(1, 5, 6), (1, 5, 16), (4, 5, 19)],
    ]


def boundary_blocks():
    return [
        [(1, 1, MAX_VALUE)],
        [(MAX_VALUE, 1, 0)],
        [(MAX_VALUE, MAX_VALUE, 0)],
        [(MAX_VALUE, MAX_VALUE, MAX_VALUE)],
        [(MAX_VALUE, 1, MAX_VALUE)],
        [(MAX_VALUE, 1, MAX_VALUE - 1)],
        [(MAX_VALUE - 1, MAX_VALUE, 0)],
        [(1, MAX_VALUE, 1)],
        [(1, MAX_VALUE, MAX_VALUE)],
        [(1, MAX_VALUE // 3, MAX_VALUE // 3 + 1)],
        [(MAX_VALUE // 2, MAX_VALUE, MAX_VALUE // 2)],
        [(MAX_VALUE - 1, MAX_VALUE, MAX_VALUE)],
        [(2, MAX_VALUE, MAX_VALUE - 1)],
        [(99999997, 99999999, 99999999)],
        [(99999999, 99999998, 1)],
        [(1, 2, MAX_VALUE)],
        [(99999999, 2, 1)],
        [(1, 3, 99999997)],
    ]


def structured_blocks():
    return [
        [(5, 7, 5), (1000000, 3, 1000000), (12345678, 12345678, 12345678),
         (2, 99999999, 2), (99999999, 3, 99999999)],
        [(10 + index, 7, 10 + index + 7 * (index % 4)) for index in range(20)],
        [(1000 - index, 9, 1000 - index - 9 * (index % 3)) for index in range(20)],
        [(42, 5, 57)] * 25,
        [(100 + index, 4, 104 + index) for index in range(10)]
        + [(100 + index, 4, 105 + index) for index in range(10)],
        [(2 ** (index % 20) + 1, 1 + index, 2 ** (index % 20) + 1 + (index % 7))
         for index in range(20)],
    ]


def adversarial_blocks():
    return [
        ("judge_comment", [(3, 1, 3), (3, 4, 3), (3, 4, 7)]),
        ("under_bet_reachable", [(1, 2, 3), (1, 10, 11), (9, 10, 19),
                                 (5, 10, 45), (1, 100, 301), (1, 100, 401),
                                 (9, 10, 39), (9, 10, 49)]),
        ("under_bet_large", [(1, 49999999, 50000000), (49999998, 49999999, 99999997),
                             (1, 33333333, 33333334), (1, 9999999, 10000000),
                             (2, 3, 50000000)]),
        ("under_bet_unreachable", [(1, 10, 12), (9, 10, 10), (5, 10, 8),
                                   (1, 2, 0), (3, 4, 4), (1, 100, 250)]),
        ("at_bet_boundary", [(10, 10, 7), (10, 10, 13), (10, 10, 0),
                             (10, 10, 20), (10, 10, 40), (10, 10, 70)]),
    ]


def random_block(rng, count):
    cases = []
    while len(cases) < count:
        shape = rng.random()
        if shape < 0.25:
            initial_pot = rng.randint(1, MAX_VALUE)
            bet = rng.randint(1, MAX_VALUE)
            final_pot = rng.randint(0, MAX_VALUE)
        elif shape < 0.5:
            bet = rng.randint(1, MAX_VALUE // 4)
            initial_pot = rng.randint(1, MAX_VALUE // 2)
            final_pot = initial_pot + rng.randint(-12, 12) * bet
            if final_pot < 0 or final_pot > MAX_VALUE:
                continue
        elif shape < 0.75:
            bet = rng.randint(2, MAX_VALUE // 2)
            initial_pot = rng.randint(1, bet - 1)
            final_pot = initial_pot + rng.randint(1, 6) * bet
            if final_pot > MAX_VALUE:
                continue
        else:
            bet = rng.randint(1, 1000)
            initial_pot = bet * rng.randint(1, 3)
            final_pot = rng.randint(0, min(MAX_VALUE, initial_pot + 4 * bet))
        cases.append((initial_pot, bet, final_pot))
    return format_cases(cases)


def exhaustive_blocks():
    for bet in range(1, 9):
        cases = [(initial_pot, bet, final_pot)
                 for initial_pot in range(1, 8)
                 for final_pot in range(0, 12)]
        yield f"bet{bet}", format_cases(cases)


def max_input_text(count):
    parts = []
    for index in range(count):
        initial_pot = MAX_VALUE - (index % 1000)
        bet = 1 + (index * 7919) % MAX_VALUE
        final_pot = (index * 104729) % VALUE_CAP
        parts.append(f"{initial_pot} {bet} {final_pot}\n")
    parts.append("0 0 0\n")
    return "".join(parts)


def max_output_text(count):
    parts = []
    for index in range(count):
        if index % 5 == 4:
            parts.append(f"{MAX_VALUE} 1 0\n")
        else:
            parts.append("24 13 2\n")
    parts.append("0 0 0\n")
    return "".join(parts)


def format_blocks():
    return [
        ("blank_lines", "10000 1000 22000\n\n24 13 2\n\n\n5100 700 200\n\n0 0 0\n"),
        ("extra_spaces", "  10000   1000  22000  \n24\t13\t2\n5100    700 200\n0 0 0\n"),
        ("crlf", "10000 1000 22000\r\n24 13 2\r\n5100 700 200\r\n0 0 0\r\n"),
        ("leading_blank", "\n\n10000 1000 22000\n0 0 0\n"),
        ("spaces_terminator", "3 4 7\n   0   0   0\n"),
    ]


def state_blocks():
    structured = [(10000 + index, 7, 10000 + index - 7 * (index % 5))
                  for index in range(8)]
    mixed = [(3, 4, 7), (9, 10, 19), (5, 10, 45), (1, 100, 301)]
    extremes = [(MAX_VALUE, 1, 0), (1, 1, 0), (MAX_VALUE, 1, MAX_VALUE), (1, 2, 3)]
    tablets = [(1, 2, 2), (1, 2, 3), (1, 2, 4), (5, 7, 5)]
    return [
        ("repeat_block", structured * 20),
        ("mixed_blocks", mixed * 20),
        ("wide_then_narrow", extremes * 15),
        ("tablet_then_number", tablets * 20),
    ]


def numeric_blocks():
    return [
        [(MAX_VALUE, 1, 0), (1, 1, MAX_VALUE)],
        [(MAX_VALUE, 2, 1), (1, 2, MAX_VALUE)],
        [(MAX_VALUE, 3, 0), (1, 3, 99999997)],
        [(MAX_VALUE, MAX_VALUE, 0), (1, 49999999, 50000000),
         (49999998, 49999999, 99999997)],
        [(2, MAX_VALUE, MAX_VALUE), (MAX_VALUE, MAX_VALUE, MAX_VALUE - 1)],
        [(MAX_VALUE, 1, 1), (1, 1, MAX_VALUE)],
    ]


def add_blocks(suite, case_class, blocks):
    for index, item in enumerate(blocks):
        if isinstance(item, tuple):
            label, block = item
        else:
            label, block = f"b{index:03d}", item
        suite.add(case_class, label, format_cases(block))


MAX_INPUT_TEXT = max_input_text(250000)
MAX_OUTPUT_TEXT = max_output_text(500000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_TEXT)
LONG_RUN_TEXT = format_cases([(99999991, 3, 99999991 + 3 * (index % 9))
                             for index in range(200000)])
MEMORY_TEXT = format_cases([(MAX_VALUE - index % 7, MAX_VALUE - index % 5,
                             MAX_VALUE - index % 3) for index in range(250000)])

suite = Suite("BROUL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_INPUT)
add_blocks(suite, "02_tiny", tiny_blocks())
add_blocks(suite, "03_boundary", boundary_blocks())
add_blocks(suite, "04_structured", structured_blocks())
add_blocks(suite, "05_adversarial", adversarial_blocks())
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "cases", MAX_INPUT_TEXT)
suite.add("09_max_output", "cases", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_EXPECTED)
for format_label, format_text in format_blocks():
    suite.add("10_format", format_label, format_text)
add_blocks(suite, "11_state", state_blocks())
add_blocks(suite, "12_numeric", numeric_blocks())
suite.add("13_long_run", "repeat_max", LONG_RUN_TEXT)
suite.add("14_extreme", "combined", format_cases(
    [(MAX_VALUE - index % 11, 1 + index % 9, MAX_VALUE - index % 13)
     for index in range(150000)]))
suite.add("15_envelope", "no_terminator", "10000 1000 22000\n24 13 2\n", raw=True)
suite.add("15_envelope", "no_final_newline", "360 6 72\n25 10 5", raw=True)
suite.add("15_envelope", "leading_zeros", "000010000 0001000 00022000\n0 0 0\n")
suite.add("15_envelope", "tabs_crlf", "10000\t1000\t22000\r\n24\t13\t2\r\n0 0 0\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "3 4 7   \n  0 0 0  \n")
suite.skip("16_recursion",
           "the program is a flat loop over input tokens with no recursion or deep call chain")
suite.add("17_memory", "largest_input", MEMORY_TEXT)
suite.skip("18_precision",
           "all values are integers below 10^8 and the answer is integer arithmetic only")
suite.skip("19_collision",
           "the scanner and the arithmetic use no hash container or associative lookup")
suite.add_many("20_heuristic_trap", [
    format_cases([(3, 5, 8), (7, 3, 1), (2, 7, 9)]),
    format_cases([(4, 3, 13), (8, 5, 3), (6, 7, 20)]),
    format_cases([(10, 10, 37), (10, 10, 43), (10, 10, 3)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
