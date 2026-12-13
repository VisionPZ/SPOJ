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

SAMPLE_ONE = "3 3 2\n#@#\n#s#\n#x#\n"
SAMPLE_TWO = "4 4 3\n####\n@.s#\n##.#\n#xs#\n"

INF = float("inf")


def min_spikes(n, m, grid):
    dist = [[INF] * m for _ in range(n)]
    pending = deque()
    for r in range(n):
        for c in range(m):
            if grid[r][c] == '@':
                dist[r][c] = 0
                pending.append((r, c))
    while pending:
        r, c = pending.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] != '#':
                step = 1 if grid[nr][nc] == 's' else 0
                if dist[r][c] + step < dist[nr][nc]:
                    dist[nr][nc] = dist[r][c] + step
                    if step:
                        pending.append((nr, nc))
                    else:
                        pending.appendleft((nr, nc))
    best = INF
    for r in range(n):
        for c in range(m):
            if grid[r][c] == 'x':
                best = min(best, dist[r][c])
    return best


def answer(n, m, j, grid):
    return "SUCCESS" if 2 * min_spikes(n, m, grid) <= j else "IMPOSSIBLE"


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        j = int(tokens[position + 2])
        position += 3
        grid = tokens[position:position + n]
        position += n
        lines.append(answer(n, m, j, grid))
    return "\n".join(lines) + "\n"


def brute_paths(n, m, grid):
    targets = {(r, c) for r in range(n) for c in range(m) if grid[r][c] == 'x'}
    best = None
    starts = [(r, c) for r in range(n) for c in range(m) if grid[r][c] == '@']
    for start in starts:
        stack = [(start, frozenset({start}), 0)]
        while stack:
            (r, c), seen, cost = stack.pop()
            if (r, c) in targets:
                best = cost if best is None else min(best, cost)
                continue
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= nr < n and 0 <= nc < m and (nr, nc) not in seen and grid[nr][nc] != '#':
                    step = 1 if grid[nr][nc] == 's' else 0
                    stack.append(((nr, nc), seen | {(nr, nc)}, cost + step))
    return best


def brute_roundtrip(n, m, j, grid):
    seen = set()
    pending = deque()
    for r in range(n):
        for c in range(m):
            if grid[r][c] == '@':
                seen.add((r, c, 0, False))
                pending.append((r, c, 0, False))
    while pending:
        r, c, used, got = pending.popleft()
        if got and grid[r][c] == '@':
            return True
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] != '#':
                nused = used + (1 if grid[nr][nc] == 's' else 0)
                if nused > j:
                    continue
                state = (nr, nc, nused, got or grid[nr][nc] == 'x')
                if state not in seen:
                    seen.add(state)
                    pending.append(state)
    return False


for trial in range(150):
    generator = random.Random(3100 + trial)
    n = generator.randint(2, 3)
    m = generator.randint(2, 3)
    j = generator.randint(0, 6)
    rows = [[generator.choice('.#s') for _ in range(m)] for _ in range(n)]
    cells = [(r, c) for r in range(n) for c in range(m)]
    entrance, treasure = generator.sample(cells, 2)
    rows[entrance[0]][entrance[1]] = '@'
    rows[treasure[0]][treasure[1]] = 'x'
    grid = [''.join(row) for row in rows]
    expected = brute_paths(n, m, grid)
    found = min_spikes(n, m, grid)
    assert (expected if expected is not None else INF) == found, (grid, expected, found)
    assert brute_roundtrip(n, m, j, grid) == (2 * found <= j), (grid, j, found)


assert oracle(SAMPLE_ONE) == "SUCCESS\n"
assert oracle(SAMPLE_TWO) == "IMPOSSIBLE\n"


def document(cases):
    parts = []
    for n, m, j, rows in cases:
        parts.append(f"{n} {m} {j}\n")
        for row in rows:
            parts.append(row + "\n")
    return "".join(parts)


def one(n, m, j, rows):
    return document([(n, m, j, rows)])


