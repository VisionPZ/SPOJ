#!/usr/bin/env python3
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

INFINITY = 1 << 29
DIR_CODES = {"R": 0, "L": 1, "D": 2, "U": 3}


def oracle(text):
    tokens = text.split()
    row_count = int(tokens[0])
    column_count = int(tokens[1])
    grid = tokens[2:2 + row_count]
    program_count = int(tokens[2 + row_count])
    cursor = 3 + row_count
    cell_count = row_count * column_count
    owner = bytearray(cell_count)
    start_index = -1
    for row in range(row_count):
        line = grid[row]
        base = row * column_count
        for column in range(column_count):
            character = line[column]
            if character == '#':
                owner[base + column] = 1
            elif character == 'S':
                owner[base + column] = 2
                start_index = base + column
    if start_index < 0:
        return "0\n"
    program_flags = bytearray(cell_count)
    nikolaj_current = []
    for _ in range(program_count):
        start_row = int(tokens[cursor]) - 1
        start_column = int(tokens[cursor + 1]) - 1
        direction = tokens[cursor + 2]
        cursor += 3
        if not (0 <= start_row < row_count and 0 <= start_column < column_count):
            continue
        flat = start_row * column_count + start_column
        if owner[flat] != 0:
            continue
        code = DIR_CODES[direction]
        bit = 1 << code
        if (program_flags[flat] & bit) == 0:
            program_flags[flat] |= bit
            nikolaj_current.append((flat << 2) | code)
    visited_dir = bytearray(cell_count)
    petar_queue = [start_index]
    head = 0
    while head < len(petar_queue):
        nikolaj_next = []
        for encoded in nikolaj_current:
            cell = encoded >> 2
            code = encoded & 3
            if owner[cell] == 1 or owner[cell] == 2:
                continue
            bit = 1 << code
            if visited_dir[cell] & bit:
                continue
            visited_dir[cell] |= bit
            owner[cell] = 3
            if code == 0:
                if (cell % column_count) + 1 < column_count:
                    nikolaj_next.append(((cell + 1) << 2) | 0)
            elif code == 1:
                if (cell % column_count) > 0:
                    nikolaj_next.append(((cell - 1) << 2) | 1)
            elif code == 2:
                if cell + column_count < cell_count:
                    nikolaj_next.append(((cell + column_count) << 2) | 2)
            else:
                if cell >= column_count:
                    nikolaj_next.append(((cell - column_count) << 2) | 3)
        nikolaj_current = nikolaj_next
        layer_end = len(petar_queue)
        while head < layer_end:
            current = petar_queue[head]
            head += 1
            row = current // column_count
            column = current - row * column_count
            if row > 0:
                neighbor = current - column_count
                if owner[neighbor] == 0:
                    owner[neighbor] = 2
                    petar_queue.append(neighbor)
            if row + 1 < row_count:
                neighbor = current + column_count
                if owner[neighbor] == 0:
                    owner[neighbor] = 2
                    petar_queue.append(neighbor)
            if column > 0:
                neighbor = current - 1
                if owner[neighbor] == 0:
                    owner[neighbor] = 2
                    petar_queue.append(neighbor)
            if column + 1 < column_count:
                neighbor = current + 1
                if owner[neighbor] == 0:
                    owner[neighbor] = 2
                    petar_queue.append(neighbor)
    return f"{len(petar_queue)}\n"


