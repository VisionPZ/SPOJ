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

MODULO = 1000000007
BRUTE_LIMIT = 12
MAX_ROWS = 100
MAX_COLUMNS = 7
MAX_INPUT_BYTES = 40304
MAX_OUTPUT_BYTES = 450


def parse(text):
    tokens = text.split()
    cases = []
    cursor = 0
    while cursor + 1 < len(tokens):
        row_count = int(tokens[cursor])
        column_count = int(tokens[cursor + 1])
        cursor += 2
        if row_count == 0 and column_count == 0:
            break
        cases.append(tokens[cursor:cursor + row_count])
        cursor += row_count
    return cases


def free_count(grid):
    return sum(row.count('.') for row in grid)


def brute_count(grid):
    row_count = len(grid)
    column_count = len(grid[0])
    free_cells = [(row_index, column_index)
                  for row_index in range(row_count)
                  for column_index in range(column_count)
                  if grid[row_index][column_index] == '.']
    total = len(free_cells)
    if total == 0:
        return 0
    cell_index = {position: index for index, position in enumerate(free_cells)}
    neighbours = [[] for _ in free_cells]
    for row_index, column_index in free_cells:
        for row_step, column_step in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            neighbour = (row_index + row_step, column_index + column_step)
            if neighbour in cell_index:
                neighbours[cell_index[(row_index, column_index)]].append(cell_index[neighbour])
    full_mask = (1 << total) - 1
    route_count = 0

    def walk(position, visited):
        nonlocal route_count
        if visited == full_mask:
            route_count += 1
            return
        for neighbour in neighbours[position]:
            if not (visited >> neighbour) & 1:
                walk(neighbour, visited | (1 << neighbour))

    for start in range(total):
        walk(start, 1 << start)
    return route_count % MODULO


def canonical(slots, markers):
    mapping = {}
    normalised = []
    for value in slots:
        if value == 0:
            normalised.append(0)
        else:
            if value not in mapping:
                mapping[value] = len(mapping) + 1
            normalised.append(mapping[value])
    kept = []
    for marker in markers:
        if marker != 0 and marker in mapping:
            mapped = mapping[marker]
            if mapped not in kept:
                kept.append(mapped)
    kept.sort()
    while len(kept) < 2:
        kept.append(0)
    return tuple(normalised) + (kept[0], kept[1])