def blank(n, m):
    return ['.' * m for _ in range(n)]


def put(grid, r, c, ch):
    row = list(grid[r])
    row[c] = ch
    grid[r] = ''.join(row)
    return grid


def random_grid(generator, n, m, wall, spike):
    grid = []
    for _ in range(n):
        row = []
        for _ in range(m):
            roll = generator.random()
            if roll < wall:
                row.append('#')
            elif roll < wall + spike:
                row.append('s')
            else:
                row.append('.')
        grid.append(''.join(row))
    cells = [(r, c) for r in range(n) for c in range(m)]
    entrance, treasure = generator.sample(cells, 2)
    put(grid, entrance[0], entrance[1], '@')
    put(grid, treasure[0], treasure[1], 'x')
    return grid


def snake(n, m):
    grid = [['#'] * m for _ in range(n)]
    for r in range(n):
        if r % 2 == 0:
            for c in range(m):
                grid[r][c] = '.'
        else:
            column = m - 1 if (r // 2) % 2 == 0 else 0
            grid[r][column] = '.'
    return [''.join(row) for row in grid]


def corridor(n, m, spikes, gap):
    rows = ['#' * m for _ in range(n)]
    row = '@' + 's' * spikes + '.' * gap + 'x'
    rows[0] = row
    return rows


generator = random.Random(20261213)
MAX_CASES = []
for _ in range(200):
    n = 40
    m = 40
    MAX_CASES.append((n, m, generator.randint(0, 20),
                      random_grid(generator, n, m, 0.2, 0.25)))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(2, 2, 20, ["@#", "#x"])] * 4000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SPIKES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.sample(SAMPLE_ONE)
suite.add("01_sample", "sample2", SAMPLE_TWO)

suite.add_many("02_tiny", [
    one(2, 2, 0, ["@x", "##"]),
    one(2, 2, 0, ["@.", "#x"]),
    one(2, 2, 1, ["@s", "#x"]),
    one(2, 2, 2, ["@s", "#x"]),
    one(2, 2, 20, ["@#", "#x"]),
    one(3, 2, 0, ["@.", "@.", "#x"]),
])

open_grid = put(put(blank(40, 40), 0, 0, '@'), 39, 39, 'x')
spiked_open = [row for row in open_grid]
for r in range(40):
    spiked_open[r] = ''.join(
        's' if (r, c) != (0, 0) and (r, c) != (39, 39) else spiked_open[r][c]
        for c in range(40))
suite.add_many("03_boundary", [
    one(40, 40, 0, open_grid),
    one(40, 40, 20, corridor(40, 40, 10, 28)),
    one(40, 40, 20, corridor(40, 40, 11, 27)),
    one(40, 40, 19, corridor(40, 40, 10, 28)),
    one(2, 40, 0, ["@" + "." * 38 + "x", "#" * 40]),
    one(40, 2, 0, ["@."] + [".."] * 38 + ["#x"]),
    one(40, 40, 20, spiked_open),
])

stripes = []
for r in range(40):
    stripes.append(''.join(
        's' if r % 4 == 1 and c % 2 == 1 else ('#' if c % 2 == 1 else '.')
        for c in range(40)))
put(stripes, 0, 0, '@')
put(stripes, 39, 38, 'x')

rings = blank(40, 40)
for r in range(40):
    row = list(rings[r])
    for c in range(40):
        if min(r, c, 39 - r, 39 - c) % 5 == 2 and (r + c) % 7 != 0:
            row[c] = '#'
        elif min(r, c, 39 - r, 39 - c) % 5 == 2:
            row[c] = 's'
    rings[r] = ''.join(row)
put(rings, 0, 0, '@')
put(rings, 39, 39, 'x')

checker = []
for r in range(40):
    checker.append(''.join('#' if (r + c) % 2 else '.' for c in range(40)))
put(checker, 1, 1, '@')
put(checker, 39, 39, 'x')

