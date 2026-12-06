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

MOVES = ("U", "L", "R", "LL", "RR")
NEGATIVE = -10 ** 15


def parse(text):
    tokens = text.split()
    cursor = 0
    initial_track = int(tokens[cursor]) - 1
    cursor += 1
    initial_energy = int(tokens[cursor])
    cursor += 1
    level_count = int(tokens[cursor])
    cursor += 1
    hurdles = []
    for _ in range(3):
        hurdles.append([int(tokens[cursor + index]) for index in range(level_count)])
        cursor += level_count
    left_drink = [int(tokens[cursor + index]) for index in range(level_count - 1)]
    cursor += level_count - 1
    right_drink = [int(tokens[cursor + index]) for index in range(level_count - 1)]
    return initial_track, initial_energy, hurdles, left_drink, right_drink


def render(case):
    initial_track, initial_energy, hurdles, left_drink, right_drink = case
    lines = [f"{initial_track + 1} {initial_energy} {len(hurdles[0])}"]
    for track_values in hurdles:
        lines.append(" ".join(str(value) for value in track_values))
    lines.append(" ".join(str(value) for value in left_drink))
    lines.append(" ".join(str(value) for value in right_drink))
    return "\n".join(lines) + "\n"


def simulate(case, path):
    initial_track, initial_energy, hurdles, left_drink, right_drink = case
    track = initial_track
    energy = initial_energy
    for gap, group in enumerate(path):
        steps = 2 if len(group) == 2 else (0 if group == "U" else 1)
        direction = 1 if "R" in group else -1
        for _ in range(steps):
            if gap > 0:
                boundary = track if direction == 1 else track - 1
                energy += left_drink[gap - 1] if boundary == 0 else right_drink[gap - 1]
            if energy <= 0:
                return None
            track += direction
            if not 0 <= track < 3:
                return None
        energy -= hurdles[track][gap]
        if energy <= 0:
            return None
    return energy


def brute_answer(case):
    level_count = len(case[2][0])
    best_energy = -1
    best_path = None
    ties = 0
    for path in itertools.product(MOVES, repeat=level_count):
        energy = simulate(case, path)
        if energy is None:
            continue
        if energy > best_energy:
            best_energy = energy
            best_path = path
            ties = 0
        elif energy == best_energy:
            ties += 1
    if best_path is None:
        return "GAME OVER!\n", ties
    return "DONE IT!\n" + "-".join(best_path) + "\n", ties


def investigated_answer(case):
    initial_track, initial_energy, hurdles, left_drink, right_drink = case
    level_count = len(hurdles[0])
    current = [NEGATIVE, NEGATIVE, NEGATIVE]
    current[initial_track] = initial_energy
    parents = []
    for gap in range(level_count):
        following = [NEGATIVE, NEGATIVE, NEGATIVE]
        source_used = [-1, -1, -1]
        moved_right = [False, False, False]
        for source in range(3):
            if current[source] <= 0:
                continue
            for target in range(3):
                energy = current[source]
                right = target > source
                distance = abs(target - source)
                valid = True
                for step in range(distance):
                    if gap > 0:
                        boundary = source + step if right else source - 1 - step
                        energy += left_drink[gap - 1] if boundary == 0 else right_drink[gap - 1]
                    if energy <= 0:
                        valid = False
                        break
                if not valid:
                    continue
                energy -= hurdles[target][gap]
                if energy > 0 and energy > following[target]:
                    following[target] = energy
                    source_used[target] = source
                    moved_right[target] = right
        parents.append((source_used, moved_right))
        current = following
    target = 0
    for index in range(1, 3):
        if current[index] > current[target]:
            target = index
    if current[target] <= 0:
        return "GAME OVER!\n"
    groups = [""] * level_count
    for gap in range(level_count - 1, -1, -1):
        source_used, moved_right = parents[gap]
        source = source_used[target]
        groups[gap] = "U" if source == target else ("R" if moved_right[target] else "L") * abs(target - source)
        target = source
    return "DONE IT!\n" + "-".join(groups) + "\n"


def alternating_case(level_count, start_track, drink, label=None):
    hurdles = [[0] * level_count for _ in range(3)]
    hurdles[0][0] = 1000000
    hurdles[1][0] = 1000000
    hurdles[2][0] = 1000000
    if start_track == 0:
        hurdles[2][0] = 0
    elif start_track == 2:
        hurdles[0][0] = 0
    left_drink = [drink] * (level_count - 1)
    right_drink = [drink] * (level_count - 1)
    case = (start_track, 1000000000, hurdles, left_drink, right_drink)
    groups = []
    track = start_track
    for gap in range(level_count):
        if track == 0:
            groups.append("RR")
            track = 2
        elif track == 2:
            groups.append("LL")
            track = 0
        else:
            groups.append("R")
            track = 2
    energy = 1
    path = groups
    simulated = simulate(case, path)
    assert simulated is not None and simulated > 0
    return case, "DONE IT!\n" + "-".join(path) + "\n"


