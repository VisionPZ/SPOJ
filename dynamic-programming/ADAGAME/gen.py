#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "5\n0000 0\n5566 3\n3333 10\n9999 9\n1234 30\n"
SAMPLE_EXPECTED = "Vinit\nAda\nAda\nVinit\nAda\n"

POWERS = (1, 10, 100, 1000)
LIMIT = 10000
MAX_MOVES = 100

_TABLE = None


def table():
    global _TABLE
    if _TABLE is not None:
        return _TABLE
    ada = list(range(LIMIT))
    vinit = list(range(LIMIT))
    rows = [bytearray(LIMIT)]
    for _ in range(MAX_MOVES):
        next_ada = [0] * LIMIT
        next_vinit = [0] * LIMIT
        for number in range(LIMIT):
            highest = -1
            lowest = LIMIT
            for place in POWERS:
                digit = (number // place) % 10
                moved = number + (-9 if digit == 9 else 1) * place
                if vinit[moved] > highest:
                    highest = vinit[moved]
                if ada[moved] < lowest:
                    lowest = ada[moved]
            next_ada[number] = highest
            next_vinit[number] = lowest
        ada, vinit = next_ada, next_vinit
        row = bytearray(LIMIT)
        for number in range(LIMIT):
            if ada[number] > number:
                row[number] = 1
        rows.append(row)
    _TABLE = rows
    return _TABLE


def brute_wins(number, moves):
    @lru_cache(maxsize=None)
    def play(current, left, turn):
        if left == 0:
            return current > number
        outcomes = []
        for place in POWERS:
            digit = (current // place) % 10
            outcomes.append(play(current + (-9 if digit == 9 else 1) * place,
                                 left - 1, 1 - turn))
        return max(outcomes) if turn == 0 else min(outcomes)

    return play(number, moves, 0)


for trial in range(60):
    generator = random.Random(9100 + trial)
    probe_number = generator.randrange(LIMIT)
    probe_moves = generator.randrange(7)
    assert (table()[probe_moves][probe_number] == 1) == brute_wins(probe_number, probe_moves)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    rows = table()
    for _ in range(int(tokens[0])):
        number = int(tokens[position])
        moves = int(tokens[position + 1])
        position += 2
        lines.append("Ada" if rows[moves][number] else "Vinit")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    for number, moves in cases:
        text += f"{number:04d} {moves}\n"
    return text


MAX_INPUT = document([(9999, 100)] * 200)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(9999, 99)] * 200)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADAGAME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(0, 1)]),
    document([(1, 0)]),
    document([(9999, 0)]),
    document([(9999, 1)]),
    document([(0, 100)]),
])
suite.add_many("03_boundary", [
    document([(0, 99)]),
    document([(1, 99)]),
    document([(1, 100)]),
    document([(9998, 1)]),
    document([(9998, 100)]),
    document([(9999, 100)]),
])
suite.add_many("04_structured", [
    document([(1111, 50), (1111, 51)]),
    document([(5555, 50), (5555, 51)]),
    document([(4444, 100)]),
    document([(0, 50), (9, 50), (99, 50), (999, 50)]),
    document([(123, 10), (1234, 10), (2345, 10)]),
    document([(4321, 10), (9876, 10)]),
    document([(9090, 10), (909, 10), (90, 10)]),
    document([(1010, 33), (1212, 33), (1122, 33)]),
])
suite.add_many("05_adversarial", [
    document([(9999, 9)]),
    document([(9090, 1), (9090, 2)]),
    document([(9900, 2), (9990, 2)]),
    document([(5566, 8), (5566, 9)]),
    document([(4567, 10), (4567, 11)]),
    document([(3333, 13), (3333, 14)]),
    document([(5000, 8), (5000, 9)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randrange(LIMIT), rng.randrange(MAX_MOVES + 1)) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    yield "m01", document([(number, moves) for number in range(100) for moves in (0, 1)])
    yield "m23", document([(number, moves) for number in range(100) for moves in (2, 3)])
    wraps = [(a * 1000 + b * 100 + c * 10 + d, moves)
             for a in (0, 9) for b in (0, 9) for c in (0, 9) for d in (0, 9)
             for moves in range(11)]
    for index in range(0, len(wraps), 200):
        yield f"w{index:03d}", document(wraps[index:index + 200])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_load", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_vinit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 0000 0 \n\t5566\t3\n",
    "2\n0000 0\n\n9999 9\n",
    "2\r\n0000 0\r\n5566 3\r\n",
])
suite.add_many("11_state", [
    document([(1234, 7), (1234, 7), (1234, 7)]),
    document([(1234, 7), (4321, 7)]),
    document([(9999, 1), (9999, 1)]),
])
suite.add_many("12_numeric", [
    document([(9999, 100), (0, 100)]),
    document([(9998, 100), (1, 100)]),
])
suite.add("13_long_run", "repeated", document([(1234, 100)] * 200))
suite.add("14_extreme", "combined_maxima",
          document([(0, 100) if index % 2 == 0 else (9999, 100) for index in range(200)]))
suite.add("15_envelope", "no_final_newline", "1\n0123 5", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "1\n\t0010 \t7 \n")
suite.add("15_envelope", "crlf_leading_zeros", "3\r\n0000 0\r\n0001 1\r\n9999 2\r\n")
suite.skip("16_recursion", "no recursive state: four digits and at most one hundred turns")
suite.skip("17_memory", "the working set is a fixed 10000 entry table regardless of input")
suite.skip("18_precision", "only small exact integers are compared, with no rounding at all")
suite.skip("19_collision", "no hashing, maps or keyed containers are used anywhere")
suite.add("20_heuristic_trap", "greedy_parity", document([(9090, 1), (9090, 2), (9999, 9)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
