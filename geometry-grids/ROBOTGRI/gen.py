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

MOD = (1 << 31) - 1
SAMPLE = ".....\n#..#.\n#..#.\n...#.\n.....\n"


def parse(text):
    tokens = text.split()
    if not tokens:
        return 0, []
    first = tokens[0]
    if first.isdigit():
        n = int(first)
        return n, tokens[1:1 + n]
    return len(tokens), tokens


def reachable_four(rows):
    n = len(rows)
    if n == 0 or rows[0][0] != '.':
        return False
    seen = [[False] * n for _ in range(n)]
    seen[0][0] = True
    queue = deque([(0, 0)])
    while queue:
        x, y = queue.popleft()
        if x == n - 1 and y == n - 1:
            return True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and not seen[nx][ny] and rows[nx][ny] == '.':
                seen[nx][ny] = True
                queue.append((nx, ny))
    return False


def oracle(text):
    n, rows = parse(text)
    if n <= 0 or len(rows) < n:
        return ""
    dp = [0] * n
    for i in range(n):
        for j in range(n):
            if rows[i][j] != '.':
                dp[j] = 0
            elif i == 0 and j == 0:
                dp[j] = 1
            else:
                up = dp[j] if i > 0 else 0
                left = dp[j - 1] if j > 0 else 0
                dp[j] = up + left
    count = dp[n - 1]
    if count > 0:
        return f"{count % MOD}\n"
    if reachable_four(rows):
        return "THE GAME IS A LIE\n"
    return "INCONCEIVABLE\n"


assert oracle(SAMPLE) == "6\n"


def document(rows):
    return f"{len(rows)}\n" + "\n".join(rows) + "\n"


def lie_grids(seed, count):
    rng = random.Random(seed)
    found = []
    seen = set()
    while len(found) < count:
        n = rng.randint(4, 7)
        density = rng.uniform(0.2, 0.45)
        rows = [["#" if rng.random() < density else "." for _ in range(n)] for _ in range(n)]
        rows[0][0] = "."
        rows[n - 1][n - 1] = "."
        rows = ["".join(row) for row in rows]
        text = document(rows)
        if text in seen:
            continue
        if oracle(text) == "THE GAME IS A LIE\n":
            seen.add(text)
            found.append(rows)
    return found


LIES = lie_grids(20261213, 3)
SNAKE = []
for i in range(1000):
    if i % 2 == 0:
        SNAKE.append("." * 1000)
    elif (i // 2) % 2 == 0:
        SNAKE.append("#" * 999 + ".")
    else:
        SNAKE.append("." + "#" * 999)

MAX_INPUT = document(["." * 1000] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(LIES[0])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "THE GAME IS A LIE\n"


def random_document(rng, count):
    n = rng.choice((5, 10, 30, 60, 120, 250))
    density = rng.choice((0.05, 0.15, 0.3, 0.5))
    rows = [["#" if rng.random() < density else "." for _ in range(n)] for _ in range(n)]
    rows[0][0] = "."
    rows[n - 1][n - 1] = "."
    return document(["".join(row) for row in rows])


suite = Suite("ROBOTGRI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["..", ".."]),
    document([".#", ".."]),
    document(["..", "#."]),
    document([".#", "#."]),
])
suite.add_many("03_boundary", [
    document(["...", "...", "..."]),
    document(["." * 1000, "#" + "." * 999] + ["." * 1000] * 998),
    document([".#" + "." * 998] + ["." * 1000] * 999),
    document(["." * 1000] + ["." * 999 + "#"] + ["." * 1000] * 998),
])
suite.add_many("04_structured", [
    document(["." * 64] * 64),
    document(["".join("." if (i + j) % 2 == 0 else "#" for j in range(64)) for i in range(64)]),
    document(["".join("." if j >= i else "#" for j in range(200)) for i in range(200)]),
    document(["".join("." if j <= i else "#" for j in range(200)) for i in range(200)]),
])
suite.add_many("05_adversarial", [
    document(LIES[1]),
    document([".#..", "#...", "....", "...."]),
    document(["." + "#" * 999] + ["." * 1000] * 999),
    document(["." * 500 + "#" * 500] + ["." * 1000] * 999),
])
suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    spots = [(0, 1), (1, 0), (1, 1), (1, 2), (2, 1)]
    for mask in range(1, 1 << 5):
        rows = [list("...") for _ in range(3)]
        for bit, (x, y) in enumerate(spots):
            if mask >> bit & 1:
                rows[x][y] = "#"
        yield f"g{index:03d}", document(["".join(row) for row in rows])
        index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_open", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "game_is_a_lie", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n.....\n#..#.\n#..#.\n...#.\n.....\n",
    "005\n" + ".....\n#..#.\n#..#.\n...#.\n.....\n",
    "5\t.....\t#..#.\t#..#.\t...#.\t.....\n",
    "5\r\n.....\r\n#..#.\r\n#..#.\r\n...#.\r\n.....\r\n",
    "4\n....\n.#..\n....\n....\n",
    "....\n.#..\n....\n....\n",
])
suite.add_many("11_state", [
    document(["......"] * 6),
    document(["......", "..#...", "......", "......", "......", "......"]),
    document(["......", "......", "..#...", "......", "......", "......"]),
    document(["......", "......", "......", "..#...", "......", "......"]),
])
suite.add_many("12_numeric", [
    document(["." * 40] * 40),
    document(["." * 999] * 999),
    document(["".join("#" if i == j and i not in (0, 999) else "." for j in range(1000)) for i in range(1000)]),
    document(["".join("#" if (i * 7919 + j * 104729) % 13 == 0 and (i, j) not in ((0, 0), (999, 999)) else "." for j in range(1000)) for i in range(1000)]),
])
suite.add("13_long_run", "snake", document(SNAKE))
suite.add("13_long_run", "staircase", document(["".join("." if j >= i else "#" for j in range(1000)) for i in range(1000)]))
suite.add("14_extreme", "dense_pattern", document(
    ["".join("#" if (i * 31 + j * 17) % 11 == 0 and (i, j) not in ((0, 0), (999, 999)) else "." for j in range(1000)) for i in range(1000)]))
suite.add("14_extreme", "half_wall", document(
    ["." * 500 + "#" * 500] * 500 + ["#" * 500 + "." * 500] * 500))
suite.add("15_envelope", "eof", "5\n.....\n#..#.\n#..#.\n...#.\n.....", raw=True)
suite.add_many("15_envelope", [
    "5\n.....   \n#..#.  \n#..#. \n...#.  \n.....   \n",
    "5\n\t.....\n\t#..#.\n\t#..#.\n\t...#.\n\t.....\n",
    "4\r\n....\r\n.#..\r\n....\r\n....\r\n",
])
suite.add("17_memory", "checker_1000",
          document(["".join("." if (i + j) % 2 == 0 else "#" for j in range(1000)) for i in range(1000)]))
suite.add_many("20_heuristic_trap", [
    document(LIES[2]),
    document(["...", "#.#", "#.."]),
])
suite.skip("16_recursion", "The algorithm is iterative: rolling-row DP and an explicit-stack flood fill.")
suite.skip("18_precision", "Counts are exact integers reduced by one modulo; there is no rounding or floating point.")
suite.skip("19_collision", "No hashing is used; fixed-size arrays are indexed directly by cell coordinates.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