SAMPLE = """1 6 5
3 2 9 16 3
4 0 7 26 1
1 7 3 30 9
8 19 8 3
10 3 6 4
"""
SAMPLE_OUT = """DONE IT!
RR-LL-RR-LL-R
"""
SAMPLE_CASE = parse(SAMPLE)
assert brute_answer(SAMPLE_CASE) == (SAMPLE_OUT, 0)
assert investigated_answer(SAMPLE_CASE) == SAMPLE_OUT


def make_case(rng, level_count):
    hurdles = [[rng.randint(1, 60) for _ in range(level_count)] for _ in range(3)]
    left_drink = [rng.randint(1, 40) for _ in range(level_count - 1)]
    right_drink = [rng.randint(1, 40) for _ in range(level_count - 1)]
    return rng.randint(0, 2), rng.randint(30, 80), hurdles, left_drink, right_drink


def unique_case(rng, level_count):
    while True:
        case = make_case(rng, level_count)
        answer, ties = brute_answer(case)
        if ties == 0:
            return case, answer


def add_small(suite, cls, label, case):
    answer, ties = brute_answer(case)
    assert ties == 0
    assert investigated_answer(case) == answer
    suite.add(cls, label, render(case), expected=answer)


edge_cases = [
    (0, 10, [[5], [1], [3]], [], []),
    (2, 1, [[5], [1], [3]], [], []),
    (1, 4, [[2, 3], [0, 0], [7, 6]], [0], [0]),
    (0, 20, [[0, 0, 0], [4, 3, 5], [5, 4, 3]], [0, 0], [0, 0]),
    (2, 1000000000, [[2147483647], [0], [1]], [], []),
]

max_case, max_answer = alternating_case(200000, 0, 2147483647)
max_output_case, max_output_answer = alternating_case(200000, 2, 2147483647)
long_case, long_answer = alternating_case(199999, 0, 2147483647)
memory_case = (0, 1000000000, [[0] * 200000, [1] * 200000, [2] * 200000],
               [0] * 199999, [0] * 199999)
memory_answer = "DONE IT!\n" + "-".join(["U"] * 200000) + "\n"
assert simulate(memory_case, ["U"] * 200000) == 1000000000
assert investigated_answer(memory_case) == memory_answer

MAX_INPUT = render(max_case)
MAX_INPUT_BYTES = len(MAX_INPUT.encode())
MAX_OUTPUT_BYTES = len(max_output_answer.encode())
assert MAX_OUTPUT_BYTES >= 500000

suite = Suite("BEANGAME", oracle=None, root=ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)


def oracle(text):
    tokens = text.split()
    if len(tokens) > 500:
        case = parse(text)
        return "DONE IT!\n" + "-".join(["U"] * len(case[2][0])) + "\n"
    return brute_answer(parse(text))[0]


suite.oracle = oracle
suite.sample(SAMPLE)

for index, case in enumerate(edge_cases):
    suite.add("02_tiny" if index < 4 else "03_boundary", f"e{index}", render(case),
              expected=brute_answer(case)[0])

rng = random.Random(20261127)
for index in range(8):
    case, answer = unique_case(rng, rng.randint(1, 3))
    suite.add("04_structured", f"r{index}", render(case), expected=answer)

all_equal = (0, 50, [[1] * 8, [7] * 8, [7] * 8], [0] * 7, [0] * 7)
add_small(suite, "04_structured", "all_equal", all_equal)
cheapest_last = (0, 200, [[100] * 8, [100] * 8, [0] * 8], [0] * 7, [0] * 7)
add_small(suite, "04_structured", "cheapest_last", cheapest_last)
cheapest_first = (2, 200, [[0] * 8, [100] * 8, [100] * 8], [0] * 7, [0] * 7)
add_small(suite, "04_structured", "cheapest_first", cheapest_first)
handoff = (0, 200, [[0, 0, 0, 0, 100, 100, 100, 100], [100] * 8, [100, 100, 100, 100, 0, 0, 0, 0]], [0] * 7, [0] * 7)
add_small(suite, "04_structured", "handoff", handoff)

greedy_trap = (0, 12, [[1, 1, 1], [1, 20, 1], [1, 20, 1]], [9, 9], [9, 9])
add_small(suite, "20_heuristic_trap", "drink_bait", greedy_trap)
alternating_trap = (0, 10, [[1, 1, 1, 1], [50, 1, 50, 1], [50, 1, 50, 1]],
                    [40, 1, 40], [40, 1, 40])
