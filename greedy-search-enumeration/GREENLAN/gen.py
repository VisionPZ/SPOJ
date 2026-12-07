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

MAX_INPUT = 9100000
MAX_OUTPUT = 1200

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


def band_count(wall, side, size):
    total = 0
    run_base = 0
    blocked = (~wall) & ((1 << size) - 1)
    while blocked:
        low = blocked & -blocked
        up_to = (side & ((low << 1) - 1)).bit_count()
        lines = up_to - run_base
        total += lines * (lines - 1) // 2
        run_base = up_to
        blocked ^= low
    lines = side.bit_count() - run_base
    total += lines * (lines - 1) // 2
    return total


def band_case(grid):
    size = len(grid)
    full = (1 << size) - 1
    land = []
    for row in grid:
        mask = 0
        for column, cell in enumerate(row):
            if cell == '.':
                mask |= 1 << column
        land.append(mask)
    if all(mask == full for mask in land):
        half = size * (size + 1) // 2
        return half * half
    horizontal = []
    above = full
    for row in range(size):
        horizontal.append(above & land[row])
        above = land[row]
    horizontal.append(above)
    vertical = []
    for row in range(size):
        low = land[row]
        vertical.append(((low << 1) | 1) & (low | (1 << size)))
    next_lake = [size] * (size + 1)
    for row in range(size - 1, -1, -1):
        next_lake[row] = next_lake[row + 1] if land[row] == full else row
    ident_end = [size - 1] * size
    for row in range(size - 2, -1, -1):
        ident_end[row] = ident_end[row + 1] if land[row] == land[row + 1] else row
    total = 0
    for top in range(size):
        side = vertical[top]
        if side.bit_count() < 2:
            continue
        wall = horizontal[top] & horizontal[top + 1]
        band_total = band_count(wall, side, size)
        total += band_total
        end = ident_end[top]
        if end > top:
            total += band_total * (end - 1 - top)
        bottom = end if end > top else top + 1
        while bottom < size:
            side &= vertical[bottom]
            if side.bit_count() < 2:
                break
            wall = horizontal[top] & horizontal[bottom + 1]
            band_total = band_count(wall, side, size)
            total += band_total
            last_same = next_lake[bottom - 1] - 2
            if last_same > bottom:
                total += band_total * (last_same - bottom)
                bottom = last_same + 1
            else:
                bottom += 1
    return total


def pair_case(grid):
    size = len(grid)
    full = (1 << size) - 1
    lake_column = []
    for column in range(size):
        mask = 0
        for row in range(size):
            if grid[row][column] == 'X':
                mask |= 1 << row
        lake_column.append(mask)
    total = 0
    for left in range(size):
        base = full & ~lake_column[left]
        if left > 0:
            base &= ~lake_column[left - 1]
        blocked_rows = 0
        for right in range(left, size):
            blocked_rows |= lake_column[right]
            side = base & ~lake_column[right]
            if right + 1 < size:
                side &= ~lake_column[right + 1]
            span = full & ~blocked_rows
            top_ok = span & ((span << 1) | 1)
            bottom_ok = (span << 1) & (span | (1 << size))
            running = 0
            for line in range(size + 1):
                if line > 0 and not (side >> (line - 1)) & 1:
                    running = 0
                if line > 0 and (bottom_ok >> line) & 1:
                    total += running
                if line < size and (top_ok >> line) & 1:
                    running += 1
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
        answers.append(str(brute_case(grid) if size <= 4 else band_case(grid)))
    return "".join(answer + "\n" for answer in answers)


def case_text(grids):
    for grid in grids:
        size = len(grid)
        assert size >= 1
        for row in grid:
            assert len(row) == size
    return str(len(grids)) + "\n" + "".join(
        str(len(grid)) + "\n" + "\n".join(grid) + "\n" for grid in grids)


def all_land(size):
    return ["." * size for _ in range(size)]


def all_lake(size):
    return ["X" * size for _ in range(size)]


def column_stripes(size, step, phase=0):
    return ["".join('X' if column % step == phase % step else '.'
                    for column in range(size)) for _ in range(size)]


def row_stripes(size, step, phase=0):
    return ["".join('X' if (row + phase) % step == 0 else '.'
                    for column in range(size)) for row in range(size)]


def diagonal_stripes(size, step, phase=0):
    return ["".join('X' if (row + column + phase) % step == 0 else '.'
                    for column in range(size)) for row in range(size)]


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
    for value in range(1 << (size * size)):
        grid = []
        for row in range(size):
            line = []
            for column in range(size):
                bit = row * size + column
                line.append('X' if (value >> bit) & 1 else '.')
            grid.append("".join(line))
        yield grid


