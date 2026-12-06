#!/usr/bin/env python3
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

SAMPLE = """4
3
...
.X.
...
3
X..
...
X..
6
......
......
......
......
......
......
5
.....
....X
.X...
.....
...XX
"""
SAMPLE_OUT = """5
8
441
23
"""


def brute_case(grid):
    size = len(grid)
    total = 0
    for top in range(size):
        for bottom in range(top, size):
            for left in range(size):
                for right in range(left, size):
                    valid = True
                    for row in range(max(0, top - 1), min(size, bottom + 2)):
                        for col in range(max(0, left - 1), min(size, right + 2)):
                            if grid[row][col] != 'X':
                                continue
                            inside = top <= row <= bottom and left <= col <= right
                            strict = top < row < bottom and left < col < right
                            side = ((row in (top - 1, bottom + 1) and left <= col <= right)
                                    or (col in (left - 1, right + 1)
                                        and top <= row <= bottom))
                            if side or (inside and not strict):
                                valid = False
                    if valid:
                        total += 1
    return total


def fast_case(grid):
    size = len(grid)
    full = (1 << size) - 1
    land = []
    for row in grid:
        mask = 0
        for column, cell in enumerate(row):
            if cell == '.':
                mask |= 1 << column
        land.append(mask)
    horizontal = []
    for line in range(size + 1):
        above = land[line - 1] if line > 0 else full
        below = land[line] if line < size else full
        horizontal.append(above & below)
    vertical = []
    for row in range(size):
        row_land = land[row]
        mask = 0
        for line in range(size + 1):
            left = (row_land >> (line - 1)) & 1 if line > 0 else 1
            right = (row_land >> line) & 1 if line < size else 1
            if left and right:
                mask |= 1 << line
        vertical.append(mask)
    total = 0
    for top in range(size):
        clean = vertical[top]
        top_horizontal = horizontal[top]
        for bottom in range(top, size):
            if bottom > top:
                clean &= vertical[bottom]
            clean_count = clean.bit_count()
            if clean_count < 2:
                break
            line = top_horizontal & horizontal[bottom + 1]
            zeros = (~line) & full
            base = 0
            while zeros:
                low = zeros & -zeros
                column = low.bit_length() - 1
                rank = (clean & ((1 << (column + 1)) - 1)).bit_count()
                lines = rank - base
                total += lines * (lines - 1) // 2
                base = rank
                zeros ^= low
            lines = clean_count - base
            total += lines * (lines - 1) // 2
    return total


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        size = int(tokens[position])
        position += 1
        grid = tokens[position:position + size]
        position += size
        value = brute_case(grid) if size <= 8 else fast_case(grid)
        answers.append(str(value))
    return "".join(answer + "\n" for answer in answers)


def case_text(grids):
    return str(len(grids)) + "\n" + "".join(
        str(len(grid)) + "\n" + "\n".join(grid) + "\n" for grid in grids)


def all_land(size):
    return ["." * size for _ in range(size)]


def all_lake(size):
    return ["X" * size for _ in range(size)]


def column_stripes(size, step, phase=0):
    return ["".join('X' if column % step == phase % step else '.' for column in range(size))
            for _ in range(size)]


def row_stripes(size, step, phase=0):
    return ["".join('X' if (row + phase) % step == 0 else '.' for column in range(size))
            for row in range(size)]


def diagonal_stripes(size, step, phase=0):
    return ["".join('X' if (row + column + phase) % step == 0 else '.' for column in range(size))
            for row in range(size)]


def block_lakes(size, block, period):
    return ["".join('X' if (row % period < block) and (column % period < block) else '.'
                    for column in range(size)) for row in range(size)]


def checkerboard(size):
    return ["".join('X' if (row + column) % 2 == 0 else '.' for column in range(size))
            for row in range(size)]


def random_grid(rng, size, density):
    return ["".join('X' if rng.random() < density else '.' for _ in range(size))
            for _ in range(size)]


