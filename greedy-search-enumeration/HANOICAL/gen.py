#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_DISCS = 30
CASE_COUNT = 100


def moves_to_peg(pegs, count, target):
    total_moves = 0
    wanted_peg = target
    for disc in range(count, 0, -1):
        if pegs[disc] != wanted_peg:
            total_moves += 1 << (disc - 1)
            wanted_peg = 6 - pegs[disc] - wanted_peg
    return total_moves


def distance_formula(start, final, count):
    if count == 0:
        return 0
    if start[count] == final[count]:
        return distance_formula(start, final, count - 1)
    source_peg = start[count]
    target_peg = final[count]
    spare_peg = 6 - source_peg - target_peg
    direct = moves_to_peg(start, count - 1, spare_peg) + 1 + \
        moves_to_peg(final, count - 1, spare_peg)
    via_spare = moves_to_peg(start, count - 1, target_peg) + (1 << (count - 1)) + 1 + \
        moves_to_peg(final, count - 1, source_peg)
    return min(direct, via_spare)


@lru_cache(maxsize=None)
def bfs_table(disc_count):
    states = list(itertools.product((1, 2, 3), repeat=disc_count))
    index = {state: position for position, state in enumerate(states)}
    table = []
    for source in states:
        distances = [-1] * len(states)
        distances[index[source]] = 0
        queue = deque([source])
        while queue:
            state = queue.popleft()
            pegs = [[], [], []]
            for disc_index, peg in enumerate(state):
                pegs[peg - 1].append(disc_index + 1)
            for peg in pegs:
                peg.reverse()
            for from_peg in range(3):
                if not pegs[from_peg]:
                    continue
                disc = pegs[from_peg][-1]
                for to_peg in range(3):
                    if to_peg == from_peg:
                        continue
                    if pegs[to_peg] and pegs[to_peg][-1] < disc:
                        continue
                    successor = list(state)
                    successor[disc - 1] = to_peg + 1
                    successor = tuple(successor)
                    if distances[index[successor]] < 0:
                        distances[index[successor]] = distances[index[state]] + 1
                        queue.append(successor)
        table.append(distances)
    return states, index, table


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    answers = []
    while cursor < len(tokens):
        disc_count = tokens[cursor]
        cursor += 1
        if disc_count == 0:
            break
        start = [0] + tokens[cursor:cursor + disc_count]
        cursor += disc_count
        final = [0] + tokens[cursor:cursor + disc_count]
        cursor += disc_count
        answers.append(str(distance_formula(start, final, disc_count)))
    return "".join(answer + "\n" for answer in answers)