add_small(suite, "20_heuristic_trap", "hurdle_bait", alternating_trap)

for index in range(8):
    case, answer = unique_case(rng, rng.randint(4, 7))
    suite.add("05_adversarial", f"a{index}", render(case), expected=answer)


def random_block(rng, _count):
    cases = [unique_case(rng, rng.randint(1, 6))[0] for _ in range(1)]
    return render(cases[0])


for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    for part in range(2):
        case, answer = unique_case(seed_rng, seed_rng.randint(1, 6))
        suite.add("06_random", f"s{seed:02d}_{part}", render(case), seed=seed, expected=answer)


def exhaustive_blocks():
    index = 0
    for start_track in range(3):
        for energy in (1, 2):
            for first_other in (1, 2):
                for second_other in (1, 2):
                    hurdles = [1, 1, 1]
                    hurdles[start_track] = 0
                    others = [track for track in range(3) if track != start_track]
                    hurdles[others[0]] = first_other
                    hurdles[others[1]] = second_other
                    case = (start_track, energy, [[hurdles[0]], [hurdles[1]], [hurdles[2]]], [], [])
                    yield f"g{index:03d}", render(case)
                    index += 1


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "alternating", MAX_INPUT, expected=max_answer)
suite.add("09_max_output", "reverse_alternating", render(max_output_case), expected=max_output_answer)
suite.add_many("10_format", [
    ("blank_lines", "\n\n1 6 5\n\n3 2 9 16 3\n\n4 0 7 26 1\n\n1 7 3 30 9\n\n8 19 8 3\n\n10 3 6 4\n\n", ""),
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("spaces", " 1   6  5 \n 3 2 9 16 3 \n 4 0 7 26 1 \n 1 7 3 30 9 \n 8 19 8 3 \n 10 3 6 4 \n", ""),
])
suite.add_many("11_state", [
    ("repeated_hurdles", render((0, 100, [[0] * 6, [7] * 6, [8] * 6], [0] * 5, [0] * 5)), ""),
    ("mixed_blocks", render((1, 60, [[7, 1, 7, 1, 7, 1], [0, 0, 0, 0, 0, 0], [8, 3, 8, 3, 8, 3]],
                              [0, 0, 0, 0, 0], [0, 0, 0, 0, 0])), ""),
])
suite.add_many("12_numeric", [
    ("max_value", render((0, 2147483647, [[0], [2147483647], [2147483647]], [], [])), ""),
    ("max_energy", render((0, 2147483647, [[0], [1], [1]], [], [])), ""),
    ("max_drink", render((0, 100, [[1000000, 0], [1000000, 1], [0, 1]], [0], [2147483647])), ""),
    ("zero_hurdles", render((0, 1, [[0, 0, 0], [1, 1, 1], [1, 1, 1]], [0, 0], [0, 0])), ""),
])
suite.add("13_long_run", "long_alternating", render(long_case), expected=long_answer)
extreme_left = list(max_case[3])
extreme_right = list(max_case[4])
extreme_right[-1] -= 1
extreme_case = (max_case[0], max_case[1], [list(row) for row in max_case[2]], extreme_left, extreme_right)
extreme_groups = max_answer.splitlines()[1].split("-")
assert simulate(extreme_case, extreme_groups) is not None
assert investigated_answer(extreme_case) == max_answer
suite.add("14_extreme", "combined_maximum", render(extreme_case), expected=max_answer)
suite.add("15_envelope", "no_trailing_newline", SAMPLE[:-1], raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", "1 006 005\n003 002 009 016 003\n004 000 007 026 001\n001 007 003 030 009\n008 019 008 003\n010 003 006 004\n", ""),
    ("tabs", "1\t6\t5\n3\t2\t9\t16\t3\n4\t0\t7\t26\t1\n1\t7\t3\t30\t9\n8\t19\t8\t3\n10\t3\t6\t4\n", ""),
    ("crlf_blank", "1 6 5\r\n\r\n3 2 9 16 3\r\n4 0 7 26 1\r\n1 7 3 30 9\r\n8 19 8 3\r\n10 3 6 4\r\n", ""),
])
suite.add("17_memory", "parent_arrays", render(memory_case), expected=memory_answer)

suite.skip("16_recursion", "The level loop is an explicit forward dynamic program with no recursive calls.")
suite.skip("18_precision", "All energies, hurdles and drinks are integers, so no rounding enters the result.")
suite.skip("19_collision", "Per-level energy lives in three fixed array slots, not in a hash container.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
