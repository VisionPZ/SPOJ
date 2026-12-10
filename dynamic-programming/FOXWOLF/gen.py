#!/usr/bin/env python3
import heapq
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

MAX_SIDE = 20


def parse(text):
    lines = text.strip().split('\n')
    row_count, column_count, chat_time, burr_time = map(int, lines[0].split())
    grid = [line.strip() for line in lines[1:1 + row_count]]
    return row_count, column_count, chat_time, burr_time, grid


def oracle(text):
    row_count, column_count, chat_time, burr_time, grid = parse(text)
    cells = row_count * column_count
    fox_start = wolf_start = fox_home = wolf_home = -1
    for cell in range(cells):
        mark = grid[cell // column_count][cell % column_count]
        if mark == 'f':
            fox_start = cell
        elif mark == 'w':
            wolf_start = cell
        elif mark == 'F':
            fox_home = cell
        elif mark == 'W':
            wolf_home = cell
    if -1 in (fox_start, wolf_start, fox_home, wolf_home):
        return '-1\n'

    def moves(cell, kind):
        result = [cell]
        row, col = divmod(cell, column_count)
        for delta_row, delta_col in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            next_row, next_col = row + delta_row, col + delta_col
            if not (0 <= next_row < row_count and 0 <= next_col < column_count):
                continue
            nxt = next_row * column_count + next_col
            mark = grid[next_row][next_col]
            if mark == 'T':
                continue
            if kind == 0 and mark == 'W':
                continue
            if kind == 1 and mark == 'F':
                continue
            result.append(nxt)
        return result

    fox_moves = [moves(cell, 0) for cell in range(cells)]
    wolf_moves = [moves(cell, 1) for cell in range(cells)]

    def penalty(cell, nxt):
        source = grid[cell // column_count][cell % column_count]
        target = grid[nxt // column_count][nxt % column_count]
        return burr_time if source == 'B' and target not in 'BT' else 0

    def successors(state):
        chatted = state[4]
        fox_cell, wolf_cell, fox_busy, wolf_busy = state[:4]
        result = []
        if fox_busy and wolf_busy:
            result.append((fox_cell, wolf_cell, fox_busy - 1, wolf_busy - 1, chatted))
        elif fox_busy:
            for nxt in wolf_moves[wolf_cell]:
                cost = penalty(wolf_cell, nxt)
                meet = nxt == fox_cell
                if meet and not chatted:
                    result.append((fox_cell, nxt, max(fox_busy - 1, chat_time),
                                   max(cost, chat_time), 1))
                else:
                    result.append((fox_cell, nxt, fox_busy - 1, cost, chatted))
        elif wolf_busy:
            for nxt in fox_moves[fox_cell]:
                cost = penalty(fox_cell, nxt)
                meet = nxt == wolf_cell
                if meet and not chatted:
                    result.append((nxt, wolf_cell, max(cost, chat_time),
                                   max(wolf_busy - 1, chat_time), 1))
                else:
                    result.append((nxt, wolf_cell, cost, wolf_busy - 1, chatted))
        else:
            for fox_next in fox_moves[fox_cell]:
                fox_cost = penalty(fox_cell, fox_next)
                for wolf_next in wolf_moves[wolf_cell]:
                    wolf_cost = penalty(wolf_cell, wolf_next)
                    meet = fox_next == wolf_next or \
                        (fox_next == wolf_cell and wolf_next == fox_cell)
                    if meet and not chatted:
                        delay = max(fox_cost, wolf_cost, chat_time)
                        result.append((fox_next, wolf_next, delay, delay, 1))
                    else:
                        result.append((fox_next, wolf_next, fox_cost, wolf_cost, chatted))
        return result

    start = (fox_start, wolf_start, 0, 0, 0)
    memo = {}

    def possible(state, remaining):
        if state[0] == fox_home and state[1] == wolf_home:
            return True
        if remaining == 0:
            return False
        key = (state, remaining)
        if key in memo:
            return memo[key]
        for nxt in successors(state):
            if possible(nxt, remaining - 1):
                memo[key] = True
                return True
        memo[key] = False
        return False

    upper = 5 * (row_count + column_count) + 4 * (chat_time + burr_time) + 20
    if not possible(start, upper):
        return '-1\n'
    low, high = 0, upper
    while low < high:
        middle = (low + high) // 2
        if possible(start, middle):
            high = middle
        else:
            low = middle + 1
    return str(low) + '\n'


SAMPLE = """5 6 5 1
......
BWTTTB
B.TB..
BBT..T
.FTfw.
"""
SAMPLE_OUT = """17
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3 3 1 10\nf.w\nTBT\nW.F\n") == "15\n"
assert oracle("1 6 9 5\nWfB.wF\n") == "18\n"
assert oracle("1 6 5 1\nWf..wF\n") == "9\n"
assert oracle("2 2 1 1\nfF\nwW\n") == "1\n"


def make_input(row_count, column_count, chat_time, burr_time, rows):
    return f"{row_count} {column_count} {chat_time} {burr_time}\n" + \
        "\n".join(rows) + "\n"


def snake_board(burr_time, chat_time, width=20):
    rows = width
    columns = width
    grid = [['T'] * columns for _ in range(rows)]
    path = []
    for row in range(0, rows, 2):
        order = list(range(columns)) if (row // 2) % 2 == 0 else \
            list(range(columns - 1, -1, -1))
        path.extend((row, column) for column in order)
        if row + 2 < rows:
            path.append((row + 1, order[-1]))
    cells = ['B' if index % 2 == 1 else '.' for index in range(len(path))]
    cells[0] = 'f'
    cells[-1] = 'F'
    for (row, column), mark in zip(path, cells):
        grid[row][column] = mark
    grid[rows - 1][0] = 'w'
    grid[rows - 1][1] = 'W'
    rows_text = [''.join(row) for row in grid]
    total = 0
    for index in range(len(cells) - 1):
        total += 1
        if cells[index] == 'B' and cells[index + 1] not in 'BT':
            total += burr_time
    if cells[-2] == 'B' and cells[-1] == 'F':
        total -= burr_time
    return make_input(rows, columns, chat_time, burr_time, rows_text), total


def random_block(rng, item_count):
    side = rng.choice([3, 3, 4, 4, 5])
    cells = [(row, column) for row in range(side) for column in range(side)]
    marks = list(rng.sample(cells, 4))
    grid = [['.' for _ in range(side)] for _ in range(side)]
    for (row, column), mark in zip(marks, 'fFwW'):
        grid[row][column] = mark
    for row in range(side):
        for column in range(side):
            if grid[row][column] == '.' and rng.random() < 0.25:
                grid[row][column] = rng.choice(['T', 'B'])
    return make_input(side, side, rng.randint(1, 9), rng.randint(1, 9),
                      [''.join(row) for row in grid])


def exhaustive_blocks():
    cells = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for index, order in enumerate(itertools.permutations(cells)):
        grid = [['.' for _ in range(2)] for _ in range(2)]
        for (row, column), mark in zip(order, 'fFwW'):
            grid[row][column] = mark
        rows = [''.join(row) for row in grid]
        yield f"p{index:02d}", make_input(2, 2, 1, 1, rows)
    for index, order in enumerate(itertools.permutations(cells)):
        grid = [['.' for _ in range(2)] for _ in range(2)]
        for (row, column), mark in zip(order, 'fFwW'):
            grid[row][column] = mark
        rows = [''.join(row) for row in grid]
        yield f"q{index:02d}", make_input(2, 2, 9, 5, rows)


suite = Suite("FOXWOLF", oracle, ROOT, level=2,
              max_input_bytes=440, max_output_bytes=5)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    make_input(2, 3, 1, 1, ["f.w", "F.W"]),
    make_input(1, 4, 4, 3, ["fFwW"]),
    make_input(2, 3, 9, 9, ["fw.", "FW."]),
    make_input(2, 2, 9, 9, ["fw", "WF"]),
])
suite.add_many("03_boundary", [
    make_input(1, 20, 9, 9, ["f.....w.....W.....F."]),
    make_input(1, 20, 9, 9, ["w.....f.....W.....F."]),
    make_input(20, 20, 9, 9,
               ["f" + "T" * 18 + "F"] + ["T" * 20 for _ in range(18)] + ["wW" + "T" * 18]),
    make_input(20, 20, 1, 1,
               ["f" + "T" * 18 + "F"] + ["T" * 20 for _ in range(18)] + ["wW" + "T" * 18]),
    make_input(1, 6, 9, 9, ["WfB.wF"]),
    make_input(1, 6, 5, 9, ["WfB.wF"]),
])
suite.add_many("04_structured", [
    make_input(2, 3, 1, 1, ["f..", "wFW"]),
    make_input(3, 3, 2, 2, ["f.w", "...", "W.F"]),
    make_input(3, 3, 2, 2, ["w.f", "...", "F.W"]),
    make_input(4, 4, 1, 1, ["f..w", ".TT.", ".TT.", "F..W"]),
    make_input(5, 5, 9, 1, ["f....", "BBBBB", "....W", "TTTTT", "w...F"]),
    make_input(4, 4, 1, 9, ["fB.B", "....", "B.B.", "w.WF"]),
])
suite.add_many("05_adversarial", [
    make_input(3, 3, 1, 10, ["f.w", "TBT", "W.F"]),
    make_input(1, 8, 9, 9, ["WfB.wB.F"]),
    make_input(1, 8, 1, 9, ["WfB.wB.F"]),
    make_input(7, 7, 9, 9, ["f" + "." * 6] + ["." * 7 for _ in range(5)] + ["w" + "." * 4 + "W" + "F"]),
    make_input(5, 5, 9, 9, ["fB.BF", "B.B.B", ".B.B.", "B.B.B", "wB.BW"]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
snake_08, answer_08 = snake_board(5, 9)
suite.add("08_max_input", "snake_b5", snake_08, expected=str(answer_08) + "\n")
snake_09, answer_09 = snake_board(9, 9)
suite.add("09_max_output", "snake_b9", snake_09, expected=str(answer_09) + "\n")
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "5   6   5   1\n......\nBWTTTB\nB.TB..\nBBT..T\n.FTfw.\n",
    "1 4 9 9\nWfwF\n",
    "1 4 1 1\nfFwW",
])
suite.add_many("11_state", [
    make_input(3, 6, 1, 1, ["fB.B.F", "TTTTTT", "wB.B.W"]),
    make_input(3, 6, 2, 3, ["f.B.BF", "TTTTTT", "wB..BW"]),
    make_input(2, 2, 9, 9, ["fF", "wW"]),
    make_input(3, 3, 2, 10, ["f.w", "T.T", "W.F"]),
])
suite.add_many("12_numeric", [
    make_input(1, 20, 9, 9, ["f" + "B." * 7 + "BwW" + "F."]),
    make_input(1, 20, 1, 9, ["f" + "B." * 7 + "BwW" + "F."]),
    make_input(1, 20, 9, 1, ["f" + "B." * 7 + "BwW" + "F."]),
    make_input(20, 20, 9, 9, ["f" + "T" * 18 + "F"] + ["T" * 20 for _ in range(8)] + ["wW" + "T" * 18] + ["T" * 20 for _ in range(10)]),
])
snake_13, answer_13 = snake_board(3, 7)
suite.add("13_long_run", "snake_b3", snake_13, expected=str(answer_13) + "\n")
snake_14, answer_14 = snake_board(9, 1)
suite.add("14_extreme", "snake_b9_c1", snake_14, expected=str(answer_14) + "\n")
suite.add("15_envelope", "no_newline",
          "1 4 1 1\nfFwW", raw=True)
suite.add("15_envelope", "tabs",
          "1\t4\t1\t1\nfFwW\n", raw=True)
suite.add("15_envelope", "crlf_no_final",
          "1 4 1 1\r\nfFwW", raw=True)
suite.add("15_envelope", "leading_spaces",
          "  1 4 1 1\n  fFwW\n", raw=True)
suite.skip("16_recursion", "The solution runs a breadth-first search over a finite grid; the statement has no recursive structure or deep chain.")
suite.add("17_memory", "max_board", make_input(
    20, 20, 9, 9,
    ["fF" + "T" * 18] + ["T" * 20 for _ in range(18)] + ["wW" + "T" * 18]))
suite.skip("18_precision", "All times are whole minutes and all positions are grid cells; the statement has no fractional values.")
suite.skip("19_collision", "The state space is a dense integer array; the statement defines no hash container or keys.")
suite.add("20_heuristic_trap", "independent_shortest_paths",
          make_input(1, 6, 9, 5, ["WfB.wF"]))

for case in suite.cases:
    grid_text = case["text"].strip().split("\n")[1:]
    joined = "".join(grid_text)
    for row in grid_text:
        assert len(row.strip()) == int(case["text"].split()[1]), (case["name"], row)
    assert joined.count("f") == 1 and joined.count("w") == 1 and \
        joined.count("F") == 1 and joined.count("W") == 1, case["name"]

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
