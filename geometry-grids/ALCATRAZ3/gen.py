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

SAMPLE = "5 5\n14\n1 2\n...**\n*...*\n*....\n.*...\n.*..*\n"

STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def document(n, m, k, sr, sc, rows):
    return f"{n} {m}\n{k}\n{sr} {sc}\n" + "\n".join(rows) + "\n"


def open_grid(n, m):
    return ["." * m for _ in range(n)]


def ring(n, m):
    rows = []
    for r in range(n):
        line = []
        for c in range(m):
            line.append("." if r in (0, n - 1) or c in (0, m - 1) else "*")
        rows.append("".join(line))
    return rows


def snake(n, m):
    rows = [["*"] * m for _ in range(n)]
    for r in range(n):
        if r % 2 == 0:
            for c in range(m):
                rows[r][c] = "."
        else:
            rows[r][m - 1 if r % 4 == 1 else 0] = "."
    return ["".join(row) for row in rows]


def column_snake(n, m):
    rows = [["*"] * m for _ in range(n)]
    for c in range(m):
        if c % 2 == 0:
            for r in range(n):
                rows[r][c] = "."
        else:
            rows[n - 1 if c % 4 == 1 else 0][c] = "."
    return ["".join(row) for row in rows]


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    k = int(tokens[2])
    sr = int(tokens[3]) - 1
    sc = int(tokens[4]) - 1
    grid = list(tokens[5:5 + n])
    if not (0 <= sr < n and 0 <= sc < m):
        return "NO\n"
    grid[sr] = grid[sr][:sc] + "." + grid[sr][sc + 1:]
    if k <= 0:
        return "YES\n"
    if k > sum(1 for row in grid for ch in row if ch != "*"):
        return "NO\n"
    seen = [[False] * m for _ in range(n)]
    seen[sr][sc] = True
    stack = [(sr, sc, 0, 0)]
    while stack:
        r, c, depth, direction = stack[-1]
        if direction == 4:
            stack.pop()
            seen[r][c] = False
            continue
        stack[-1] = (r, c, depth, direction + 1)
        nr = r + STEPS[direction][0]
        nc = c + STEPS[direction][1]
        if not (0 <= nr < n and 0 <= nc < m):
            continue
        if nr == sr and nc == sc:
            if depth + 1 >= k:
                return "YES\n"
        elif grid[nr][nc] != "*" and not seen[nr][nc]:
            seen[nr][nc] = True
            stack.append((nr, nc, depth + 1, 0))
    return "NO\n"


assert oracle(SAMPLE) == "YES\n"


def random_block(rng, per_seed):
    n = rng.randint(2, 6)
    m = rng.randint(2, 6)
    density = rng.choice([0.0, 0.1, 0.2, 0.3, 0.5])
    rows = ["".join("*" if rng.random() < density else "." for _ in range(m))
            for _ in range(n)]
    sr = rng.randint(1, n)
    sc = rng.randint(1, m)
    k = rng.choice([0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16])
    return document(n, m, k, sr, sc, rows)


MAX_INPUT = document(100, 100, 4, 50, 50, open_grid(100, 100))
MAX_OUTPUT = "YES\n"

suite = Suite("ALCATRAZ3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, 1, 0, 1, 1, ["."]),
    document(1, 1, 1, 1, 1, ["."]),
    document(1, 1, 0, 1, 1, ["*"]),
    document(1, 2, 2, 1, 1, [".."]),
    document(2, 2, 4, 1, 1, ["..", ".."]),
    document(2, 2, 5, 1, 1, ["..", ".."]),
    document(2, 2, 2, 2, 2, ["..", ".*"]),
    document(3, 3, 8, 2, 2, open_grid(3, 3)),
    document(3, 3, 9, 2, 2, open_grid(3, 3)),
])
suite.add_many("03_boundary", [
    document(100, 1, 2, 1, 1, ["."] * 100),
    document(1, 100, 2, 1, 1, ["." * 100]),
    document(2, 20, 40, 1, 1, open_grid(2, 20)),
    document(2, 20, 41, 1, 1, open_grid(2, 20)),
])
suite.add("03_boundary", "corner_short_cycle", document(100, 100, 4, 1, 1, open_grid(100, 100)),
          expected="YES\n")
suite.add("03_boundary", "far_corner_short_cycle", document(100, 100, 4, 100, 100, open_grid(100, 100)),
          expected="YES\n")
