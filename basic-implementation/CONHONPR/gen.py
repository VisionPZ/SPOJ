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

EMPTY = -1

SAMPLE = """3
3 3
1 2 3
2 2 2
1 1 1
3 3
1 2 3
3 -1 1
2 -1 2
3 3
1 2 3
-1 1 5
1 2 4
"""


def solve_grid(grid):
    rows = len(grid)
    cols = len(grid[0])
    flagged = set()
    for row in range(rows):
        line = grid[row]
        for col in range(cols):
            team = line[col]
            if team < 0 or team in flagged:
                continue
            if col + 1 < cols and line[col + 1] == team:
                flagged.add(team)
                continue
            if row + 1 < rows:
                below = grid[row + 1]
                if (below[col] == team
                        or (col > 0 and below[col - 1] == team)
                        or (col + 1 < cols and below[col + 1] == team)):
                    flagged.add(team)
    return len(flagged)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        rows = int(tokens[position])
        cols = int(tokens[position + 1])
        position += 2
        grid = []
        for _ in range(rows):
            grid.append([int(value) for value in tokens[position:position + cols]])
            position += cols
        answers.append(str(solve_grid(grid)))
    return "\n".join(answers) + "\n"


def naive(grid):
    rows = len(grid)
    cols = len(grid[0])
    flagged = set()
    for row in range(rows):
        for col in range(cols):
            team = grid[row][col]
            if team < 0:
                continue
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    nr = row + dr
                    nc = col + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == team:
                        flagged.add(team)
    return len(flagged)


for trial in range(300):
    generator = random.Random(9700 + trial)
    rows = generator.randint(1, 4)
    cols = generator.randint(1, 4)
    grid = [[generator.choice([EMPTY, 1, 2, 3]) for _ in range(cols)] for _ in range(rows)]
    assert solve_grid(grid) == naive(grid), grid


assert oracle(SAMPLE) == "2\n0\n1\n"


def document(grids):
    text = f"{len(grids)}\n"
    for grid in grids:
        text += f"{len(grid)} {len(grid[0])}\n"
        for row in grid:
            text += " ".join(str(value) for value in row) + "\n"
    return text


generator = random.Random(20261214)

MAX_INPUT = document([[[100] * 100 for _ in range(100)] for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([[[row % 100 + 1] * 100 for row in range(100)]
                       for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

EXTREME = document([[[1 + ((row * 100 + col) % 100) for col in range(100)]
                     for row in range(100)] for _ in range(100)])
EXTREME_EXPECTED = oracle(EXTREME)

SNAKE = [[EMPTY] * 100 for _ in range(100)]
for row in range(0, 100, 2):
    for col in range(100):
        SNAKE[row][col] = 1
for row in range(1, 100, 2):
    SNAKE[row][99 if (row // 2) % 2 == 0 else 0] = 1

suite = Suite("CONHONPR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[EMPTY]]]),
    document([[[5]]]),
    document([[[1, 1]]]),
    document([[[1, 2]]]),
    document([[[1, EMPTY], [EMPTY, 1]]]),
])
suite.add_many("03_boundary", [
    document([[[1] * 100 for _ in range(100)]]),
    document([[[EMPTY] * 100 for _ in range(100)]]),
    document([[[(row + col) % 2 + 1 for col in range(100)] for row in range(100)]]),
    document([[[1 + ((row // 10) * 10 + col // 10) for col in range(100)]
               for row in range(100)]]),
    document([[[1, 1, 2, 2, 3, 3, 4, 4, 5, 5] * 10]]),
])
suite.add_many("04_structured", [
    document([[[row + 1] * 100 for row in range(100)]]),
    document([[[100 - row] * 100 for row in range(100)]]),
    document([[[7] * 100 for _ in range(100)]]),
    document([[[1 + col % 2 for col in range(100)] for _ in range(100)]]),
])
suite.add_many("05_adversarial", [
    document([[[100] * 100 for _ in range(100)]]),
    document([[[1 + ((row * 37 + col * 11) % 100) for col in range(100)]
               for row in range(100)]]),
    document([[[1 if row == col else EMPTY for col in range(100)]
               for row in range(100)]]),
    document([[[1 + (row * 3) % 100 for _ in range(100)] for row in range(100)]]),
])


def random_grid(rng):
    rows = rng.choice([rng.randint(1, 4), rng.randint(1, 25), rng.randint(1, 100)])
    cols = rng.choice([rng.randint(1, 4), rng.randint(1, 25), rng.randint(1, 100)])
    palette = [EMPTY] * 3 + list(range(1, 101))
    return [[rng.choice(palette) for _ in range(cols)] for _ in range(rows)]


suite.random_cases(lambda rng, count: document(
    [random_grid(rng) for _ in range(rng.randint(1, 6))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    squares = [[[a, b], [c, d]]
               for a in (EMPTY, 1, 2) for b in (EMPTY, 1, 2)
               for c in (EMPTY, 1, 2) for d in (EMPTY, 1, 2)]
    for index in range(0, len(squares), 10):
        yield f"g{index:03d}", document(squares[index:index + 10])
    rows = [[[a, b, c]]
            for a in (EMPTY, 1, 2) for b in (EMPTY, 1, 2) for c in (EMPTY, 1, 2)]
    for index in range(0, len(rows), 10):
        yield f"r{index:03d}", document(rows[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_dense_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_universities", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  3 \n 1  2  3 \n",
    "1\r\n2 2\r\n1 1\r\n2 2\r\n",
    "1\n2\t2\n1\t2\n2\t1\n",
])
suite.add_many("11_state", [
    document([[[1, 2], [2, 1]], [[1, 2], [2, 1]]]),
    document([[[1, 2], [2, 1]], [[1, 2], [2, 2]]]),
])
suite.add_many("12_numeric", [
    document([[[100, 100], [100, 100]]]),
    document([[[100 if (row + col) % 2 else 1 for col in range(100)]
               for row in range(100)]]),
])
suite.add("13_long_run", "all_two", document([[[2] * 100 for _ in range(100)]]))
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", document([[[1, 1]]]).rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n2\t2\n3\t3\n4\t4\n")
suite.add("16_recursion", "snake_chain", document([SNAKE]))
suite.add("17_memory", "hundred_sparse_grids",
          document([[[EMPTY] * 100 for _ in range(100)] for _ in range(100)]))
suite.skip("18_precision",
           "the answer is a count of universities, with no rounding arithmetic")
suite.add("19_collision", "clustered_ids",
          document([[[1 + ((row // 2) * 10 + col // 2) for col in range(20)]
                     for row in range(20)]]))
suite.add_many("20_heuristic_trap", [
    document([[[1, EMPTY, 1], [EMPTY, 1, EMPTY], [1, EMPTY, 1]]]),
    document([[[1, EMPTY, 1]]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