def reference_count(grid):
    row_count = len(grid)
    column_count = len(grid[0])
    total = free_count(grid)
    if total == 0:
        return 0
    if total == 1:
        return 1
    last_cell = None
    seen = 0
    for row_index in range(row_count):
        for column_index in range(column_count):
            if grid[row_index][column_index] == '.':
                seen += 1
                if seen == total:
                    last_cell = (row_index, column_index)
    states = {tuple([0] * (column_count + 1) + [0, 0]): 1}
    for row_index in range(row_count):
        for column_index in range(1, column_count + 1):
            following = {}
            right_available = column_index < column_count and grid[row_index][column_index] == '.'
            down_available = row_index + 1 < row_count and grid[row_index + 1][column_index - 1] == '.'
            blocked = grid[row_index][column_index - 1] == '*'
            is_last = (row_index, column_index - 1) == last_cell
            for state, ways in states.items():
                slots = state[: column_count + 1]
                markers = (state[column_count + 1], state[column_count + 2])
                up_plug = slots[column_index]
                left_plug = slots[column_index - 1]
                if blocked:
                    if up_plug == 0 and left_plug == 0:
                        following[state] = (following.get(state, 0) + ways) % MODULO
                    continue
                if up_plug != 0 and up_plug == left_plug:
                    continue
                base = list(slots)
                base[column_index] = 0
                base[column_index - 1] = 0
                incoming = (1 if up_plug else 0) + (1 if left_plug else 0)
                produced = []
                if incoming == 0:
                    fresh = max(base) + 1
                    if right_available and down_available:
                        work = list(base)
                        work[column_index - 1] = fresh
                        work[column_index] = fresh
                        produced.append(canonical(work, markers))
                    if right_available and markers[1] == 0:
                        work = list(base)
                        work[column_index] = fresh
                        extended = [markers[0], markers[1]]
                        if extended[0] == 0:
                            extended[0] = fresh
                        else:
                            extended[1] = fresh
                        produced.append(canonical(work, extended))
                    if down_available and markers[1] == 0:
                        work = list(base)
                        work[column_index - 1] = fresh
                        extended = [markers[0], markers[1]]
                        if extended[0] == 0:
                            extended[0] = fresh
                        else:
                            extended[1] = fresh
                        produced.append(canonical(work, extended))
                elif incoming == 1:
                    plug = up_plug if up_plug else left_plug
                    if down_available:
                        work = list(base)
                        work[column_index - 1] = plug
                        produced.append(canonical(work, markers))
                    if right_available:
                        work = list(base)
                        work[column_index] = plug
                        produced.append(canonical(work, markers))
                    if plug in markers:
                        cleared = tuple(0 if marker == plug else marker for marker in markers)
                        if is_last and cleared == (0, 0) and all(value == 0 for value in base):
                            produced.append(canonical(base, cleared))
                    elif markers[1] == 0:
                        work = list(base)
                        extended = [markers[0], markers[1]]
                        if extended[0] == 0:
                            extended[0] = plug
                        else:
                            extended[1] = plug
                        produced.append(canonical(work, extended))
                else:
                    work = [up_plug if value == left_plug else value for value in base]
                    if up_plug in markers and left_plug in markers:
                        if is_last and all(value == 0 for value in work):
                            produced.append(canonical(work, (0, 0)))
                    else:
                        extended = [up_plug if marker == left_plug else marker for marker in markers]
                        produced.append(canonical(work, extended))
                for new_state in produced:
                    following[new_state] = (following.get(new_state, 0) + ways) % MODULO
            states = following
        shifted = {}
        for state, ways in states.items():
            slots = state[: column_count + 1]
            new_state = canonical([0] + list(slots[:-1]), (state[column_count + 1], state[column_count + 2]))
            shifted[new_state] = (shifted.get(new_state, 0) + ways) % MODULO
        states = shifted
    answer = states.get(tuple([0] * (column_count + 3)), 0)
    return (answer * 2) % MODULO


def oracle(text):
    answers = []
    for grid in parse(text):
        if free_count(grid) <= BRUTE_LIMIT:
            answers.append(brute_count(grid))
        else:
            answers.append(reference_count(grid))
    return "\n".join(str(answer) for answer in answers) + "\n"


def encode(grids):
    lines = []
    for grid in grids:
        lines.append(f"{len(grid)} {len(grid[0])}")
        lines.extend(grid)
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def solid(row_count, column_count, char):
    return [char * column_count for _ in range(row_count)]


SHAPES = [(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7),
          (2, 1), (3, 1), (4, 1), (5, 1), (2, 2), (3, 2), (2, 3),
          (4, 2), (2, 4), (3, 3), (4, 3), (3, 4), (2, 5), (5, 2), (2, 6), (6, 2)]


def random_grid(rng, row_count, column_count, density):
    return ["".join('.' if rng.random() < density else '*' for _ in range(column_count))
            for _ in range(row_count)]


def period_grid(period):
    return ["".join('.' if (row_index + column_index) % period else '*'
                     for column_index in range(MAX_COLUMNS))
            for row_index in range(MAX_ROWS)]


SAMPLE = encode([
    ["...", ".*.", "..."],
    ["...*...", ".*.*.*.", "......."],
    ["***", "*.*", "***"],
])

assert oracle(SAMPLE) == "16\n8\n1\n"
assert oracle(encode([["."]])) == "1\n"
assert oracle(encode([[".."]])) == "2\n"
assert oracle(encode([["..", ".."]])) == "8\n"
assert oracle(encode([["...", ".*.", "..."]])) == "16\n"
assert oracle(encode([["...", "...", "..."]])) == "40\n"
assert oracle(encode([["......."]])) == "2\n"
assert oracle(encode([solid(3, 3, "*")])) == "0\n"
assert oracle(encode([["***", "*.*", "***"]])) == "1\n"

