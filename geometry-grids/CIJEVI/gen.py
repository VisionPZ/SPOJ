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

UP, RIGHT, DOWN, LEFT = 0, 1, 2, 3
DR = (-1, 0, 1, 0)
DC = (0, 1, 0, -1)
OPP = (2, 3, 0, 1)
TYPES = {5: '|', 10: '-', 15: '+', 6: '1', 3: '2', 9: '3', 12: '4'}
MASKS = {v: k for k, v in TYPES.items()}
ALL_TYPES = "|-+1234"

SAMPLES = [
    ("3 7\n.......\n.M-.-Z.\n.......\n", "2 4 -\n"),
    ("3 5\n..1-M\n1-+..\nZ.23.\n", "2 4 4\n"),
    ("6 10\nZ.1----4..\n|.|....|..\n|..14..M..\n2-+++4....\n..2323....\n..........\n",
     "3 3 |\n"),
]


def parse(text):
    tokens = text.split()
    rows, cols = int(tokens[0]), int(tokens[1])
    return rows, cols, tokens[2:2 + rows]


def mask_at(grid, r, c):
    if 0 <= r < len(grid) and 0 <= c < len(grid[0]):
        return MASKS.get(grid[r][c], 0)
    return 0


def locate(grid, ch):
    for r, row in enumerate(grid):
        c = row.find(ch)
        if c >= 0:
            return r, c
    raise ValueError(ch)


def walk(grid, start):
    rows, cols = len(grid), len(grid[0])
    found = [d for d in range(4) if mask_at(grid, start[0] + DR[d], start[1] + DC[d])]
    if len(found) != 1:
        return None
    d = found[0]
    r, c = start[0] + DR[d], start[1] + DC[d]
    entry = OPP[d]
    for _ in range(4 * rows * cols + 8):
        mask = mask_at(grid, r, c)
        if not mask & (1 << entry):
            return None
        if mask == 15:
            exit_dir = OPP[entry]
        else:
            other = mask & ~(1 << entry)
            if other == 0 or other & (other - 1):
                return None
            exit_dir = other.bit_length() - 1
        nr, nc = r + DR[exit_dir], c + DC[exit_dir]
        if not (0 <= nr < rows and 0 <= nc < cols):
            return None
        if grid[nr][nc] in 'MZ':
            return None
        if mask_at(grid, nr, nc) == 0:
            return nr, nc, exit_dir
        r, c, entry = nr, nc, OPP[exit_dir]
    return None


def complete(grid, m, z):
    rows, cols = len(grid), len(grid[0])
    total = sum(bin(mask_at(grid, r, c)).count('1')
                for r in range(rows) for c in range(cols))
    found = [d for d in range(4) if mask_at(grid, m[0] + DR[d], m[1] + DC[d])]
    if len(found) != 1:
        return False
    d = found[0]
    r, c = m[0] + DR[d], m[1] + DC[d]
    entry = OPP[d]
    used = {}
    count = 0
    for _ in range(4 * rows * cols + 8):
        mask = mask_at(grid, r, c)
        if not mask & (1 << entry):
            return False
        if used.get((r, c), 0) & (1 << entry):
            return False
        used[(r, c)] = used.get((r, c), 0) | (1 << entry)
        count += 1
        if mask == 15:
            exit_dir = OPP[entry]
        else:
            other = mask & ~(1 << entry)
            if other == 0 or other & (other - 1):
                return False
            exit_dir = other.bit_length() - 1
        if used[(r, c)] & (1 << exit_dir):
            return False
        used[(r, c)] |= 1 << exit_dir
        count += 1
        nr, nc = r + DR[exit_dir], c + DC[exit_dir]
        if not (0 <= nr < rows and 0 <= nc < cols):
            return False
        if (nr, nc) == z:
            return count == total
        if mask_at(grid, nr, nc) == 0:
            return False
        r, c, entry = nr, nc, OPP[exit_dir]
    return False


def solve(grid):
    rows, cols = len(grid), len(grid[0])
    m, z = locate(grid, 'M'), locate(grid, 'Z')
    a, b = walk(grid, m), walk(grid, z)
    if a is None or b is None or (a[0], a[1]) != (b[0], b[1]):
        return None
    pr, pc = a[0], a[1]
    if not (0 <= pr < rows and 0 <= pc < cols) or grid[pr][pc] != '.':
        return None
    found = []
    for t in ALL_TYPES:
        g = [row[:pc] + t + row[pc + 1:] if r == pr else row
             for r, row in enumerate(grid)]
        if complete(g, m, z):
            found.append((pr, pc, t))
    return found[0] if len(found) == 1 else None


