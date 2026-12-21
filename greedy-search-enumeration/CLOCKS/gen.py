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

CODE = "CLOCKS"
SAMPLE = "3 3 0\n2 2 2\n2 1 2\n"
MOVES = [[0, 1, 3, 4], [0, 1, 2], [1, 2, 4, 5], [0, 3, 6], [1, 3, 4, 5, 7],
         [2, 5, 8], [3, 4, 6, 7], [6, 7, 8], [4, 5, 7, 8]]
STATE_COUNT = 1 << 18


def apply_once(state, move):
    result = state
    for clock in move:
        digit = (result >> (2 * clock)) & 3
        result ^= (1 if digit % 2 == 0 else 3) << (2 * clock)
    return result


PERM = []
for move in MOVES:
    table = [0] * STATE_COUNT
    for state in range(STATE_COUNT):
        table[state] = apply_once(state, move)
    PERM.append(table)
INVERSE = []
for table in PERM:
    inverse = [0] * STATE_COUNT
    for state in range(STATE_COUNT):
        inverse[state] = table[table[table[state]]]
    INVERSE.append(inverse)
DISTANCE = [-1] * STATE_COUNT
DISTANCE[0] = 0
queue = deque([0])
while queue:
    state = queue.popleft()
    for move_index in range(9):
        predecessor = INVERSE[move_index][state]
        if DISTANCE[predecessor] < 0:
            DISTANCE[predecessor] = DISTANCE[state] + 1
            queue.append(predecessor)


def best_sequence(state):
    sequence = []
    while state != 0:
        distance = DISTANCE[state]
        for move_index in range(9):
            following = PERM[move_index][state]
            if DISTANCE[following] == distance - 1:
                sequence.append(move_index + 1)
                state = following
                break
    return sequence


def encode(dials):
    return sum(dial << (2 * index) for index, dial in enumerate(dials))


def oracle(text):
    dials = [int(token) for token in text.split()]
    return " ".join(str(move) for move in best_sequence(encode(dials))) + "\n"


def brute_force(dials):
    best = None
    for mask in range(STATE_COUNT):
        state = list(dials)
        for move_index in range(9):
            for _ in range((mask >> (2 * move_index)) & 3):
                for clock in MOVES[move_index]:
                    state[clock] = (state[clock] + 1) % 4
        if any(state):
            continue
        sequence = []
        for move_index in range(9):
            sequence += [move_index + 1] * ((mask >> (2 * move_index)) & 3)
        if best is None or (len(sequence), sequence) < (len(best), best):
            best = sequence
    return best


def dial_text(dials):
    return " ".join(str(dial) for dial in dials) + "\n"


def random_block(rng, per_seed):
    return dial_text([rng.randint(0, 3) for _ in range(9)])