probe_rng = random.Random(555)
for _ in range(240):
    shape = probe_rng.choice(SHAPES)
    probe = random_grid(probe_rng, shape[0], shape[1], probe_rng.choice([0.4, 0.6, 0.75, 0.9]))
    if free_count(probe) > BRUTE_LIMIT:
        continue
    assert brute_count(probe) == reference_count(probe), probe

suite = Suite("ENEMY", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    encode([["."]]),
    encode([["*"]]),
    encode([[".."]]),
    encode([[".", "."]]),
    encode([["*.*", ".*.", "*.*"]]),
    encode([["......."]]),
    encode([[".", ".", ".", ".", ".", ".", "."]]),
    encode([["...", ".*.", "..."]]),
    encode([["*", ".", "*"]]),
    encode([["..", ".*"]]),
])

suite.add_many("03_boundary", [
    encode([solid(MAX_ROWS, MAX_COLUMNS, '*')]),
    encode([["." + "*" * (MAX_COLUMNS - 1)] * MAX_ROWS]),
    encode([[".....*."]]),
    encode([["."] * MAX_ROWS]),
    encode([solid(MAX_ROWS - 1, MAX_COLUMNS, '.')]),
    encode([[".." + "*" * (MAX_COLUMNS - 2)] + ["*" * MAX_COLUMNS] * (MAX_ROWS - 1)]),
    encode([solid(7, 7, '.')]),
    encode([solid(1, 6, '.')]),
])

suite.add_many("04_structured", [
    encode([["." * 7 if row_index % 2 == 0 else "*" * 7 for row_index in range(5)]]),
    encode([["".join('.' if column_index % 2 == 0 else '*' for column_index in range(7)) for _ in range(6)]]),
    encode([["".join('.' if (row_index + column_index) % 2 == 0 else '*' for column_index in range(7))
             for row_index in range(6)]]),
    encode([[".....*.", ".....*.", ".....*.", ".....*.", ".....*."]]),
    encode([["...*...", "...*...", ".......", "...*...", "...*..."]]),
    encode([["." * 7] * 6]),
])

HEAVY = solid(MAX_ROWS, MAX_COLUMNS, '.')
HEAVY_CORNER = ["*" + "." * (MAX_COLUMNS - 1)] + ["." * MAX_COLUMNS] * (MAX_ROWS - 1)
CHECKER = period_grid(2)
THREE = period_grid(3)
LAST_HOLE = ["." * MAX_COLUMNS] * (MAX_ROWS - 1) + ["*" + "*" + "." * (MAX_COLUMNS - 2)]
suite.add_many("05_adversarial", [
    encode([HEAVY]),
    encode([HEAVY_CORNER]),
    encode([solid(2, MAX_COLUMNS, '*') + solid(MAX_ROWS - 2, MAX_COLUMNS, '.')]),
    encode(["." * MAX_COLUMNS if row_index % 2 == 0 else ".*.*.*." for row_index in range(MAX_ROWS)]),
])


def random_block(rng, count):
    grids = []
    while len(grids) < count:
        shape = rng.choice(SHAPES)
        density = rng.choice([0.3, 0.45, 0.6, 0.75, 0.9, 1.0])
        grids.append(random_grid(rng, shape[0], shape[1], density))
    return encode(grids)


suite.random_cases(random_block, seeds=32, per_seed=60)


def pattern_blocks(prefix, row_count, column_count):
    for mask in range(1 << (row_count * column_count)):
        grid = []
        for row_index in range(row_count):
            row = ""
            for column_index in range(column_count):
                bit = row_index * column_count + column_index
                row += '.' if (mask >> bit) & 1 else '*'
            grid.append(row)
        yield f"{prefix}{mask:03d}", encode([grid])


suite.exhaustive_cases(lambda: pattern_blocks("a", 2, 3))
suite.exhaustive_cases(lambda: pattern_blocks("b", 3, 2))
suite.exhaustive_cases(lambda: pattern_blocks("c", 1, 5))


def blob_grid(rng, band_rows, band_columns, keep):
    grid = [['*'] * MAX_COLUMNS for _ in range(MAX_ROWS)]
    top = 0
    while top + band_rows <= MAX_ROWS:
        for left in (0, 4):
            if rng.random() < keep:
                for row_index in range(band_rows):
                    for column_index in range(band_columns):
                        grid[top + row_index][left + column_index] = '.'
        top += band_rows + 1
    return ["".join(row) for row in grid]