def brute(grid):
    rows, cols = len(grid), len(grid[0])
    m, z = locate(grid, 'M'), locate(grid, 'Z')
    out = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != '.':
                continue
            for t in ALL_TYPES:
                g = [row[:c] + t + row[c + 1:] if i == r else row
                     for i, row in enumerate(grid)]
                if complete(g, m, z):
                    out.append((r, c, t))
    return out


def oracle(text):
    rows, cols, grid = parse(text)
    answer = solve(grid)
    assert answer is not None, text
    r, c, t = answer
    return f"{r + 1} {c + 1} {t}\n"


for sample, expected in SAMPLES:
    assert oracle(sample) == expected, (sample, oracle(sample), expected)


def document(grid):
    return f"{len(grid)} {len(grid[0])}\n" + "\n".join(grid) + "\n"


def direction(a, b):
    for d in range(4):
        if (a[0] + DR[d], a[1] + DC[d]) == b:
            return d
    raise ValueError((a, b))


def path_puzzle(rows, cols, path, m, z, erase):
    grid = [['.'] * cols for _ in range(rows)]
    grid[m[0]][m[1]] = 'M'
    grid[z[0]][z[1]] = 'Z'
    stops = [m] + path + [z]
    for i, cell in enumerate(path):
        mask = (1 << direction(cell, stops[i])) | (1 << direction(cell, stops[i + 2]))
        grid[cell[0]][cell[1]] = TYPES[mask]
    erased = path[erase]
    erased_type = grid[erased[0]][erased[1]]
    grid[erased[0]][erased[1]] = '.'
    rows_text = [''.join(row) for row in grid]
    answer = solve(rows_text)
    assert answer == (erased[0], erased[1], erased_type), (answer, erased, erased_type)
    if rows * cols <= 42:
        assert brute(rows_text) == [answer]
    return rows_text


def snake_path(rows, cols):
    path = []
    for r in range(rows):
        if r == 0:
            span = range(1, cols)
        elif r == rows - 1:
            span = range(0, cols - 1)
        elif r % 2 == 1:
            span = range(cols - 1, -1, -1)
        else:
            span = range(0, cols)
        for c in span:
            path.append((r, c))
    return path


def box_snake(r0, c0, height, width):
    path = []
    for i in range(height):
        r = r0 + i
        if i % 2 == 0:
            span = range(c0, c0 + width)
        else:
            span = range(c0 + width - 1, c0 - 1, -1)
        for c in span:
            path.append((r, c))
    return path


def box_puzzle(rows, cols, r0, c0, height, width, erase):
    assert height % 2 == 1
    path = box_snake(r0, c0, height, width)
    m = (r0 - 1, c0)
    z = (r0 + height, c0 + width - 1)
    assert 0 <= m[0] and z[0] < rows and z[1] < cols
    return path_puzzle(rows, cols, path, m, z, erase)


def ring_path():
    path = [(1, c) for c in range(1, 6)]
    path += [(r, 5) for r in range(2, 6)]
    path += [(5, c) for c in range(4, 0, -1)]
    path += [(r, 1) for r in range(4, 1, -1)]
    return path


def handcrafted(rows, expected):
    answer = solve(rows)
    assert answer == expected, (answer, expected)
    return rows


CROSS_A = handcrafted([
    ".....",
    "..1-4",
    "M-.-3",
    ".13..",
    ".Z...",
], (2, 2, '+'))

CROSS_B = handcrafted([
    ".1-4.",
    ".2424",
    "M-.-3",
    ".13..",
    ".Z...",
], (2, 2, '+'))


CROSS_C = handcrafted([
    ".....",
    "1-4..",
    "2-.-M",
    "..24.",
    "...Z.",
], (2, 2, '+'))


def corner_grid():
    grid = [['.'] * 25 for _ in range(25)]
    grid[24][21] = 'M'
    grid[24][22] = '-'
    grid[24][23] = '-'
    grid[24][24] = '.'
    grid[23][24] = '|'
    grid[22][24] = '|'
    grid[21][24] = 'Z'
    return [''.join(row) for row in grid]


def edge_grid():
    grid = [['.'] * 25 for _ in range(25)]
    grid[24][20] = 'M'
    grid[24][21] = '-'
    grid[24][22] = '-'
    grid[24][23] = '.'
    grid[24][24] = '3'
    grid[23][24] = '|'
    grid[22][24] = '|'
    grid[21][24] = 'Z'
    return [''.join(row) for row in grid]