def exhaustive_inputs():
    for first in range(4):
        for second in range(4):
            for third in range(4):
                yield (f"a{first}b{second}c{third}",
                       dial_text([first, second, third, 1, 1, 1, 1, 1, 1]))


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=18, max_output_bytes=54)

    assert oracle(SAMPLE) == "4 5 8 9\n"
    assert brute_force([3, 3, 0, 2, 2, 2, 2, 1, 2]) == [4, 5, 8, 9]
    assert oracle("0 0 0 0 0 0 0 0 0\n") == "\n"
    assert max(DISTANCE) == 27

    by_distance = {}
    for state in range(STATE_COUNT):
        by_distance.setdefault(DISTANCE[state], []).append(state)
    farthest = by_distance[27][0]
    next_far = by_distance[26][0]
    another_far = by_distance[26][1]
    short_far = by_distance[25][0]

    suite.sample(SAMPLE)

    suite.add("02_tiny", "all_zero", dial_text([0] * 9))
    suite.add("02_tiny", "first_dial", dial_text([1, 0, 0, 0, 0, 0, 0, 0, 0]))
    suite.add("02_tiny", "middle_dial", dial_text([0, 0, 0, 0, 1, 0, 0, 0, 0]))

    suite.add("03_boundary", "all_three", dial_text([3] * 9))
    suite.add("03_boundary", "one_three", dial_text([3, 0, 0, 0, 0, 0, 0, 0, 0]))
    suite.add("03_boundary", "all_one_last_zero", dial_text([1] * 8 + [0]))

    suite.add("04_structured", "alternating", dial_text([0, 1, 2, 3, 0, 1, 2, 3, 0]))
    suite.add("04_structured", "all_two", dial_text([2] * 9))
    suite.add("04_structured", "checker", dial_text([0, 2, 0, 2, 0, 2, 0, 2, 0]))
    suite.add("04_structured", "rows", dial_text([3, 3, 3, 2, 2, 2, 1, 1, 1]))

    suite.add("05_adversarial", "farthest", dial_text([(farthest >> (2 * i)) & 3 for i in range(9)]))
    suite.add("05_adversarial", "second_farthest", dial_text([(short_far >> (2 * i)) & 3 for i in range(9)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "wide_spread", dial_text([0, 3, 0, 3, 0, 3, 0, 3, 0]))
    suite.add("09_max_output", "longest_solution",
              dial_text([(next_far >> (2 * i)) & 3 for i in range(9)]))

    suite.add("10_format", "extra_spaces", " 3  3 0 \n2 2 2\n 2 1 2 \n")
    suite.add("10_format", "tabs", "3\t3\t0\n2\t2\t2\n2\t1\t2\n")
    suite.add("10_format", "carriage_returns", "3 3 0\r\n2 2 2\r\n2 1 2\r\n")
    suite.add("10_format", "blank_lines", "\n3 3 0\n\n2 2 2\n\n2 1 2\n\n")

    suite.add("11_state", "neighbors_one", dial_text([0, 3, 0, 3, 0, 3, 0, 3, 1]))
    suite.add("11_state", "neighbors_two", dial_text([0, 3, 0, 3, 0, 3, 0, 3, 2]))
    suite.add("11_state", "neighbors_three", dial_text([0, 3, 0, 3, 0, 3, 0, 3, 3]))

    suite.add("12_numeric", "almost_max", dial_text([3, 3, 3, 3, 3, 3, 3, 3, 2]))
    suite.add("12_numeric", "single_max_rest_zero", dial_text([0, 0, 0, 0, 3, 0, 0, 0, 0]))
    suite.add("12_numeric", "corner_three", dial_text([3, 0, 0, 0, 0, 0, 0, 0, 3]))

    suite.add("13_long_run", "another_far_state",
              dial_text([(another_far >> (2 * i)) & 3 for i in range(9)]))

    suite.add("14_extreme", "all_three_variant", dial_text([3, 3, 3, 3, 3, 3, 3, 3, 1]))

    suite.add("15_envelope", "no_trailing_newline", "3 3 0\n2 2 2\n2 1 2", raw=True)
    suite.add("15_envelope", "leading_zeros", "03 03 00\n02 02 02\n02 01 02\n")
    suite.add("15_envelope", "one_per_line", "3\n3\n0\n2\n2\n2\n2\n1\n2\n")
    suite.add("15_envelope", "crlf_tabs", "3\t3\t0\r\n2\t2\t2\r\n2\t1\t2\r\n")
    suite.add("15_envelope", "long_zero_token", "0000000003 3 0\n2 2 2\n2 1 2\n")

    suite.skip("16_recursion",
               "the solution enumerates combinations iteratively; there is no recursion")
    suite.skip("17_memory",
               "nine dials and a nine-move table need a few dozen bytes; no large allocation exists")
    suite.skip("18_precision",
               "all arithmetic is exact modulo 4 on small integers; there is no floating point")
    suite.skip("19_collision",
               "the solution uses fixed arrays and direct indexing; no hash container exists")
    suite.skip("20_heuristic_trap",
               "the solution tries every combination exactly, so no greedy choice can be trapped")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
