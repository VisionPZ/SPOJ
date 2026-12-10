#!/usr/bin/env python3
import itertools
import os
import random

ROOT = os.path.dirname(os.path.abspath(__file__))
TEAMS = "ABCDE"
PERMUTATIONS = ["".join(items) for items in itertools.permutations(TEAMS)]
PAIRS = list(itertools.combinations(range(5), 2))


def distance(first, second):
    first_positions = {team: index for index, team in enumerate(first)}
    second_positions = {team: index for index, team in enumerate(second)}
    total = 0
    for left, right in PAIRS:
        team_a, team_b = TEAMS[left], TEAMS[right]
        first_order = first_positions[team_a] < first_positions[team_b]
        second_order = second_positions[team_a] < second_positions[team_b]
        if first_order != second_order:
            total += 1
    return total


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while True:
        voter_count = int(tokens[cursor]); cursor += 1
        if voter_count == 0:
            break
        votes = tokens[cursor:cursor + voter_count]
        cursor += voter_count
        best_value = None
        best_ranking = None
        for ranking in PERMUTATIONS:
            value = sum(distance(ranking, vote) for vote in votes)
            if best_value is None or value < best_value:
                best_value = value
                best_ranking = ranking
        answers.append(f"{best_ranking} is the median ranking with value {best_value}.")
    return "\n".join(answers) + "\n"


def render(sets):
    body = []
    for votes in sets:
        body.append(str(len(votes)))
        body.extend(votes)
    body.append("0")
    return "\n".join(body) + "\n"


def write(name, sets):
    text = render(sets)
    with open(os.path.join(ROOT, "in", name + ".txt"), "w") as handle:
        handle.write(text)
    with open(os.path.join(ROOT, "out", name + ".out"), "w") as handle:
        handle.write(oracle(text))


SAMPLE_TEXT = "4\nABDCE\nBACDE\nABCED\nACBDE\n0\n"
assert oracle(SAMPLE_TEXT) == "ABCDE is the median ranking with value 4.\n"
assert distance("ACDBE", "ABCDE") == 2
sample_votes = ["ABDCE", "BACDE", "ABCED", "ACBDE"]
assert sum(distance("CDEAB", vote) for vote in sample_votes) == 26
assert oracle(render([["EDCBA"]])) == "EDCBA is the median ranking with value 0.\n"

hidden = None
for votes in itertools.combinations(PERMUTATIONS[:8], 4):
    answer = oracle(render([list(votes)]))
    if answer.split()[0] not in votes:
        hidden = list(votes)
        break
assert hidden is not None


def build():
    write("1_sample", [sample_votes])
    write("2_edges", [
        ["ABCDE"],
        ["EDCBA"],
        ["ABCDE", "ABCDE", "ABCDE"],
        ["ABCDE", "EDCBA"],
        hidden,
        PERMUTATIONS[:100],
    ])

    rng = random.Random(20261129)
    wide = []
    for _ in range(80):
        wide.append([rng.choice(PERMUTATIONS) for _ in range(100)])
    write("3_wide", wide)

    random_sets = []
    for _ in range(200):
        count = rng.randint(1, 100)
        random_sets.append([rng.choice(PERMUTATIONS) for _ in range(count)])
    write("4_random", random_sets)

    io_sets = []
    for _ in range(3000):
        count = rng.randint(80, 100)
        io_sets.append([rng.choice(PERMUTATIONS) for _ in range(count)])
    write("5_io", io_sets)


os.makedirs(os.path.join(ROOT, "in"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
with open(os.path.join(ROOT, "in", "1_sample.txt"), "w") as handle:
    handle.write(SAMPLE_TEXT)
with open(os.path.join(ROOT, "out", "1_sample.out"), "w") as handle:
    handle.write(oracle(SAMPLE_TEXT))
build()