def extreme_grid():
    grid = [['.'] * 25 for _ in range(25)]
    grid[12][10] = 'M'
    grid[12][11] = '-'
    grid[12][12] = '.'
    grid[12][13] = '-'
    grid[12][14] = '3'
    grid[11][14] = '4'
    grid[11][13] = '-'
    grid[11][12] = '1'
    grid[13][12] = '|'
    grid[14][12] = '3'
    grid[14][11] = '-'
    grid[14][10] = 'Z'
    return [''.join(row) for row in grid]


def random_walk_puzzle(rng, rows, cols, allow_cross):
    cells = [(r, c) for r in range(rows) for c in range(cols)]
    budget = [2000]
    for _attempt in range(30):
        m = rng.choice(cells)
        starters = [(m[0] + DR[d], m[1] + DC[d]) for d in range(4)
                    if 0 <= m[0] + DR[d] < rows and 0 <= m[1] + DC[d] < cols]
        if not starters:
            continue
        start = rng.choice(starters)
        target = rng.randint(3, min(rows * cols - 2, 16))

        def adjacent_to(cell, point):
            return abs(cell[0] - point[0]) + abs(cell[1] - point[1]) == 1

        stubs = {}
        order = []

        def pick_z(cur):
            options = []
            for d in range(4):
                zr, zc = cur[0] + DR[d], cur[1] + DC[d]
                if not (0 <= zr < rows and 0 <= zc < cols):
                    continue
                z = (zr, zc)
                if z in stubs or z == m or adjacent_to(z, m):
                    continue
                if any(nb in stubs and nb != cur
                       for nb in ((zr + DR[k], zc + DC[k]) for k in range(4))):
                    continue
                options.append(z)
            return rng.choice(options) if options else None

        def dfs(cur, entry, depth):
            budget[0] -= 1
            if budget[0] < 0:
                return None
            if depth >= target and stubs[cur] != 15:
                z = pick_z(cur)
                if z is not None:
                    exit_z = direction(cur, z)
                    if exit_z != entry:
                        stubs[cur] |= 1 << exit_z
                        return z
            if stubs[cur] == 15:
                options = [OPP[entry]]
            else:
                options = [d for d in range(4) if d != entry]
            rng.shuffle(options)
            for exit_dir in options:
                nr, nc = cur[0] + DR[exit_dir], cur[1] + DC[exit_dir]
                if not (0 <= nr < rows and 0 <= nc < cols):
                    continue
                nxt = (nr, nc)
                if nxt == m or stubs[cur] & (1 << exit_dir):
                    continue
                ent = OPP[exit_dir]
                if nxt in stubs:
                    if not allow_cross:
                        continue
                    existing = stubs[nxt]
                    if existing not in (5, 10):
                        continue
                    if existing != ((1 << ((ent + 1) % 4)) | (1 << ((ent + 3) % 4))):
                        continue
                    stubs[cur] |= 1 << exit_dir
                    stubs[nxt] |= (1 << ent) | (1 << OPP[ent])
                    order.append(nxt)
                    result = dfs(nxt, ent, depth + 1)
                    if result is not None:
                        return result
                    order.pop()
                    stubs[nxt] = existing
                    stubs[cur] &= ~(1 << exit_dir)
                else:
                    if adjacent_to(nxt, m):
                        continue
                    stubs[cur] |= 1 << exit_dir
                    stubs[nxt] = 1 << ent
                    order.append(nxt)
                    result = dfs(nxt, ent, depth + 1)
                    if result is not None:
                        return result
                    order.pop()
                    del stubs[nxt]
                    stubs[cur] &= ~(1 << exit_dir)
            return None

        d0 = direction(start, m)
        stubs[start] = 1 << d0
        order.append(start)
        z = dfs(start, d0, 1)
        if z is None:
            continue
        grid = [['.'] * cols for _ in range(rows)]
        grid[m[0]][m[1]] = 'M'
        grid[z[0]][z[1]] = 'Z'
        for cell, mask in stubs.items():
            grid[cell[0]][cell[1]] = TYPES[mask]
        candidates = list(dict.fromkeys(order[1:-1]))
        rng.shuffle(candidates)
        for cell in candidates:
            erased = grid[cell[0]][cell[1]]
            grid[cell[0]][cell[1]] = '.'
            rows_text = [''.join(row) for row in grid]
            answer = solve(rows_text)
            if answer == (cell[0], cell[1], erased):
                return rows_text
            grid[cell[0]][cell[1]] = erased
    return None