comb = []
for r in range(40):
    comb.append(''.join(
        '.' if r % 4 == 1 or c % 5 == 0 else ('s' if r % 4 == 3 and c % 5 == 2 else '#')
        for c in range(40)))
put(comb, 1, 0, '@')
put(comb, 37, 20, 'x')

mirrored = random_grid(random.Random(777), 20, 40, 0.15, 0.2)
mirrored = mirrored + [row[::-1] for row in reversed(mirrored)]
put(mirrored, 0, 0, '@')
put(mirrored, 39, 39, 'x')

equal_row = "s" + "." * 38 + "s"
equal_rows = ["@" + equal_row[1:]] + [equal_row] * 38 + [equal_row[:-1] + "x"]
duplicate_row = "s.#s.#" * 6 + "s.#s"
duplicate_rows = [duplicate_row] * 40
duplicate_rows[0] = "@" + duplicate_rows[0][1:]
duplicate_rows[39] = duplicate_rows[39][:-1] + "x"

alternating = [("s.s.s" * 8) if r % 2 else ("." * 40) for r in range(40)]
alternating = [row[:40] for row in alternating]
alternating[0] = "@" + alternating[0][1:]
alternating[39] = alternating[39][:-1] + "x"

suite.add_many("04_structured", [
    one(40, 40, 20, stripes),
    one(40, 40, 20, rings),
    one(40, 40, 20, checker),
    one(40, 40, 20, comb),
    one(40, 40, 20, mirrored),
    one(40, 40, 20, equal_rows),
    one(40, 40, 20, duplicate_rows),
    one(40, 40, 20, alternating),
])

snake_grid = snake(40, 40)
snake_ten = [list(row) for row in snake_grid]
for c in range(1, 11):
    snake_ten[0][c] = 's'
snake_ten[0][0] = '@'
snake_ten[39][0] = 'x'
snake_ten = [''.join(row) for row in snake_ten]

snake_eleven = [list(row) for row in snake_grid]
for c in range(1, 12):
    snake_eleven[0][c] = 's'
snake_eleven[0][0] = '@'
snake_eleven[39][0] = 'x'
snake_eleven = [''.join(row) for row in snake_eleven]

wide = blank(40, 40)
for r in range(40):
    row = list(wide[r])
    for c in range(40):
        if (r * 7 + c * 13) % 11 == 0 and (r, c) not in ((0, 0), (39, 39)):
            row[c] = 's'
    wide[r] = ''.join(row)
put(wide, 0, 0, '@')
put(wide, 39, 39, 'x')

suite.add_many("05_adversarial", [
    one(40, 40, 20, snake_ten),
    one(40, 40, 20, snake_eleven),
    one(40, 40, 19, snake_ten),
    one(40, 40, 20, wide),
])