SAMPLE = """4
1 1 1 1
2 2 2 2
3
1 3 3
2 1 1
5
1 3 2 2 2
2 3 2 1 2
0
"""
SAMPLE_OUT = """15
6
14
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1\n1\n0\n") == "0\n"
assert oracle("1\n1\n2\n0\n") == "1\n"
assert oracle("2\n1 1\n3 3\n0\n") == "3\n"
assert oracle("3\n1 2 3\n3 2 1\n0\n") == "3\n"
assert oracle(f"30\n{' '.join(['1'] * 30)}\n{' '.join(['2'] * 30)}\n0\n") == "1073741823\n"

for small_count in range(1, 5):
    states, index, table = bfs_table(small_count)
    for source in states:
        for target in states:
            start = [0] + list(source)
            final = [0] + list(target)
            assert distance_formula(start, final, small_count) == \
                table[index[source]][index[target]], (small_count, source, target)


def case(start, final):
    return f"{len(start)}\n" + " ".join(map(str, start)) + "\n" + \
        " ".join(map(str, final)) + "\n"


def block(cases):
    return "".join(cases) + "0\n"


def random_block(rng, case_limit):
    cases = []
    for _ in range(case_limit):
        disc_count = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30])
        start = [rng.randint(1, 3) for _ in range(disc_count)]
        if rng.random() < 0.5:
            final = [rng.randint(1, 3) for _ in range(disc_count)]
        else:
            final = list(start)
            for _ in range(rng.randint(1, 4)):
                final[rng.randrange(disc_count)] = rng.randint(1, 3)
        cases.append(case(start, final))
    return block(cases)


def exhaustive_blocks():
    pairs = []
    for start in itertools.product((1, 2, 3), repeat=2):
        for final in itertools.product((1, 2, 3), repeat=2):
            pairs.append(case(start, final))
    yield "n2_pairs", block(pairs)
    singles = [case(start, (1,) * 3) for start in itertools.product((1, 2, 3), repeat=3)]
    yield "n3_to_ones", block(singles)
    finishes = [case((1,) * 3, final) for final in itertools.product((1, 2, 3), repeat=3)]
    yield "n3_from_ones", block(finishes)


def find_heuristic_trap():
    for disc_count in range(3, 8):
        states = list(itertools.product((1, 2, 3), repeat=disc_count))
        for start in states:
            for target in states:
                if start[-1] == target[-1]:
                    continue
                start_list = [0] + list(start)
                final_list = [0] + list(target)
                source_peg = start_list[disc_count]
                target_peg = final_list[disc_count]
                spare_peg = 6 - source_peg - target_peg
                direct = moves_to_peg(start_list, disc_count - 1, spare_peg) + 1 + \
                    moves_to_peg(final_list, disc_count - 1, spare_peg)
                via_spare = moves_to_peg(start_list, disc_count - 1, target_peg) + \
                    (1 << (disc_count - 1)) + 1 + \
                    moves_to_peg(final_list, disc_count - 1, source_peg)
                if direct > via_spare:
                    return case(start, target)
    return case((1, 1, 1), (2, 3, 2))


TRAP_CASE = find_heuristic_trap()

suite = Suite("HANOICAL", oracle, ROOT, level=2,
              max_input_bytes=13000, max_output_bytes=1200)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([case((1,), (1,))]),
    block([case((1,), (2,))]),
    block([case((1,), (3,))]),
    block([case((2, 1), (1, 2))]),
    block([case((1, 2), (2, 1))]),
    block([case((3, 3), (1, 1))]),
    block([case((1, 2, 3), (3, 2, 1))]),
    block([case((2, 2, 1), (1, 1, 2))]),
])
suite.add_many("03_boundary", [
    block([case((1,) * MAX_DISCS, (2,) * MAX_DISCS)]),
    block([case((1,) * MAX_DISCS, (3,) * MAX_DISCS)]),
    block([case((3,) * MAX_DISCS, (1,) * MAX_DISCS)]),
    block([case((2,) * MAX_DISCS, (1,) * MAX_DISCS)]),
    block([case((1,) * MAX_DISCS, (1,) * (MAX_DISCS - 1) + (2,))]),
    block([case((1,) * (MAX_DISCS - 1) + (2,), (1,) * MAX_DISCS)]),
    block([case((1,), (2,)), case((2,), (2,))]),
])
suite.add_many("04_structured", [
    block([case(list(range(1, 31)), list(range(30, 0, -1)))]),
    block([case([1, 2, 3] * 10, [3, 2, 1] * 10)]),
    block([case([1] * 30, [1, 2] * 15)]),
    block([case([1, 2] * 15, [2, 1] * 15)]),
    block([case([3] * 30, [3] * 29 + [1])]),
    block([case([1, 3] * 15, [3, 1] * 15)]),
    block([case([2] * 30, [2] * 29 + [3])]),
])
suite.add_many("05_adversarial", [
    block([case([1] * index + [2] + [1] * (29 - index), [1] * MAX_DISCS)
           for index in range(MAX_DISCS)]),
    block([case([1] * MAX_DISCS, [1] * index + [2] + [1] * (29 - index))
           for index in range(MAX_DISCS)]),
    block([case([1] * MAX_DISCS, [3] * MAX_DISCS),
           case([3] * MAX_DISCS, [1] * MAX_DISCS),
           case([2] * MAX_DISCS, [3] * MAX_DISCS)]),
])
suite.random_cases(random_block, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", block(
    [case([rng_value for rng_value in random.Random(seed).choices((1, 2, 3), k=MAX_DISCS)],
          [rng_value for rng_value in random.Random(seed + 500).choices((1, 2, 3), k=MAX_DISCS)])
     for seed in range(CASE_COUNT)]))
suite.add("09_max_output", "full", block(
    [case((1,) * MAX_DISCS, (2,) * MAX_DISCS) for _ in range(CASE_COUNT)]))
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n4\n\n1 1 1 1\n\n2 2 2 2\n\n0\n",
    "4\n 1  1  1  1 \n 2  2  2  2 \n0\n",
    "4\n0001 0002 0003 0001\n0003 0002 0001 0003\n0\n",
    "1\n1\n2",
])
suite.add_many("11_state", [
    block([case((1, 2, 3, 1, 2, 3), (3, 2, 1, 3, 2, 1))] * 20),
    block([case((1, 2, 1, 2), (2, 1, 2, 1)), case((2, 1, 2, 1), (1, 2, 1, 2))] * 20),
    block([case((1,), (3,)), case((3,), (1,))] * 30),
])
suite.add_many("12_numeric", [
    block([case((1,) * MAX_DISCS, (2,) * MAX_DISCS),
           case((1,) * MAX_DISCS, (3,) * MAX_DISCS),
           case((2,) * MAX_DISCS, (3,) * MAX_DISCS)]),
    block([case((1,) * 29 + (2,), (2,) * 29 + (3,))]),
    block([case([1, 2] * 15, [3, 2] * 15)]),
    block([case((3,) * 30, (2,) * 29 + (1,))]),
])
suite.add("13_long_run", "many_cases", block(
    [case([rng_value for rng_value in random.Random(seed + 700).choices((1, 2, 3), k=MAX_DISCS)],
          [rng_value for rng_value in random.Random(seed + 800).choices((1, 2, 3), k=MAX_DISCS)])
     for seed in range(CASE_COUNT)]))
suite.add("14_extreme", "combined", block(
    [case((1,) * MAX_DISCS, (2,) * MAX_DISCS),
     case((1,) * MAX_DISCS, (3,) * MAX_DISCS),
     case((3,) * MAX_DISCS, (1,) * MAX_DISCS)] * 34))
suite.add("15_envelope", "no_newline",
          "1\n1\n2", raw=True)
suite.add("15_envelope", "tabs",
          "3\n1\t1\t1\n2\t2\t2\n0\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "3\n0001 0002 0003\n0003 0002 0001\n0\n", raw=True)
suite.add("15_envelope", "crlf_no_final",
          "1\r\n0001\r\n0002", raw=True)
suite.add("16_recursion", "deepest_recursion", block(
    [case((1,) * MAX_DISCS, (2,) * MAX_DISCS),
     case((1,) * MAX_DISCS, (3,) * MAX_DISCS)]))
suite.add("17_memory", "max_cases", block(
    [case([1, 2, 3] * 10, [3, 2, 1] * 10) for _ in range(CASE_COUNT)]))
suite.skip("18_precision", "Every move count is an exact integer; the statement has no fractional values or rounding.")
suite.skip("19_collision", "The solution stores disc pegs in plain arrays indexed by disc number, with no hash container or keys.")
suite.add("20_heuristic_trap", "direct_move_is_worse", block([TRAP_CASE]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