FALLBACKS = [0]


def fallback_puzzle():
    index = FALLBACKS[0]
    FALLBACKS[0] += 1
    assert index < 13
    length = 10 + index
    return ['M' + '-' * 5 + '.' + '-' * (length - 6) + 'Z']


def random_block(rng, count):
    for _ in range(count):
        rows = rng.choice((3, 4, 5, 6, 7, 8, 5, 6))
        cols = rng.choice((3, 4, 5, 6, 7, 8, 6, 7))
        puzzle = random_walk_puzzle(rng, rows, cols, rng.random() < 0.6)
        if puzzle is None:
            continue
        answer = solve(puzzle)
        assert answer is not None
        if rows * cols <= 42:
            assert brute(puzzle) == [answer], puzzle
        return document(puzzle)
    return document(fallback_puzzle())


def exhaustive_blocks():
    for length in range(3, 10):
        for erased in range(1, length - 1):
            cells = ['-'] * length
            cells[erased] = '.'
            grid = ['M' + ''.join(cells) + 'Z']
            if solve(grid) is None:
                continue
            yield f"n{length:02d}e{erased:02d}", document(grid)


snake_max = box_puzzle(25, 25, 1, 1, 23, 23, 300)
MAX_INPUT = document(snake_max)
assert len(MAX_INPUT.encode()) == 656
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document(corner_grid())
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "25 25 3\n"

suite = Suite("CIJEVI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode()),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode()))

for index, (sample, _expected) in enumerate(SAMPLES):
    suite.add("01_sample", f"s{index + 1}", sample)

suite.add_many("02_tiny", [
    "3 3\nM4.\n...\n.2Z\n",
    "5 1\nM\n|\n.\n|\nZ\n",
])

suite.add_many("03_boundary", [
    document(['M' + '-' * 11 + '.' + '-' * 11 + 'Z']),
    document(['M'] + ['|'] * 11 + ['.'] + ['|'] * 11 + ['Z']),
    document(box_puzzle(25, 2, 1, 0, 23, 2, 10)),
])

for rows, cols, height, width, erase in ((12, 12, 9, 10, 44), (10, 10, 7, 7, 24),
                                        (8, 14, 5, 12, 30)):
    suite.add("04_structured", f"box{height}x{width}",
              document(box_puzzle(rows, cols, 1, 1, height, width, erase)))
suite.add("04_structured", "ring",
          document(path_puzzle(7, 7, ring_path(), (0, 1), (2, 0), 8)))

suite.add_many("05_adversarial", [
    document(CROSS_A),
    document(CROSS_B),
])

suite.random_cases(random_block, seeds=32, per_seed=20)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "snake25", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "corner", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    ("crlf", "3 7\r\n.......\r\n.M-.-Z.\r\n.......\r\n", ""),
    ("spaces", "3 5 \n..1-M  \n1-+..\nZ.23. \n", ""),
    ("tabs", "6\t10\nZ.1----4..\n|.|....|..\n|..14..M..\n2-+++4....\n..2323....\n..........\n", ""),
])

suite.add_many("11_state", [
    ("swap", "3 7\n.......\n.Z-.-M.\n.......\n", ""),
    ("rot180", "3 5\n.14.Z\n..+-3\nM-3..\n", ""),
])

suite.add("12_numeric", "edge25", document(edge_grid()))

suite.add("13_long_run", "snake25b", document(box_puzzle(25, 25, 1, 1, 23, 23, 450)))

suite.add("14_extreme", "plus25", document(extreme_grid()))

suite.add("15_envelope", "no_final_newline", "3 7\n.......\n.M-.-Z.\n.......", raw=True)
suite.add("15_envelope", "leading_blank", "\n\n3 7\n.......\n.M-.-Z.\n.......\n")

suite.add("20_heuristic_trap", "cross_c", document(CROSS_C))

for cls, reason in (
    ("16_recursion", "the trail walk is an iterative loop bounded by the 25x25 grid, so there is no recursion"),
    ("17_memory", "the only allocation is a 26x27 character grid plus a 26x26 stub map"),
    ("18_precision", "the solution uses integer indices only, with no floating point arithmetic at all"),
    ("19_collision", "no hashing or keyed lookup is used, only fixed-size arrays and plain grid scans"),
):
    suite.skip(cls, reason)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
