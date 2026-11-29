#!/usr/bin/env python3
import os
import random
from itertools import combinations, permutations

CLASS_ONE = [1, 4, 7]
CLASS_TWO = [2, 5, 8]


def brute_best(text):
    best = None
    for size in range(1, len(text) + 1):
        for chosen in combinations(text, size):
            for arrangement in set(permutations(chosen)):
                value = "".join(arrangement).lstrip("0") or "0"
                if int(value) % 15 == 0 and (best is None or (len(value), value) > (len(best), best)):
                    best = value
    return best or "impossible"


def remove_smallest(counts, digits, amount):
    trial = counts[:]
    for digit in digits:
        while amount and trial[digit] > 0:
            trial[digit] -= 1
            amount -= 1
    return trial if amount == 0 else None


def solve_one(text):
    counts = [0] * 10
    for character in text:
        counts[ord(character) - 48] += 1
    candidates = []
    for end in (0, 5):
        if counts[end] == 0:
            continue
        kept = counts[:]
        kept[end] -= 1
        current = sum(digit * amount for digit, amount in enumerate(kept)) % 3
        target = (3 - end % 3) % 3
        change = (current - target) % 3
        if change == 0:
            options = [kept]
        elif change == 1:
            options = [value for value in (remove_smallest(kept, CLASS_ONE, 1),
                                           remove_smallest(kept, CLASS_TWO, 2)) if value is not None]
        else:
            options = [value for value in (remove_smallest(kept, CLASS_TWO, 1),
                                           remove_smallest(kept, CLASS_ONE, 2)) if value is not None]
        if not options:
            continue
        chosen = options[0]
        body = "".join(str(digit) * chosen[digit] for digit in range(9, -1, -1))
        value = (body + str(end)).lstrip("0") or "0"
        if int(value) % 15 == 0:
            candidates.append(value)
    return max(candidates, key=lambda value: (len(value), value)) if candidates else "impossible"


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        answers.append(solve_one(tokens[cursor]))
        cursor += 1
    return "".join(answer + "\n" for answer in answers)


def write(name, strings):
    input_text = str(len(strings)) + "\n" + "".join(text + "\n" for text in strings)
    with open("in/" + name + ".txt", "w") as handle:
        handle.write(input_text)
    with open("out/" + name + ".out", "w") as handle:
        handle.write(oracle(input_text))


assert oracle("1\n02041\n") == "4200\n"
assert solve_one("20") == "0"
assert solve_one("5") == "impossible"
assert solve_one("63170669") == "966630"
rng = random.Random(20261129)
for _ in range(4000):
    text = "".join(rng.choice("0123456789") for _ in range(rng.randint(1, 7)))
    assert solve_one(text) == brute_best(text), text

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
write("1_sample", ["02041"])
write("2_edges", [
    "0", "5", "00", "0005", "15", "51", "555", "999", "1234567890",
    "999999999999", "420024000042", "0000000000000015", "9638520741",
])
write("3_wide", [
    "9" * 1000 + "0", "1" * 999 + "5", "0" * 500 + "555" + "0" * 497,
    "9876543210" * 100,
])
random_strings = ["".join(rng.choice("0123456789") for _ in range(rng.randint(1, 1000))) for _ in range(35)]
write("4_random", random_strings)
write("5_io", ["".join(rng.choice("0123456789") for _ in range(1000)) for _ in range(90)])