suite.add_many("04_structured", [
    document(6, 6, 8, 3, 3, ["".join("." if (r + c) % 2 == 0 else "*"
                                   for c in range(6)) for r in range(6)]),
    document(7, 7, 0, 4, 4, open_grid(7, 7)),
    document(5, 5, 4, 1, 1, ["*" * 5] * 2 + ["..*.."] + ["*" * 5] * 2),
])
suite.add("04_structured", "open_short", document(10, 10, 4, 5, 5, open_grid(10, 10)),
          expected="YES\n")
suite.add("04_structured", "open_border_cycle", document(10, 10, 20, 1, 1, open_grid(10, 10)),
          expected="YES\n")
suite.add_many("05_adversarial", [
    document(12, 12, 24, 1, 1, [
        "............",
        ".**********.",
        ".*........*.",
        ".*.******.*.",
        ".*.*....*.*.",
        ".*.*.**.*.*.",
        ".*.*.**.*.*.",
        ".*.*....*.*.",
        ".*.******.*.",
        ".*........*.",
        ".**********.",
        "............",
    ]),
    document(20, 20, 40, 10, 10, [
        "".join("." if (r // 2 + c // 2) % 2 == 0 else "*" for c in range(20))
        for r in range(20)
    ]),
])
suite.random_cases(random_block, seeds=32, per_seed=20)
suite.add("08_max_input", "open_max", MAX_INPUT, expected="YES\n")
suite.add_many("10_format", [
    " 5   5 \n\t14\n 1  2 \n...**\n*...*\n*....\n.*...\n.*..*\n",
    "5 5\r\n14\r\n1 2\r\n...**\r\n*...*\r\n*....\r\n.*...\r\n.*..*\r\n",
])
suite.add_many("11_state", [
    document(5, 11, 12, 1, 1, [
        ".....*.....",
        ".***.*.***.",
        ".*.*.*.*.*.",
        ".***.*.***.",
        ".....*.....",
    ]),
    document(5, 11, 12, 1, 7, [
        ".....*.....",
        ".***.*.***.",
        ".*.*.*.*.*.",
        ".***.*.***.",
        ".....*.....",
    ]),
])
suite.add_many("12_numeric", [
    document(100, 100, 2147483647, 50, 50, ring(100, 100)),
    document(100, 100, 1000000000000000000, 50, 50, ring(100, 100)),
    document(3, 3, 8, 1, 1, open_grid(3, 3)),
])
suite.add_many("13_long_run", [
    document(100, 100, 5050, 1, 1, snake(100, 100)),
])
suite.add_many("14_extreme", [
    document(100, 100, 396, 1, 1, ring(100, 100)),
])
suite.add("14_extreme", "open_long_cycle", document(100, 100, 200, 1, 1, open_grid(100, 100)),
          expected="YES\n")
suite.add_many("15_envelope", [
    document(2, 3, 6, 1, 1, ["...", "..."]),
    document(4, 4, 8, 2, 2, open_grid(4, 4)),
])
suite.add("15_envelope", "no_final_newline", "2 3\n6\n1 1\n...\n...", raw=True)
suite.add("16_recursion", "column_snake_chain",
          document(100, 100, 5000, 1, 1, column_snake(100, 100)))
suite.skip("17_memory", "the whole state is a 10000 cell visited bitmap and the call stack")
suite.skip("18_precision", "all arithmetic is exact integer counting of moves and cells")
suite.skip("19_collision", "the search uses no hashing, sets or keyed containers at all")
suite.add("20_heuristic_trap", "spur_before_cycle", document(11, 11, 4, 6, 6, [
    "*****.*****",
    "*****.*****",
    "*****.*****",
    "*****.*****",
    "*****.*****",
    "*****..****",
    "*****..****",
    "*****.*****",
    "*****.*****",
    "*****.*****",
    "*****.*****",
]))


def exhaustive_blocks():
    for mask in range(16):
        rows = []
        for r in range(2):
            rows.append("".join("*" if mask >> (r * 2 + c) & 1 else "."
                                for c in range(2)))
        for k in (3, 6):
            yield f"m{mask:02d}k{k}", document(2, 2, k, 1, 1, rows)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("09_max_output", "ring_yes", document(100, 100, 394, 1, 1, ring(100, 100)))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