def few_per_row(rng, size, count):
    rows = []
    for _ in range(size):
        row = ['.'] * size
        for column in rng.sample(range(size), count):
            row[column] = 'X'
        rows.append("".join(row))
    return rows


def transpose(grid):
    return ["".join(grid[row][column] for row in range(len(grid)))
            for column in range(len(grid))]


def all_grids(size):
    total = 1 << (size * size)
    for value in range(total):
        grid = []
        for row in range(size):
            line = []
            for column in range(size):
                bit = row * size + column
                line.append('X' if (value >> bit) & 1 else '.')
            grid.append("".join(line))
        yield grid


assert brute_case(["X"]) == 0
assert fast_case(["...", ".X.", "..."]) == 5
assert fast_case(all_land(6)) == 441
assert fast_case(all_land(300)) == 2038522500
cross_check = random.Random(20261203)
for _ in range(240):
    size = cross_check.randint(1, 8)
    density = cross_check.choice([0.0, 0.1, 0.25, 0.4, 0.6, 0.85, 1.0])
    grid = random_grid(cross_check, size, density)
    assert brute_case(grid) == fast_case(grid)
assert oracle(SAMPLE) == SAMPLE_OUT

suite = Suite("GREENLAN", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([all_land(1)]),
    case_text([all_lake(1)]),
    case_text([all_land(2)]),
    case_text([all_lake(2)]),
    case_text([["X.", ".."], [".X", ".."], ["..", "X."], ["..", ".X"]]),
    case_text([all_land(3), all_lake(3), ["...", ".X.", "..."], ["X..", "...", "X.."]]),
    case_text([["X..", "...", "..."], ["...", "...", "..X"], ["...", "...", "X.."]]),
])

suite.add_many("03_boundary", [
    case_text([all_land(299)]),
    case_text([all_land(300), all_land(1)]),
    case_text([all_lake(300)]),
])
suite.add("03_boundary", "corner", case_text([["X" + "." * 299] + ["." * 300 for _ in range(299)]]))
suite.add("03_boundary", "first_column",
          case_text([["X" + "." * 299 for _ in range(300)]]))
suite.add("03_boundary", "last_row",
          case_text([["." * 300 for _ in range(299)] + ["X" * 300]]))
suite.add("03_boundary", "one_lake", case_text([["..."] * 1 + ["..X"] + ["..."]]))
suite.add("03_boundary", "size_two", case_text([all_land(2), all_lake(2), ["..", "X."]]))

structured_rng = random.Random(4100)
structured_base = random_grid(structured_rng, 60, 0.08)
suite.add_many("04_structured", [
    case_text([all_land(60)]),
    case_text([all_lake(60)]),
    case_text([column_stripes(60, 2)]),
    case_text([column_stripes(60, 3)]),
    case_text([column_stripes(60, 4)]),
    case_text([column_stripes(60, 5)]),
    case_text([row_stripes(60, 3)]),
    case_text([diagonal_stripes(60, 4)]),
    case_text([checkerboard(60)]),
    case_text([block_lakes(60, 4, 12)]),
    case_text([structured_base]),
    case_text([transpose(structured_base)]),
    case_text([["." * 60 for _ in range(59)] + ["X" * 60]]),
    case_text([["X" + "." * 59 for _ in range(60)]]),
])

