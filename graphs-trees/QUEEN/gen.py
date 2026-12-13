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

SAMPLE = "3\n3 3\nS..\n...\n..F\n3 3\nS..\nXX.\nF..\n3 3\nS..\nXXX\n..F\n"


def bfs(n, m, rows, start, finish):
    dist = [[-1] * m for _ in range(n)]
    dist[start[0]][start[1]] = 0
    queue = deque([start])
    while queue:
        i, j = queue.popleft()
        d = dist[i][j]
        if (i, j) == finish:
            return d
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                x, y = i + di, j + dj
                while 0 <= x < n and 0 <= y < m and rows[x][y] != 'X':
                    if dist[x][y] < 0:
                        dist[x][y] = d + 1
                        queue.append((x, y))
                    x += di
                    y += dj
    return -1


def solve(n, m, rows):
    si = sj = fi = fj = -1
    has_x = False
    for i, row in enumerate(rows):
        if 'X' in row:
            has_x = True
        j = row.find('S')
        if j >= 0:
            si, sj = i, j
        j = row.find('F')
        if j >= 0:
            fi, fj = i, j
    if (si, sj) == (fi, fj):
        return 0
    aligned = si == fi or sj == fj or abs(si - fi) == abs(sj - fj)
    if aligned:
        di = (fi > si) - (fi < si)
        dj = (fj > sj) - (fj < sj)
        i, j = si + di, sj + dj
        while (i, j) != (fi, fj):
            if rows[i][j] == 'X':
                break
            i += di
            j += dj
        else:
            return 1
    if not has_x:
        return 2
    return bfs(n, m, rows, (si, sj), (fi, fj))


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        rows = tokens[position:position + n]
        position += n
        lines.append(str(solve(n, m, rows)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n3\n-1\n"


def document(boards):
    parts = [str(len(boards)) + "\n"]
    for n, m, rows in boards:
        parts.append(f"{n} {m}\n")
        for row in rows:
            parts.append(row + "\n")
    return "".join(parts)


def open_board(n, m, s, f):
    rows = []
    for i in range(n):
        if i == s[0] or i == f[0]:
            row = ['.'] * m
            if i == s[0]:
                row[s[1]] = 'S'
            if i == f[0]:
                row[f[1]] = 'F'
            rows.append(''.join(row))
        else:
            rows.append('.' * m)
    return (n, m, rows)


def pattern_board(n, m, wall, s, f):
    grid = [['X' if wall(i, j) else '.' for j in range(m)] for i in range(n)]
    grid[s[0]][s[1]] = 'S'
    grid[f[0]][f[1]] = 'F'
    return (n, m, [''.join(row) for row in grid])


def random_board(rng, n, m, density):
    grid = [['X' if rng.random() < density else '.' for _ in range(m)] for _ in range(n)]
    s = (rng.randrange(n), rng.randrange(m))
    f = (rng.randrange(n), rng.randrange(m))
    while f == s:
        f = (rng.randrange(n), rng.randrange(m))
    grid[s[0]][s[1]] = 'S'
    grid[f[0]][f[1]] = 'F'
    return (n, m, [''.join(row) for row in grid])


MAX_INPUT = document([open_board(1000, 1000, (i, 0), (i, 1)) for i in range(30)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(2, 3, ["SXX", "XXF"])] * 30)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("QUEEN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([open_board(2, 2, (0, 0), (0, 1))]),
    document([open_board(2, 2, (0, 0), (1, 1))]),
    document([(2, 2, ["SX", "XF"])]),
    document([(2, 2, ["S.", "XF"]), (2, 3, ["S..", "..F"])]),
])
suite.add_many("03_boundary", [
    document([open_board(2, 1000, (0, 0), (1, 999))]),
    document([open_board(1000, 2, (0, 0), (999, 1))]),
    document([open_board(1000, 1000, (0, 0), (999, 0))]),
])
suite.add_many("04_structured", [
    document([pattern_board(40, 40, lambda i, j: j % 5 == 0, (0, 1), (39, 39))]),
    document([pattern_board(40, 40, lambda i, j: i % 5 == 0, (1, 0), (39, 39))]),
    document([pattern_board(40, 40, lambda i, j: (i + j) % 2 == 0, (0, 1), (39, 38))]),
    document([pattern_board(40, 40, lambda i, j: (i - j) % 7 == 0, (0, 1), (39, 38))]),
    document([open_board(100, 100, (0, 0), (100 - 1, 100 - 1))]),
])
suite.add_many("05_adversarial", [
    document([pattern_board(61, 61, lambda i, j: j % 4 == 0 and i % 8 != 0, (1, 1), (59, 59))]),
    document([pattern_board(61, 61, lambda i, j: min(i, j, 60 - i, 60 - j) % 6 == 3, (0, 1), (59, 58))]),
    document([pattern_board(81, 81, lambda i, j: (i % 6 == 0 and j != 80) or (j % 6 == 0 and i % 6 != 0 and i != 0), (1, 1), (79, 79))]),
])
suite.random_cases(lambda rng, _count: document([
    random_board(rng, rng.randint(2, 20), rng.randint(2, 20),
                 rng.choice([0.0, 0.1, 0.2, 0.35]))
    for _ in range(rng.randint(3, 8))]), seeds=32, per_seed=6)


def exhaustive_blocks():
    boards = []
    for si in range(2):
        for sj in range(2):
            for fi in range(2):
                for fj in range(2):
                    if (si, sj) == (fi, fj):
                        continue
                    others = [(i, j) for i in range(2) for j in range(2)
                              if (i, j) not in ((si, sj), (fi, fj))]
                    for mask in range(4):
                        grid = [['.'] * 2 for _ in range(2)]
                        for index, (i, j) in enumerate(others):
                            if mask >> index & 1:
                                grid[i][j] = 'X'
                        grid[si][sj] = 'S'
                        grid[fi][fj] = 'F'
                        boards.append((2, 2, [''.join(grid[0]), ''.join(grid[1])]))
    for index in range(0, len(boards), 8):
        yield f"g{index:03d}", document(boards[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_max_boards", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thirty_unreachable", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "\n2\n\n3  3\nS..\n\n...\n..F\n\n3 3\nS..\nXX.\nF..\n\n",
    "2\r\n3 3\r\nS..\r\n...\r\n..F\r\n3 3\r\nS..\r\nXX.\r\nF..\r\n",
    "1\n3\t3\nS..\n...\n..F\n",
    "1\n03 03\nS..\n...\n..F\n",
])
suite.add_many("11_state", [
    document([open_board(3, 3, (0, 0), (2, 2)), open_board(3, 3, (0, 2), (2, 0))]),
    document([open_board(3, 3, (0, 2), (2, 0)), open_board(3, 3, (0, 0), (2, 2))]),
])
suite.add_many("12_numeric", [
    document([open_board(1000, 1000, (0, 0), (999, 999))]),
    document([open_board(1000, 1000, (0, 0), (999, 998))]),
    document([open_board(1000, 1000, (0, 999), (999, 0))]),
    document([open_board(1000, 2, (0, 1), (999, 0))]),
])
suite.add("13_long_run", "ten_max_boards",
          document([open_board(1000, 1000, (i, 500), (i, 501)) for i in range(10)]))
generator = random.Random(20261213)
suite.add("14_extreme", "thirty_dense_boards", document([
    random_board(generator, 60, 60, 0.3) for _ in range(30)]))
suite.add("15_envelope", "no_final_newline", "1\n3 3\nS..\n...\n..F", raw=True)
suite.add("15_envelope", "tabs_and_crlf", "1\n3\t3\r\nS..\r\n...\r\n..F\r\n")
suite.add("15_envelope", "trailing_spaces", "1 \n3 3 \nS.. \n... \n..F \n")
suite.skip("16_recursion", "the breadth-first search is iterative, so no recursion depth exists")
suite.skip("17_memory", "the board is a flat byte grid, at most one megabyte per test")
suite.skip("18_precision", "all distances are small integers, so no rounding can occur")
suite.skip("19_collision", "no hashing or key clustering is used anywhere in the algorithm")
suite.add("20_heuristic_trap", "corridor_detour", document([
    (9, 9, [
        "S.X......",
        ".X.X.....",
        "..X.X....",
        "...X.X...",
        "....X.X..",
        ".....X.X.",
        "......X.X",
        ".......X.",
        "........F",
    ])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
