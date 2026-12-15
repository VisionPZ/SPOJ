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

START = tuple(range(1, 10))
DIALS = ((0, 1, 3, 4), (1, 2, 4, 5), (3, 4, 6, 7), (4, 5, 7, 8))
TERMINATOR = "0000000000"
SAMPLE = "3413569728\n1165432789\n0000000000\n"


def rotated(board, dial, clockwise):
    a, b, c, d = DIALS[dial]
    cells = list(board)
    if clockwise:
        cells[a], cells[b], cells[c], cells[d] = board[c], board[a], board[d], board[b]
    else:
        cells[a], cells[b], cells[c], cells[d] = board[b], board[d], board[a], board[c]
    return tuple(cells)


_DISTANCES = None


def distances():
    global _DISTANCES
    if _DISTANCES is None:
        found = {START: 0}
        pending = deque([START])
        while pending:
            state = pending.popleft()
            for dial in range(4):
                for clockwise in (True, False):
                    nxt = rotated(state, dial, clockwise)
                    if nxt not in found:
                        found[nxt] = found[state] + 1
                        pending.append(nxt)
        _DISTANCES = found
    return _DISTANCES


DIST = distances()
BY_DIST = {}
for _state in sorted(DIST):
    BY_DIST.setdefault(DIST[_state], []).append(_state)


def document(cases):
    text = "".join(f"{limit}" + "".join(map(str, board)) + "\n"
                   for limit, board in cases)
    return text + TERMINATOR + "\n"


def oracle(text):
    digits = [ch for ch in text if not ch.isspace()]
    found = distances()
    lines = []
    position = 0
    number = 0
    while position + 10 <= len(digits):
        chunk = digits[position:position + 10]
        position += 10
        limit = int(chunk[0])
        board = tuple(int(ch) for ch in chunk[1:])
        if limit == 0 and all(value == 0 for value in board):
            break
        number += 1
        answer = -1
        if sorted(board) == list(range(1, 10)):
            distance = found.get(board)
            if distance is not None and distance <= limit:
                answer = distance
        lines.append(f"{number}. {answer}")
    return "\n".join(lines) + ("\n" if lines else "")


assert len(DIST) == 362880
assert max(DIST.values()) == 11
assert DIST[rotated(START, 0, True)] == 1
assert DIST[rotated(rotated(START, 0, True), 0, True)] == 2
assert oracle(SAMPLE) == "1. 2\n2. -1\n"


def fixed_count(board):
    return sum(1 for index in range(9) if board[index] == index + 1)


def greedy_steps(board):
    state = board
    seen = set()
    steps = 0
    while state != START:
        if state in seen or steps > 40:
            return 10 ** 6
        seen.add(state)
        best = None
        best_score = -1
        for dial in range(4):
            for clockwise in (True, False):
                nxt = rotated(state, dial, clockwise)
                score = fixed_count(nxt)
                if score > best_score:
                    best_score = score
                    best = nxt
        state = best
        steps += 1
    return steps


def find_trap():
    generator = random.Random(20261213)
    pool = [state for state in sorted(DIST) if 3 <= DIST[state] <= 9]
    generator.shuffle(pool)
    for state in pool[:20000]:
        optimal = DIST[state]
        if greedy_steps(state) > optimal:
            return state, optimal
    raise AssertionError("no greedy trap found")


TRAP_STATE, TRAP_OPTIMAL = find_trap()

generator = random.Random(20261210)
MAX_QUERIES = []
for _ in range(100000):
    board = list(START)
    generator.shuffle(board)
    MAX_QUERIES.append((generator.randint(0, 9), tuple(board)))
