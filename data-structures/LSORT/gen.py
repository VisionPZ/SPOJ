#!/usr/bin/env python3
import random
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def brute_answer(sequence):
    size = len(sequence)
    best = 10 ** 18
    for split in range(size + 1):
        @lru_cache(maxsize=None)
        def solve(left_used, right_used):
            if left_used + right_used == size:
                return 0
            removed = set(range(split - left_used + 1, split + 1))
            removed |= set(range(split + 1, split + right_used + 1))
            remaining = [value for value in sequence if value not in removed]
            step = left_used + right_used + 1
            total = 10 ** 18
            if left_used < split:
                value = split - left_used
                total = min(total, step * (remaining.index(value) + 1) +
                            solve(left_used + 1, right_used))
            if right_used < size - split:
                value = split + right_used + 1
                total = min(total, step * (remaining.index(value) + 1) +
                            solve(left_used, right_used + 1))
            return total
        best = min(best, solve(0, 0))
    return best


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        size = int(tokens[cursor])
        cursor += 1
        sequence = [int(tokens[cursor + index]) for index in range(size)]
        cursor += size
        if sequence == list(range(1, size + 1)) or \
                sequence == list(range(size, 0, -1)):
            answers.append(str(size * (size + 1) // 2))
        else:
            assert size <= 12
            answers.append(str(brute_answer(sequence)))
    return "\n".join(answers) + "\n"


def write(name, cases):
    body = [str(len(cases)) + "\n"]
    for sequence in cases:
        body.append(str(len(sequence)) + "\n")
        body.append(" ".join(str(value) for value in sequence) + "\n")
    input_text = "".join(body)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


assert oracle("1\n4\n4 1 3 2\n") == "15\n"
assert brute_answer([4, 1, 3, 2]) == 15
assert oracle("1\n4\n1 2 3 4\n").strip() == "10"
assert oracle("1\n1000\n" + " ".join(str(v) for v in range(1, 1001)) +
              "\n").strip() == "500500"

random.seed(20261129)
sampled = []
for size in range(1, 9):
    for _ in range(5):
        sequence = list(range(1, size + 1))
        random.shuffle(sequence)
        sampled.append(sequence)
for sequence in sampled:
    assert oracle("1\n" + str(len(sequence)) + "\n" +
                  " ".join(str(value) for value in sequence) +
                  "\n").strip() == str(brute_answer(sequence))

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

write("1_sample", [[4, 1, 3, 2]])
write("2_edges", [[1], [1, 2], [2, 1], [4, 1, 3, 2],
                  list(range(1, 1001)), list(range(1000, 0, -1))])
write("3_wide", [list(range(1, 1001)), list(range(1000, 0, -1)),
                 list(range(1, 1001)), list(range(1000, 0, -1))])
write("4_random", [random.sample(range(1, 11), 10) for _ in range(10)])
write("5_io", [list(range(1, 1001)) for _ in range(10)])