assert brute_case(["X"]) == 0
assert brute_case(["."]) == 1
assert band_case(["."]) == 1
assert band_case(["...", ".X.", "..."]) == 5
assert band_case(all_land(6)) == 441
assert band_case(all_land(300)) == 2038522500
assert band_case(all_lake(300)) == 0
checks = random.Random(20261207)
for _ in range(160):
    size = checks.randint(1, 7)
    density = checks.choice([0.0, 0.1, 0.25, 0.4, 0.6, 0.85, 1.0])
    grid = random_grid(checks, size, density)
    assert brute_case(grid) == band_case(grid)
for _ in range(40):
    size = checks.randint(1, 13)
    density = checks.choice([0.05, 0.2, 0.4, 0.7])
    grid = random_grid(checks, size, density)
    assert pair_case(grid) == band_case(grid)
assert oracle(SAMPLE) == SAMPLE_OUT

suite = Suite("GREENLAN", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT, max_output_bytes=MAX_OUTPUT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([all_land(1)]),
    case_text([all_lake(1)]),
    case_text([all_land(2)]),
    case_text([all_lake(2)]),
    case_text([["X.", ".."], [".X", ".."], ["..", "X."], ["..", ".X"]]),
    case_text([all_land(3), all_lake(3), ["...", ".X.", "..."], ["X..", "...", "X.."]]),
    case_text([["X..", "...", "..."], ["...", "...", "..X"], ["...", "...", "X.."]]),
    case_text([all_land(4), all_lake(4), ["....", ".X..", "....", "...."]]),
])

suite.add_many("03_boundary", [
    case_text([all_land(300), all_land(1)]),
    case_text([all_lake(300)]),
    case_text([all_land(299), all_lake(299)]),
])
suite.add("03_boundary", "corner_lake", case_text([["X" + "." * 299] + ["." * 300 for _ in range(299)]]))
suite.add("03_boundary", "first_column_lake", case_text([["X" + "." * 299 for _ in range(300)]]))
suite.add("03_boundary", "last_row_lake", case_text([["." * 300 for _ in range(299)] + ["X" * 300]]))
suite.add("03_boundary", "last_column_lake", case_text([["." * 299 + "X" for _ in range(300)]]))
suite.add("03_boundary", "size_two", case_text([all_land(2), all_lake(2), ["..", "X."]]))

structured_rng = random.Random(4100)
structured_base = random_grid(structured_rng, 60, 0.08)
suite.add_many("04_structured", [
    case_text([all_land(60)]),
    case_text([all_lake(60)]),
    case_text([column_stripes(60, 2)]),
    case_text([column_stripes(60, 3)]),
    case_text([column_stripes(60, 5)]),
    case_text([row_stripes(60, 3)]),
    case_text([diagonal_stripes(60, 4)]),
    case_text([checkerboard(60)]),
    case_text([block_lakes(60, 4, 12)]),
    case_text([structured_base]),
    case_text([transpose(structured_base)]),
    case_text([["." * 60 for _ in range(59)] + ["X" * 60]]),
    case_text([["X" + "." * 59 for _ in range(60)]]),
    case_text([column_stripes(120, 7), row_stripes(120, 4)]),
])

adversarial_rng = random.Random(5200)
suite.add("05_adversarial", "all_land", case_text([all_land(300)]))
suite.add("05_adversarial", "sparse3", case_text([few_per_row(adversarial_rng, 300, 3)]))
suite.add("05_adversarial", "sparse5", case_text([few_per_row(adversarial_rng, 300, 5)]))
suite.add("05_adversarial", "sparse8", case_text([few_per_row(adversarial_rng, 300, 8)]))
suite.add("05_adversarial", "dense_low", case_text([random_grid(adversarial_rng, 300, 0.2)]))
suite.add("05_adversarial", "dense_high", case_text([random_grid(adversarial_rng, 300, 0.5)]))
suite.add("05_adversarial", "stripe3", case_text([column_stripes(300, 3)]))
suite.add("05_adversarial", "stripe4", case_text([column_stripes(300, 4)]))
suite.add("05_adversarial", "blocks", case_text([block_lakes(300, 4, 12)]))
suite.add("05_adversarial", "diagonal4", case_text([diagonal_stripes(300, 4)]))
suite.add("05_adversarial", "diagonal_shift", case_text([diagonal_stripes(300, 5, 2)]))
suite.add("05_adversarial", "fixed_columns",
          case_text([["".join('X' if column in (7, 61, 129, 200, 288) else '.'
                              for column in range(300)) for _ in range(300)]]))


