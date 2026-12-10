#!/usr/bin/env python3
import random
from itertools import combinations_with_replacement
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FACES = tuple(range(1, 51))
CAP = 1 << 31

SAMPLE_INPUT = """1
4 1 10 15 20
5 5 2 3 3 1 11 3 16 4 26 1
1
6 1 2 3 4 5 6
6 3 7 6 2 1 13 1
4
6 1 2 3 4 5 6
4 1 2 2 3
3 3 7 9
8 1 4 5 9 23 24 30 38
4 4 48 57 51 37 56 31 63 11
0
"""
SAMPLE_OUTPUT = """Final die face values are 1 1 1 2 6
Impossible
Final die face values are 3 7 9 9
"""


def known_distribution(dice):
    table = {0: 1}
    for die in dice:
        updated = {}
        for total, ways in table.items():
            for face in die:
                updated[total + face] = updated.get(total + face, 0) + ways
        table = {total: min(ways, CAP) for total, ways in updated.items()}
    return table


def vector_of(wanted_sum, table):
    return tuple(min(table.get(wanted_sum - face, 0), CAP) for face in FACES)


def brute_search(vecs, target, faces_required):
    for combo in combinations_with_replacement(FACES, faces_required):
        total = [0] * len(target)
        for face in combo:
            for index in range(len(target)):
                total[index] += vecs[index][face - 1]
        if tuple(total) == target:
            return combo
    return None


def meet_search(vecs, target, faces_required):
    left_size = faces_required // 2
    right_size = faces_required - left_size
    left_map = {}
    for left in combinations_with_replacement(FACES, left_size):
        vector = tuple(sum(vecs[index][face - 1] for face in left)
                       for index in range(len(target)))
        if vector not in left_map or left < left_map[vector]:
            left_map[vector] = left
    best = None
    for right in combinations_with_replacement(FACES, right_size):
        right_vector = tuple(sum(vecs[index][face - 1] for face in right)
                             for index in range(len(target)))
        needed = tuple(target[index] - right_vector[index]
                       for index in range(len(target)))
        if any(value < 0 for value in needed):
            continue
        left = left_map.get(needed)
        if left is None:
            continue
        merged = tuple(sorted(left + right))
        if best is None or merged < best:
            best = merged
    return best


def solve_case(dice, faces_required, targets):
    table = known_distribution(dice)
    vecs = [vector_of(wanted_sum, table) for wanted_sum, _ in targets]
    target = tuple(wanted_count for _, wanted_count in targets)
    return meet_search(vecs, target, faces_required)


def oracle(text):
    tokens = list(map(int, text.split()))
    cursor = 0
    answers = []
    known_dice = tokens[cursor]
    cursor += 1
    while known_dice != 0:
        dice = []
        for _ in range(known_dice):
            face_count = tokens[cursor]
            cursor += 1
            dice.append(tuple(tokens[cursor:cursor + face_count]))
            cursor += face_count
        faces_required = tokens[cursor]
        target_total = tokens[cursor + 1]
        cursor += 2
        targets = []
        for _ in range(target_total):
            targets.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        answer = solve_case(dice, faces_required, targets)
        if answer is None:
            answers.append("Impossible")
        else:
            answers.append("Final die face values are " +
                           " ".join(str(face) for face in answer))
        known_dice = tokens[cursor]
        cursor += 1
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert solve_case([(1, 2, 3)], 1, [(3, 1)]) == (1,)
assert solve_case([(1, 2, 3)], 1, [(3, 2)]) is None
assert solve_case([(1, 1, 2)], 2, [(2, 2)]) == (1, 2)
check_rng = random.Random(909)
for _ in range(40):
    table = known_distribution([(1, 1, 2, 4), (2, 3, 5)])
    vecs = [vector_of(check_rng.randint(0, 12), table) for _ in range(2)]
    target = tuple(check_rng.randint(0, 3) for _ in range(2))
    assert meet_search(vecs, target, 4) == brute_search(vecs, target, 4)


def write(name, cases):
    input_text = ""
    for dice, faces_required, targets in cases:
        input_text += str(len(dice)) + "\n"
        for die in dice:
            input_text += str(len(die)) + " " + " ".join(map(str, die)) + "\n"
        input_text += str(faces_required) + " " + str(len(targets)) + " "
        input_text += " ".join(f"{wanted} {count}" for wanted, count in targets) + "\n"
    input_text += "0\n"
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)

write("2_edges", [
    ([(1, 2, 3)], 1, [(3, 1)]),
    ([(1, 2, 3)], 1, [(3, 2)]),
    ([(1, 2, 3)], 1, [(0, 0)]),
    ([(1, 2, 3)], 1, [(2**31 - 1, 0)]),
    ([(1, 1, 2)], 2, [(2, 2)]),
    ([(1, 2, 3)], 6, [(0, 0)]),
    ([(50,) * 20], 6, [(1000, 1)]),
])

rng = random.Random(20261129)
wide_dice = [tuple(rng.randint(1, 50) for _ in range(20)) for _ in range(20)]
wide_table = known_distribution(wide_dice)
wide_die = (7, 7, 11, 11, 20, 31)
wide_targets = []
for _ in range(10):
    wanted = rng.randint(20, 45)
    ways = sum(wide_table.get(wanted - face, 0) for face in wide_die)
    assert ways < CAP
    wide_targets.append((wanted, ways))
write("3_wide", [
    (wide_dice, 6, wide_targets),
    (wide_dice, 6, [(10**9, 0), (10**9, 5)]),
])

random_cases = []
for _ in range(24):
    count = rng.randint(1, 6)
    dice = [tuple(rng.randint(1, 12) for _ in range(rng.randint(3, 6)))
            for _ in range(count)]
    targets = [(rng.randint(0, 40), rng.randint(0, 4))
               for _ in range(rng.randint(1, 5))]
    random_cases.append((dice, rng.randint(1, 6), targets))
write("4_random", random_cases)

write("5_io", [([(1, 2, 3, 4, 5, 6)], 6, [(6, 6)]) for _ in range(200)])