adversarial_rng = random.Random(5200)
suite.add("05_adversarial", "all_land", case_text([all_land(300)]))
suite.add("05_adversarial", "sparse3", case_text([few_per_row(adversarial_rng, 300, 3)]))
suite.add("05_adversarial", "sparse5a", case_text([few_per_row(adversarial_rng, 300, 5)]))
suite.add("05_adversarial", "sparse5b", case_text([few_per_row(adversarial_rng, 300, 5)]))
suite.add("05_adversarial", "sparse5c", case_text([few_per_row(adversarial_rng, 300, 5)]))
suite.add("05_adversarial", "sparse8", case_text([few_per_row(adversarial_rng, 300, 8)]))
suite.add("05_adversarial", "sparse12", case_text([few_per_row(adversarial_rng, 300, 12)]))
suite.add("05_adversarial", "dense", case_text([random_grid(adversarial_rng, 300, 0.2)]))
suite.add("05_adversarial", "dense_high", case_text([random_grid(adversarial_rng, 300, 0.5)]))
suite.add("05_adversarial", "stripe4", case_text([column_stripes(300, 4)]))
suite.add("05_adversarial", "stripe3", case_text([column_stripes(300, 3)]))
suite.add("05_adversarial", "alternating", case_text([[
    "".join('X' if (row % 2 == 1 and column % 4 == 0) else '.'
            for column in range(300)) for row in range(300)]]))
suite.add("05_adversarial", "blocks", case_text([block_lakes(300, 4, 12)]))
suite.add("05_adversarial", "diagonal4", case_text([diagonal_stripes(300, 4)]))
suite.add("05_adversarial", "diagonal_shift", case_text([diagonal_stripes(300, 5, 2)]))
suite.add("05_adversarial", "fixed_columns",
          case_text([["".join('X' if column in (7, 61, 129, 200, 288) else '.'
                              for column in range(300)) for _ in range(300)]]))


def random_block(rng, count):
    grids = []
    for _ in range(count):
        size = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 20, 26, 34, 44])
        density = rng.choice([0.01, 0.03, 0.08, 0.15, 0.3, 0.5, 0.75])
        grids.append(random_grid(rng, size, density))
    return case_text(grids)


suite.random_cases(random_block, seeds=16, per_seed=50)


def exhaustive_blocks():
    for size in (1, 2, 3):
        yield f"all{size}", case_text(list(all_grids(size)))
    four = []
    for value in range(1 << 16):
        if bin(value).count("1") <= 2:
            grid = []
            for row in range(4):
                grid.append("".join('X' if (value >> (row * 4 + column)) & 1 else '.'
                                    for column in range(4)))
            four.append(grid)
    yield "lakes4", case_text(four)


suite.exhaustive_cases(exhaustive_blocks)

max_rng = random.Random(8300)
max_grids = []
for _ in range(50):
    max_grids.append(all_land(300))
for _ in range(25):
    max_grids.append(["X" + "." * 299 for _ in range(300)])
for _ in range(15):
    max_grids.append(few_per_row(max_rng, 300, 5))
for _ in range(10):
    max_grids.append(column_stripes(300, 4))
suite.add("08_max_input", "mixed", case_text(max_grids))
suite.add("09_max_output", "all_land", case_text([all_land(300)] * 100))

suite.add_many("10_format", [
    "1\r\n3\r\n...\r\n.X.\r\n...\r\n",
    "\n\n2\n\n3\n...\n.X.\n...\n\n3\nX..\n...\nX..\n\n",
    "3\n2\n..\n..\n1\n.\n3\n...\n...\n...\n",
    "2\n4\n....\n....\n....\n....\n2\nX.\n..\n",
])

state_grid = few_per_row(random.Random(9100), 300, 4)
suite.add_many("11_state", [
    case_text([all_land(300)] * 10),
    case_text([all_land(300), all_lake(3), state_grid, all_lake(1), all_land(2)] * 3),
    case_text([["...", ".X.", "..."], all_land(3), ["X..", "...", "X.."]] * 8),
    case_text([all_land(300), ["X"], all_land(300), all_lake(300)]),
])

numeric_grid = few_per_row(random.Random(9200), 300, 2)
suite.add_many("12_numeric", [
    case_text([all_land(300), all_lake(1)]),
    case_text([all_land(299), all_land(300), all_lake(300), all_land(2)]),
    case_text([numeric_grid, all_land(300)]),
])

report = suite.write()
classes = sorted(set(case["class"] for case in report["cases"]))
print(f"{report['case_count']} cases across {len(classes)} classes")