def random_block(rng, count):
    grids = []
    for _ in range(count):
        size = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 10, 12])
        density = rng.choice([0.01, 0.03, 0.08, 0.15, 0.3, 0.5, 0.75])
        grids.append(random_grid(rng, size, density))
    return case_text(grids)


suite.random_cases(random_block, seeds=32, per_seed=120)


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
for _ in range(80):
    max_grids.append(all_land(300))
for _ in range(20):
    max_grids.append(column_stripes(300, 4))
suite.add("08_max_input", "mixed", case_text(max_grids))
suite.add("09_max_output", "all_land", case_text([all_land(300)] * 100))

suite.add_many("10_format", [
    "1\r\n3\r\n...\r\n.X.\r\n...\r\n",
    "\n\n2\n\n3\n...\n.X.\n...\n\n3\nX..\n...\nX..\n\n",
    "3\n2\n..\n..\n1\n.\n3\n...\n...\n...\n",
    "2\n4\n....\n....\n....\n....\n2\nX.\n..\n",
    "1\n4\n....   \n....\n....\n....\n",
])

state_grid = few_per_row(random.Random(9100), 150, 4)
suite.add_many("11_state", [
    case_text([all_land(300)] * 10),
    case_text([all_land(300), all_lake(3), state_grid, all_lake(1), all_land(2)] * 3),
    case_text([["...", ".X.", "..."], all_land(3), ["X..", "...", "X.."]] * 8),
    case_text([all_land(300), ["X"], all_land(300), all_lake(300)]),
])

numeric_grid = few_per_row(random.Random(9200), 120, 2)
suite.add_many("12_numeric", [
    case_text([all_land(300), all_lake(1)]),
    case_text([all_land(299), all_land(300), all_lake(300), all_land(2)]),
    case_text([numeric_grid, all_land(300)]),
    case_text([all_lake(300), all_land(300)]),
])

long_grids = [all_land(300)] * 50 + [column_stripes(300, 8)] * 20 + [all_lake(300)] * 30
suite.add("13_long_run", "thousand_rows", case_text(long_grids))

extreme_grids = [all_land(300)] * 94 + [diagonal_stripes(300, 4),
                                       few_per_row(max_rng, 150, 5),
                                       row_stripes(300, 2),
                                       all_lake(300),
                                       column_stripes(300, 7),
                                       column_stripes(300, 5)]
suite.add("14_extreme", "mixed_max", case_text(extreme_grids))

memory_grids = [checkerboard(300) for _ in range(30)]
suite.add("17_memory", "checker_max", case_text(memory_grids))

suite.skip("16_recursion", "the statement fixes N at most 300 and the sweep is iterative with bit masks, so no recursion depth exists to exceed")
suite.skip("18_precision", "every answer is an exact integer count of fences and no division, rounding or floating point value appears in the statement")
suite.skip("19_collision", "the statement has no hashing, no keyed lookup and no equal keys, since each cell is addressed by its own row and column index")

trap_rng = random.Random(7300)
suite.add("20_heuristic_trap", "inner_lake", case_text([["....." , ".....", "..X..", ".....", "....."]]))
suite.add("20_heuristic_trap", "corner_diagonal", case_text([["X....", ".....", ".....", ".....", "....X"]]))
suite.add("20_heuristic_trap", "inner_block", case_text([[".......", ".......", "..XXX..", "..XXX..", "..XXX..", ".......", "......."]]))
wide_gap = ["".join('X' if (row in (1, 4, 7) and column in (1, 7)) else '.'
                      for column in range(9)) for row in range(9)]
suite.add("20_heuristic_trap", "wide_gap", case_text([wide_gap]))
suite.add("20_heuristic_trap", "mixed", case_text([random_grid(trap_rng, 9, 0.1), ["X....", ".....", ".....", ".....", "....X"]]))

suite.add_many("15_envelope", [
    "2\n3\n...\n.X.\n...\n1\n.",
    "\t2\t3\t...\t.X.\t...\t2\t..\t..\n",
    "0002\n0003\n...\n.X.\n...\n0002\n..\n..\n",
    "1\r\n2\r\n..\r\n..\r\n",
    "3\n1\n.\n1\nX\n2\n..\n..\n",
])

report = suite.write()
classes = sorted(set(case["class"] for case in report["cases"]))
print(f"{report['case_count']} cases across {len(classes)} classes")
