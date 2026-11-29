#!/usr/bin/env python3
import os
import random
from itertools import product


def brute_count(cube_limit, height, bottom):
    ways = 0
    for steps in product((-1, 1), repeat=height - 1):
        cubes = bottom
        used = bottom
        valid = True
        for step in steps:
            cubes += step
            if cubes < 1:
                valid = False
                break
            used += cubes
        if valid and used <= cube_limit:
            ways += 1
    return ways


def total_ways(height, bottom):
    ways = [0] * (bottom + height + 2)
    ways[bottom] = 1
    for level in range(2, height + 1):
        following = [0] * len(ways)
        for cubes, count in enumerate(ways):
            if count == 0:
                continue
            if cubes + 1 <= bottom + level - 1:
                following[cubes + 1] += count
            if cubes - 1 >= 1:
                following[cubes - 1] += count
        ways = following
    return sum(ways)


def max_total(height, bottom):
    return height * bottom + height * (height - 1) // 2


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        cube_limit = int(tokens[cursor])
        height = int(tokens[cursor + 1])
        bottom = int(tokens[cursor + 2])
        cursor += 3
        if bottom > cube_limit:
            answers.append("0")
            continue
        if cube_limit >= max_total(height, bottom):
            answers.append(str(total_ways(height, bottom)))
            continue
        states = {(bottom, bottom): 1}
        for level in range(2, height + 1):
            following = {}
            for (cubes, used), count in states.items():
                for next_cubes in (cubes - 1, cubes + 1):
                    if next_cubes < 1:
                        continue
                    next_used = used + next_cubes
                    if next_used <= cube_limit:
                        key = (next_cubes, next_used)
                        following[key] = following.get(key, 0) + count
            states = following
        answers.append(str(sum(states.values())))
    return "".join(answer + "\n" for answer in answers)


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(
        f"{limit} {height} {bottom}\n" for limit, height, bottom in cases)
    with open("in/" + name + ".txt", "w") as handle:
        handle.write(input_text)
    with open("out/" + name + ".out", "w") as handle:
        handle.write(oracle(input_text))


assert oracle("2\n7 3 2\n22 5 4\n") == "2\n10\n"
assert oracle("1\n1 1 1\n") == "1\n"
assert oracle("1\n32767 60 10\n") == str(total_ways(60, 10)) + "\n"
for limit in range(1, 25):
    for height in range(1, 7):
        for bottom in range(1, 5):
            assert oracle(f"1\n{limit} {height} {bottom}\n") == str(brute_count(limit, height, bottom)) + "\n"

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
write("1_sample", [(7, 3, 2), (22, 5, 4)])
write("2_edges", [
    (1, 1, 1), (1, 2, 1), (2, 2, 1), (32767, 1, 10), (32767, 60, 10),
    (2370, 60, 10), (2369, 60, 10), (7, 3, 2), (22, 5, 4),
])
write("3_wide", [(500, 60, 1), (500, 60, 10), (1500, 40, 10), (32767, 30, 9)])
rng = random.Random(20261129)
write("4_random", [(rng.randint(1, 2500), rng.randint(1, 60), rng.randint(1, 10)) for _ in range(30)])
write("5_io", [(rng.randint(1, 32767), rng.randint(1, 60), rng.randint(1, 10)) for _ in range(1001)])
