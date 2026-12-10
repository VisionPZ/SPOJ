#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_win(grid, player):
    for line in [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]:
        if all(grid[i] == player for i in line):
            return True
    return False


def is_valid(grid):
    xc = grid.count('X')
    oc = grid.count('O')
    if xc != oc and xc != oc + 1:
        return False
    xw = check_win(grid, 'X')
    ow = check_win(grid, 'O')
    if xw and ow:
        return False
    if xw and xc != oc + 1:
        return False
    if ow and xc != oc:
        return False
    return True


def oracle(text):
    lines = text.strip().split('\n')
    n = int(lines[0].strip())
    result = []
    idx = 1
    for _ in range(n):
        line1 = lines[idx].strip(); idx += 1
        line2 = lines[idx].strip(); idx += 1
        line3 = lines[idx].strip(); idx += 1
        grid_str = line1 + line2 + line3
        grid = list(grid_str)
        if is_valid(grid):
            result.append("yes")
        else:
            result.append("no")
        if idx < len(lines) and lines[idx].strip() == '':
            idx += 1
    return "\n".join(result) + "\n"


SAMPLE = """2
X.O
OO.
XXX

O.X
XX.
OOO
"""
SAMPLE_OUT = """yes
no
"""
assert oracle(SAMPLE) == SAMPLE_OUT

assert is_valid(list("........."))
assert not is_valid(list("XXXOOO..."))
assert is_valid(list("XX.OO...."))
assert is_valid(list("X...O...."))
assert not is_valid(list("XXXO....."))
assert not is_valid(list("OOO......"))
assert not is_valid(list("XXXOOOXXX"))
assert is_valid(list("XOXOXOXOX"))
assert is_valid(list("XXXO..O.."))
assert is_valid(list("XXOOXOX.O"))


def write(name, grids):
    input_lines = [str(len(grids))]
    for i, g in enumerate(grids):
        if i > 0:
            input_lines.append("")
        input_lines.append(g[0:3])
        input_lines.append(g[3:6])
        input_lines.append(g[6:9])
    input_text = "\n".join(input_lines) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


def build():
    edge_grids = []
    edge_grids.append(".........")
    edge_grids.append("X........")
    edge_grids.append("X..O.....")
    edge_grids.append("X..X..O..")
    edge_grids.append("XXXO..O..")
    edge_grids.append("XXOOXOX.O")
    edge_grids.append("XOXOXOXOX")
    edge_grids.append("XXXOOOXXX")
    edge_grids.append("XXXO.....")
    edge_grids.append("XXXOOO.O.")
    edge_grids.append("X..X..O..")
    edge_grids.append(".X..X.O.X")
    edge_grids.append("OOO......")
    write("2_edges", edge_grids)

    wide_grids = []
    for row_start in [0, 3, 6]:
        grid = ['.'] * 9
        grid[row_start] = 'X'
        grid[row_start+1] = 'X'
        grid[row_start+2] = 'X'
        empty = [i for i in range(9) if grid[i] == '.']
        grid[empty[0]] = 'O'
        grid[empty[1]] = 'O'
        wide_grids.append("".join(grid))
    for col in [0, 1, 2]:
        grid = ['.'] * 9
        grid[col] = 'X'
        grid[col+3] = 'X'
        grid[col+6] = 'X'
        empty = [i for i in range(9) if grid[i] == '.']
        grid[empty[0]] = 'O'
        grid[empty[1]] = 'O'
        wide_grids.append("".join(grid))
    grid = ['.'] * 9
    grid[0] = 'X'; grid[4] = 'X'; grid[8] = 'X'
    empty = [i for i in range(9) if grid[i] == '.']
    grid[empty[0]] = 'O'; grid[empty[1]] = 'O'
    wide_grids.append("".join(grid))
    grid = ['.'] * 9
    grid[2] = 'X'; grid[4] = 'X'; grid[6] = 'X'
    empty = [i for i in range(9) if grid[i] == '.']
    grid[empty[0]] = 'O'; grid[empty[1]] = 'O'
    wide_grids.append("".join(grid))
    write("3_wide", wide_grids)

    rng = random.Random(20261202)
    random_grids = []
    for _ in range(200):
        xc = 0
        oc = 0
        grid = ['.'] * 9
        turn = 0
        positions = list(range(9))
        rng.shuffle(positions)
        for pos in positions:
            if turn % 2 == 0:
                if xc < 5:
                    grid[pos] = 'X'
                    xc += 1
            else:
                if oc < 4:
                    grid[pos] = 'O'
                    oc += 1
            if check_win(grid, 'X') or check_win(grid, 'O'):
                break
            turn += 1
        random_grids.append("".join(grid))
    for _ in range(50):
        xc = rng.randint(0, 5)
        oc = rng.randint(0, 4)
        grid = ['X'] * xc + ['O'] * oc + ['.'] * (9 - xc - oc)
        rng.shuffle(grid)
        random_grids.append("".join(grid))
    write("4_random", random_grids)

    io_grids = []
    for _ in range(500):
        xc = 0
        oc = 0
        grid = ['.'] * 9
        turn = 0
        positions = list(range(9))
        rng.shuffle(positions)
        for pos in positions:
            if turn % 2 == 0:
                if xc < 5:
                    grid[pos] = 'X'
                    xc += 1
            else:
                if oc < 4:
                    grid[pos] = 'O'
                    oc += 1
            if check_win(grid, 'X') or check_win(grid, 'O'):
                break
            turn += 1
        io_grids.append("".join(grid))
    write("5_io", io_grids)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", ["X.OOO.XXX", "O.XXX.OOO"])
build()