def random_block(generator, count):
    cases = []
    for _ in range(count):
        n = generator.randint(2, 40)
        m = generator.randint(2, 40)
        j = generator.randint(0, 20)
        wall = generator.choice([0.0, 0.1, 0.25, 0.4])
        spike = generator.choice([0.0, 0.15, 0.3])
        cases.append((n, m, j, random_grid(generator, n, m, wall, spike)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=3)


def exhaustive_blocks():
    cases = []
    for mask in range(3 ** 4):
        value = mask
        cells = []
        for _ in range(4):
            cells.append('#.s'[value % 3])
            value //= 3
        cases.append((2, 3, 20, ["@" + cells[0] + cells[1], cells[2] + cells[3] + "x"]))
    for index in range(0, len(cases), 9):
        yield f"a{index:03d}", document(cases[index:index + 9])
    cases = []
    for mask in range(2 ** 7):
        value = mask
        rows = []
        for r in range(3):
            row = []
            for c in range(3):
                if (r, c) == (0, 0):
                    row.append('@')
                elif (r, c) == (2, 2):
                    row.append('x')
                else:
                    row.append('#.'[value % 2])
                    value //= 2
            rows.append(''.join(row))
        cases.append((3, 3, 20, rows))
    for index in range(0, len(cases), 16):
        yield f"b{index:03d}", document(cases[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "impossible_runs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 3   3  2 \n #@# \n #s# \n #x# \n",
    "3 3 2\r\n#@#\r\n#s#\r\n#x#\r\n",
    "3 3 2\n#@#\n#s#\n#x#\n\n3 3 2\n#@#\n#s#\n#x#\n",
    "3\t3\t2\n#@#\n#s#\n#x#\n",
])

suite.add_many("11_state", [
    document([(3, 3, 2, ["#@#", "#s#", "#x#"]),
              (3, 3, 2, ["#@#", "#s#", "#x#"]),
              (3, 3, 0, ["#@#", "#s#", "#x#"])]),
    document([(4, 4, 3, ["####", "@.s#", "##.#", "#xs#"]),
              (4, 4, 20, ["####", "@.s#", "##.#", "#xs#"])]),
    document([(2, 2, 0, ["@x", "##"]),
              (2, 2, 0, ["@#", "#x"]),
              (2, 2, 0, ["@x", "##"])]),
])

suite.add_many("12_numeric", [
    one(40, 40, 18, corridor(40, 40, 10, 28)),
    one(40, 40, 10, corridor(40, 40, 5, 33)),
    one(2, 40, 20, ["@" + "s" * 20 + "." * 18 + "x", "#" * 40]),
    one(40, 40, 20, put(put(blank(40, 40), 0, 0, '@'), 0, 1, 'x')),
])

long_case = rings
suite.add("13_long_run", "rings_twice", document([(40, 40, 10, long_case)] * 100))

all_spiked = blank(40, 40)
for r in range(40):
    all_spiked[r] = 's' * 40
put(all_spiked, 20, 20, '@')
put(all_spiked, 0, 0, 'x')

carved = ['#' * 40 for _ in range(40)]
row_zero = []
for c in range(40):
    if c == 0:
        row_zero.append('@')
    elif c <= 10:
        row_zero.append('s')
    else:
        row_zero.append('.')
carved[0] = ''.join(row_zero)
for r in range(1, 40):
    row = list(carved[r])
    row[12] = '.'
    carved[r] = ''.join(row)
carved[39] = "." * 39 + "x"

suite.add_many("14_extreme", [
    one(40, 40, 20, all_spiked),
    one(40, 40, 20, carved),
])

suite.add("15_envelope", "no_final_newline", "3 3 2\n#@#\n#s#\n#x#", raw=True)
suite.add("15_envelope", "trailing_spaces", "3 3 2  \n#@#  \n#s#\n#x#\n", raw=True)
suite.add("15_envelope", "leading_zeros", "03 003 02\n#@#\n#s#\n#x#\n", raw=True)
suite.add("15_envelope", "crlf", "4 4 3\r\n####\r\n@.s#\r\n##.#\r\n#xs#\r\n", raw=True)

deep_snake = [list(row) for row in snake(40, 40)]
for c in range(1, 11):
    deep_snake[2][c] = 's'
deep_snake[0][0] = '@'
deep_snake[39][0] = 'x'
deep_snake = [''.join(row) for row in deep_snake]
suite.add("16_recursion", "deep_chain", one(40, 40, 20, deep_snake))

memory_grid = blank(40, 40)
for r in range(40):
    memory_grid[r] = 's' * 40
put(memory_grid, 20, 20, '@')
put(memory_grid, 0, 0, 'x')
suite.add("17_memory", "full_table", one(40, 40, 0, memory_grid))

suite.skip("18_precision", "distances are exact small integers and the algorithm does no rounding")
suite.skip("19_collision", "the search uses a plain deque over grid cells with no hashing")

trap = blank(5, 9)
trap[1] = ".#######."
trap[2] = "@ss....x."
trap[3] = ".#######."
suite.add("20_heuristic_trap", "spike_shortcut", one(5, 9, 3, trap))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