def max_input_block(rng, count):
    grids = []
    while len(grids) < count:
        band = rng.choice([(2, 3), (3, 2), (2, 2)])
        grids.append(blob_grid(rng, band[0], band[1], rng.choice([0.25, 0.4, 0.6, 0.85, 1.0])))
    return encode(grids)


suite.add("08_max_input", "full", max_input_block(random.Random(8101), 50))

max_output_grids = [solid(8, MAX_COLUMNS, '.') for _ in range(45)]
suite.add("09_max_output", "full", encode(max_output_grids))
suite.add("09_max_output", "mixed", encode([
    solid(7, MAX_COLUMNS, '.') for _ in range(20)] + [
    solid(9, MAX_COLUMNS, '.') for _ in range(10)]))

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "3 3\n...\n.*.\n...\n\n1 7\n.......\n\n0 0\n",
    "3 3   \n...\n.*.\n...   \n0 0\n",
])

state_block = [["....", "....", ".*..", "...."], ["....", "..*.", "....", "...."]]
suite.add_many("11_state", [
    encode(state_block * 10),
    encode([grid for _ in range(8) for grid in state_block]),
    encode(state_block * 6 + [[".......", ".......", "..*.*..", ".......", "......."]]),
])

suite.add_many("12_numeric", [
    encode([["......." if row_index != 2 else "...*..." for row_index in range(6)]]),
    encode([solid(8, 7, '.')]),
    encode([["*......"] + ["." * 7] * 7]),
    encode([solid(10, 7, '.')]),
    encode([solid(11, 7, '.')]),
    encode([solid(12, 7, '.')]),
])

LONG_PATTERNS = [
    period_grid(3),
    ["." * MAX_COLUMNS if row_index % 2 == 0 else ".*.*.*." for row_index in range(MAX_ROWS)],
    ["..*..*." if row_index % 3 else "......." for row_index in range(MAX_ROWS)],
    ["".join('.' if column_index % 3 else '*' for column_index in range(MAX_COLUMNS))
     for row_index in range(MAX_ROWS)],
]
suite.add("13_long_run", "repeated_max", encode([LONG_PATTERNS[index % 4] for index in range(50)]))

suite.add("14_extreme", "combined", encode([HEAVY, CHECKER, THREE, LAST_HOLE]))

envelope_block = encode([LONG_PATTERNS[index % 4] for index in range(20)])
suite.add("15_envelope", "crlf", envelope_block.replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "no_final_newline", envelope_block.rstrip("\n"), raw=True)
suite.add("15_envelope", "padded_rows", "\n".join(
    line + "   " if index % 2 else "  " + line
    for index, line in enumerate(envelope_block.split("\n")[:-1])) + "\n", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n".join(
    line for line in envelope_block.split("\n")[:-1]) + "\n\n", raw=True)

suite.add("17_memory", "dense_pair", encode([
    ["...*..." if row_index == 50 else "." * MAX_COLUMNS for row_index in range(MAX_ROWS)],
    ["." * MAX_COLUMNS if row_index not in (25, 75) else ".**...." for row_index in range(MAX_ROWS)],
]))

suite.add("19_collision", "dense_states", encode([
    CHECKER, THREE,
    ["." * MAX_COLUMNS if row_index % 5 else ".*.*.*." for row_index in range(MAX_ROWS)],
    [".....*." if row_index % 4 == 0 else "." * 7 for row_index in range(MAX_ROWS)],
    ["." * 7 if row_index % 7 else "....*.." for row_index in range(MAX_ROWS)],
]))

suite.add("20_heuristic_trap", "many_routes", encode([
    solid(7, 7, '.'),
    ["...*...", ".......", ".......", ".......", ".......", ".......", "...*..."],
    [".......", ".......", "..*.*..", ".......", "......."],
    ["...", ".*.", "..."],
]))

suite.skip("16_recursion", "The sweep visits cells in a fixed loop with no recursion, so the statement has no call depth to stress.")
suite.skip("18_precision", "Every answer is an integer reduced modulo 1000000007, and the statement has no fractional values.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