MAX_INPUT = document(MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

FAR = BY_DIST[10] + BY_DIST[11]
MAX_QUERIES_OUT = [(9, FAR[(index * 7919) % len(FAR)]) for index in range(100000)]
MAX_OUTPUT = document(MAX_QUERIES_OUT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert all(line.endswith("-1") for line in MAX_OUTPUT_EXPECTED.splitlines())

suite = Suite("ANARC08A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, START)]),
    document([(9, START)]),
    document([(1, BY_DIST[1][0])]),
    document([(0, BY_DIST[1][0])]),
])
suite.add_many("03_boundary", [
    document([(1, BY_DIST[2][0]), (2, BY_DIST[2][0])]),
    document([(9, BY_DIST[9][0]), (8, BY_DIST[9][0])]),
    document([(9, BY_DIST[10][0])]),
    document([(9, BY_DIST[11][0])]),
    document([(0, START), (0, BY_DIST[1][1])]),
])
suite.add_many("04_structured", [
    document([(9, rotated(rotated(rotated(START, 0, True), 0, True), 0, True))]),
    document([(9, rotated(START, 3, False))]),
    document([(9, rotated(rotated(START, 1, True), 2, False))]),
    document([(9, tuple(reversed(START)))]),
    document([(9, tuple(START[(index * 4) % 9] for index in range(9)))]),
])
suite.add_many("05_adversarial", [
    document([(9, BY_DIST[11][0]), (9, BY_DIST[11][0])]),
    document([(3, BY_DIST[11][1]), (4, BY_DIST[10][1]), (2, BY_DIST[9][1])]),
    document([(1, rotated(rotated(START, 0, True), 0, True)),
              (2, rotated(rotated(START, 0, True), 0, True))]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        board = list(START)
        rng.shuffle(board)
        cases.append((rng.randint(0, 9), tuple(board)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=6)


def exhaustive_blocks():
    cases = []
    for state in BY_DIST[1]:
        cases.append((1, state))
        cases.append((0, state))
    for state in BY_DIST[2]:
        cases.append((2, state))
        cases.append((1, state))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_failures", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3413569728 \n 1165432789 \n 0000000000 \n",
    "3 4 1 3 5 6 9 7 2 8\n1 1 6 5 4 3 2 7 8 9\n0 0 0 0 0 0 0 0 0 0\n",
    "3413569728\r\n1165432789\r\n0000000000\r\n",
    "\n\n3413569728\n\n0000000000\n\n",
])
suite.add_many("11_state", [
    document([(3, BY_DIST[2][1]), (3, BY_DIST[2][1]), (2, BY_DIST[2][1])]),
    document([(9, BY_DIST[2][2]), (1, BY_DIST[2][2]), (5, BY_DIST[2][2])]),
])
suite.add_many("12_numeric", [
    document([(9, BY_DIST[11][2]), (0, START)]),
    document([(0, tuple(range(9, 0, -1)))]),
    document([(9, BY_DIST[9][2])]),
])
suite.add("13_long_run", "five_thousand_repeats",
          document([(2, BY_DIST[2][3])] * 5000))
suite.add("14_extreme", "combined_maxima",
          document([(9, FAR[index % len(FAR)]) for index in range(20000)]))
suite.add("15_envelope", "no_final_newline", "3413569728", raw=True)
suite.add("15_envelope", "tab_separated",
          "3\t4\t1\t3\t5\t6\t9\t7\t2\t8\n1\t1\t6\t5\t4\t3\t2\t7\t8\t9\n0\t0\t0\t0\t0\t0\t0\t0\t0\t0\n")
suite.add("15_envelope", "trailing_spaces", "3413569728 \r\n 1165432789\t\r\n0000000000\r\n")
suite.skip("16_recursion", "breadth-first search is iterative, so recursion depth is a single move")
suite.skip("17_memory", "the board has nine cells, so the table is a fixed 362880 entries")
suite.skip("18_precision", "only small integer move counts are stored, so nothing rounds")
suite.add("19_collision", "single_transpositions",
          document([(9, tuple(START[:first] + (START[second],) + START[first + 1:second]
                               + (START[first],) + START[second + 1:]))
                    for first in range(9) for second in range(first + 1, 9)]))
suite.add("20_heuristic_trap", "fixed_cell_greedy",
          document([(9, TRAP_STATE), (TRAP_OPTIMAL, TRAP_STATE)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