SAMPLE = """6 5
#.S.#
.....
.....
...##
##...
...##
2
2 1 R
3 5 L
"""
SAMPLE_OUT = """18
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1 1\nS\n0\n") == "1\n"
assert oracle("1 3\nS#.\n0\n") == "1\n"
assert oracle("2 2\nS.\n..\n0\n") == "4\n"
assert oracle("2 2\nS.\n..\n1\n2 1 R\n") == "2\n"
assert oracle("2 2\nS.\n..\n1\n1 2 D\n") == "2\n"
assert oracle("4 5\n##S.#\n.....\n##.#.\n##...\n2\n2 1 R\n1 4 D\n") == "8\n"


def case_text(grid, programs):
    rows = len(grid)
    columns = len(grid[0])
    lines = [f"{rows} {columns}"]
    lines.extend(grid)
    lines.append(str(len(programs)))
    lines.extend(f"{row + 1} {column + 1} {direction}"
                 for row, column, direction in programs)
    return "\n".join(lines) + "\n"


def free_cells(grid):
    rows = len(grid)
    columns = len(grid[0])
    return [(row, column) for row in range(rows) for column in range(columns)
            if grid[row][column] == '.']


suite = Suite("SEGFAULT", oracle, ROOT, level=2,
              max_input_bytes=6500000, max_output_bytes=8)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text(["S"], []),
    case_text(["S."], []),
    case_text(["S#"], []),
    case_text([".S"], []),
    case_text(["S.", ".."], []),
    case_text(["S.", ".."], [(1, 1, "R")]),
    case_text(["S.", ".."], [(0, 1, "D")]),
    case_text(["S#", ".."], [(1, 1, "U")]),
    case_text(["S..", "###"], []),
    case_text(["S..", "###"], [(0, 2, "L")]),
])

suite.add_many("03_boundary", [
    case_text(["S" + "." * 999], []),
    case_text(["S" + "." * 999], [(0, 999, "L")]),
    case_text(["." * 999 + "S"], [(0, 0, "R")]),
    case_text(["S"] + ["."] * 999, []),
    case_text(["S"] + ["."] * 999, [(999, 0, "U")]),
    case_text(["."] * 999 + ["S"], [(0, 0, "D")]),
    case_text([("." * 999) for _ in range(999)] + ["S" + "." * 999],
              [(0, 0, "R"), (0, 998, "L"), (998, 0, "D")]),
    case_text(["S" + "#" * 998 + "."], [(0, 999, "L")]),
    case_text(["S" + "." * 998 + "#"], [(0, 999, "L")]),
])

suite.add_many("04_structured", [
    case_text(["S" + "." * 19] * 20, []),
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(19, 0, "R"), (19, 19, "L"), (0, 19, "D"), (19, 19, "U")]),
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(row, 0, "R") for row in range(1, 20)]),
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(row, 19, "L") for row in range(1, 20)]),
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(0, column, "D") for column in range(1, 20)]),
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(19, column, "U") for column in range(1, 20)]),
    case_text(["S" + ".#" * 9 + "."] + ["." * 20] * 19, []),
    case_text(["S" + "." * 19] + ["#" * 20] * 18 + ["." * 20], []),
])

suite.add_many("05_adversarial", [
    case_text(["S" + "." * 29] + ["." * 30] * 29,
              [(0, column, "L") for column in range(1, 30)]),
    case_text(["S" + "." * 29] + ["." * 30] * 29,
              [(0, column, "R") for column in range(1, 30)]),
    case_text(["S" + "." * 29] + ["." * 30] * 29,
              [(row, 0, "R") for row in range(30)] + [(0, column, "D") for column in range(30)]),
    case_text(["S" + "." * 29] + ["." * 30] * 29,
              [(0, 1, "L"), (0, 2, "L"), (1, 0, "U"), (2, 0, "U")]),
    case_text(["S" + "." * 29] + ["." * 30] * 29,
              [(29, 29, "L"), (29, 0, "R"), (0, 29, "D"), (29, 29, "U")]),
    case_text(["S" + "." * 29] + ["." * 30] * 29,
              [(row, column, "R") for row in range(0, 30, 3) for column in range(0, 30, 5)]),
])


def random_grid(rng, rows, columns, wall_chance=0.2):
    grid = [["." if rng.random() >= wall_chance else "#" for _ in range(columns)]
            for _ in range(rows)]
    start_row = rng.randrange(rows)
    start_column = rng.randrange(columns)
    grid[start_row][start_column] = "S"
    return ["".join(row) for row in grid]


def random_block(rng, per_seed):
    rows = rng.randint(2, 14)
    columns = rng.randint(2, 14)
    grid = random_grid(rng, rows, columns, rng.choice([0.0, 0.1, 0.3, 0.5]))
    candidates = free_cells(grid)
    programs = []
    for _ in range(per_seed):
        row, column = rng.choice(candidates)
        programs.append((row, column, rng.choice("RLUD")))
    return case_text(grid, programs)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    rows, columns = 3, 2
    cells = [(row, column) for row in range(rows) for column in range(columns)]
    for start in cells:
        grid = [["." for _ in range(columns)] for _ in range(rows)]
        grid[start[0]][start[1]] = "S"
        grid_text = ["".join(row) for row in grid]
        yield f"r{rows}c{columns}s{start[0]}{start[1]}", case_text(grid_text, [])
    grid = [["." for _ in range(columns)] for _ in range(rows)]
    grid[0][0] = "S"
    grid_text = ["".join(row) for row in grid]
    for cell in cells:
        if cell == (0, 0):
            continue
        for direction in "RLUD":
            label = f"r{rows}c{columns}s00p{cell[0]}{cell[1]}{direction}"
            yield label, case_text(grid_text, [(cell[0], cell[1], direction)])


suite.exhaustive_cases(exhaustive_cases)

wall_grid = []
for row in range(1000):
    line = []
    for column in range(1000):
        line.append("#" if column % 3 == 2 else ".")
    wall_grid.append("".join(line))
wall_grid[0] = "S" + wall_grid[0][1:]
max_programs = []
for index in range(500000):
    row = 1 + index % 999
    column = 999 - (index // 999) % 999
    if wall_grid[row][column] == "#":
        column -= 1
    direction = "R" if index % 2 == 0 else "L"
    max_programs.append((row, column, direction))
suite.add("08_max_input", "five_hundred_thousand_programs",
          case_text(wall_grid, max_programs))

clear_grid = ["S" + "." * 999] + ["." * 1000 for _ in range(999)]
suite.add("09_max_output", "full_grid_capture", case_text(clear_grid, []))

suite.add_many("10_format", [
    "2 2\r\nS.\r\n..\r\n0\r\n",
    "  2   2 \n S. \n .. \n 0 \n",
    "2\t2\nS.\n..\n0\n",
    "\n2 2\n\nS.\n..\n\n0\n\n",
    "2 2\n..\nS.\n1\n2 1 U\n",
])

suite.add_many("11_state", [
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(0, column, "L") for column in range(1, 20)] +
              [(19, column, "R") for column in range(19)]),
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(row, 0, "R") for row in range(20)] +
              [(row, 19, "L") for row in range(20)]),
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(0, 1, "L"), (0, 1, "R"), (0, 1, "D"), (0, 1, "U")]),
    case_text(["S" + "." * 19] + ["." * 20] * 19,
              [(row, column, "R") for row in range(0, 20, 2) for column in range(0, 20, 3)]),
])

suite.add_many("12_numeric", [
    case_text(["S" + "." * 998 + "#"], []),
    case_text(["S" + "#" * 999], []),
    case_text(["#" * 999 + "S"], []),
    case_text(["S"] + ["." * 999] * 999, [(999, 999, "U"), (0, 999, "D"), (999, 0, "R")]),
    case_text(clear_grid, [(0, 999, "D")] * 1000),
])

long_grid = [("." * 1000) for _ in range(1000)]
long_grid[0] = "S" + "." * 999
long_programs = [(row, 0 if column % 2 == 0 else 999, "R" if column % 2 == 0 else "L")
                 for row, column in [(row, column) for row in range(1, 1000) for column in range(500)]]
suite.add("13_long_run", "long_rays_ten_thousand_programs",
          case_text(long_grid, long_programs[:10000]))

extreme_grid = []
for row in range(1000):
    if row % 2 == 1:
        extreme_grid.append("#" * 1000)
    else:
        extreme_grid.append("." * 1000)
extreme_grid[0] = "S" + extreme_grid[0][1:]
extreme_programs = []
for index in range(500000):
    row = 2 * (index % 500)
    column = index % 1000
    direction = "U" if index % 3 else "D"
    extreme_programs.append((row, column, direction))
suite.add("14_extreme", "max_grid_max_programs",
          case_text(extreme_grid, extreme_programs))

suite.add("15_envelope", "no_final_newline",
          "2 2\nS.\n..\n1\n1 2 D", raw=True)
suite.add("15_envelope", "tabs", "2\t2\nS.\n..\n1\n1\t2\tD\n", raw=True)
suite.add("15_envelope", "crlf", "2 2\r\nS.\r\n..\r\n1\r\n1 2 D\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "002 002\nS.\n..\n001\n001 002 D\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n2 2\n\nS.\n..\n\n1\n\n1 2 D\n\n", raw=True)

suite.add("17_memory", "max_grid_programs",
          case_text(wall_grid, max_programs[:200000]))
suite.skip("16_recursion", "The capture process is a breadth-first wave; the statement defines no recursive structure or call depth.")
suite.skip("18_precision", "Cells, coordinates and answers are integers; the statement has no floating-point quantity.")
suite.skip("19_collision", "The grid and program list are fixed input; there is no hash container or adversary-chosen key family.")
suite.add("20_heuristic_trap", "long_detour_beats_blocked_shortcut",
          case_text(["S#.",
                     "##.",
                     "..."], [(0, 2, "D")]))
suite.add("20_heuristic_trap", "tie_loses_first_cell",
          case_text(["S..",
                     "..."], [(0, 1, "D"), (0, 2, "D")]))
suite.add("20_heuristic_trap", "petar_blocks_ray_then_detours",
          case_text(["##S.#",
                     ".....",
                     "##.#.",
                     "##..."], [(1, 0, "R"), (0, 3, "D")]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
