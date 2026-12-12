#!/usr/bin/env python3
import itertools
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

SAMPLE = (
    "4\n"
    "5 5\n"
    "0TTTT\nT#T#0\n#TT#T\nT00T0\nT0#T0\n"
    "1 1\n"
    "T\n"
    "3 3\n"
    "T#T\nTTT\nT#T\n"
    "1 1\n"
    "#\n"
)
SAMPLE_EXPECTED = "8\n1\n3\n0\n"

UNREACHABLE = -10 ** 9


def solve_grid(grid):
    width = len(grid[0])
    previous = [UNREACHABLE] * width
    previous[0] = 0
    best = 0
    for index, row in enumerate(grid):
        current = [UNREACHABLE] * width
        if index % 2 == 0:
            columns = range(width)
        else:
            columns = range(width - 1, -1, -1)
        for column in columns:
            if row[column] == "#":
                continue
            reached = previous[column]
            if index % 2 == 0:
                if column > 0 and current[column - 1] > reached:
                    reached = current[column - 1]
            else:
                if column + 1 < width and current[column + 1] > reached:
                    reached = current[column + 1]
            if reached == UNREACHABLE:
                continue
            current[column] = reached + (1 if row[column] == "T" else 0)
            if current[column] > best:
                best = current[column]
        previous = current
    return best


def brute(grid):
    height = len(grid)
    width = len(grid[0])
    memo = {}

    def walk(row, column, direction):
        if row >= height or column < 0 or column >= width or grid[row][column] == "#":
            return 0
        key = (row, column, direction)
        if key in memo:
            return memo[key]
        gain = 1 if grid[row][column] == "T" else 0
        best = 0
        next_column = column + direction
        if 0 <= next_column < width:
            best = max(best, walk(row, next_column, direction))
        if row + 1 < height:
            best = max(best, walk(row + 1, column, -direction))
        memo[key] = gain + best
        return memo[key]

    return walk(0, 0, 1)


for trial in range(400):
    check = random.Random(1300 + trial)
    check_height = check.randint(1, 4)
    check_width = check.randint(1, 4)
    check_grid = ["".join(check.choice("T0#") for _ in range(check_width))
                  for _ in range(check_height)]
    assert solve_grid(check_grid) == brute(check_grid), check_grid
for shape in ((1, 1), (1, 3), (2, 2), (3, 3)):
    for code in itertools.product("T0#", repeat=shape[0] * shape[1]):
        check_grid = ["".join(code[index * shape[1]:(index + 1) * shape[1]])
                      for index in range(shape[0])]
        assert solve_grid(check_grid) == brute(check_grid), check_grid


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        rows = int(tokens[position])
        columns = int(tokens[position + 1])
        position += 2
        grid = tokens[position:position + rows]
        position += rows
        assert all(len(row) == columns for row in grid), grid
        lines.append(str(solve_grid(grid)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    for grid in cases:
        text += f"{len(grid)} {len(grid[0])}\n"
        for row in grid:
            text += row + "\n"
    return text


def board(rows, columns, cells):
    return ["".join(cells(row, column) for column in range(columns))
            for row in range(rows)]


MAX_GENERATOR = random.Random(20261212)
MAX_CASES = [
    board(200, 200, lambda row, column: MAX_GENERATOR.choice("T0#"))
    for _ in range(10)
]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
FULL_TREES = [["T" * 200 for _ in range(200)] for _ in range(10)]
MAX_OUTPUT = document(FULL_TREES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "40000\n" * 10

suite = Suite("MAXWOODS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["T"]]),
    document([["0"]]),
    document([["#"]]),
    document([["TT"]]),
    document([["T#"]]),
    document([["##"]]),
    document([["T", "T"]]),
    document([["T", "#"]]),
    document([["#", "T"]]),
    document([["TT", "TT"]]),
    document([["T#", "#T"]]),
])
suite.add_many("03_boundary", [
    document([["T" * 200]]),
    document([["T"] * 200]),
    document([["#" * 200] * 200]),
    document([["0" * 200] * 200]),
    document([["T" * 200] * 200]),
    document([["#" + "T" * 199] + ["T" * 200] * 199]),
    document([["T" * 200] * 199 + ["#" * 200]]),
])
suite.add_many("04_structured", [
    document([board(10, 10, lambda row, column: "T" if (row + column) % 2 == 0 else "0")]),
    document([board(10, 10, lambda row, column: "T" if (row + column) % 2 == 0 else "#")]),
    document([board(8, 8, lambda row, column: "T" if row % 2 == 0 else "#")]),
    document([board(8, 8, lambda row, column: "T" if column % 3 else "#")]),
    document([board(12, 12, lambda row, column: "T" if column >= row else "0")]),
    document([board(12, 12, lambda row, column: "T" if row + column < 12 else "#")]),
    document([board(6, 6, lambda row, column: "T")]),
    document([board(6, 6, lambda row, column: "0")]),
    document([board(9, 9, lambda row, column: "T" if (row * 3 + column) % 5 else "#")]),
])
suite.add_many("05_adversarial", [
    document([["TTTT", "T###", "TTTT"]]),
    document([["T#T#T#T#", "#T#T#T#T", "T#T#T#T#", "#T#T#T#T"]]),
    document([board(10, 10, lambda row, column: "T" if (row + column) % 4 == 0 else "#")]),
    document([["TTTTTTTT", "T######T", "T#TTTT#T", "T#T##T#T", "T#T##T#T", "T#TTTT#T", "T######T", "TTTTTTTT"]]),
    document([["#" * 5, "#" * 5, "TTTTT", "T" * 5, "TTTTT"]]),
])

suite.random_cases(lambda rng, count: document([
    board(rng.randint(1, 12), rng.randint(1, 12),
          lambda row, column: ("#" if rng.random() < 0.2 else
                               "T" if rng.random() < 0.5 else "0"))
    for _ in range(count)
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [["".join(code)] for code in itertools.product("T0#", repeat=1)]
    cases += [["".join(code)] for code in itertools.product("T0#", repeat=2)]
    cases += [[first + second] for first, second in itertools.product("T0#", repeat=2)]
    cases += [["".join(code[:2]), "".join(code[2:])]
              for code in itertools.product("T0#", repeat=4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_random_boards", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_full_boards", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1\r\n3 3\r\nT#T\r\nTTT\r\nT#T\r\n",
    "1\n3\t3\nT#T\nTTT\nT#T\n",
    " 1 \n 3   3 \n T#T \n TTT \n T#T \n",
    "2\n\n2 2\nTT\nTT\n\n1 1\nT\n",
    "1\n2 2\nTT   \nTT   \n",
])
suite.add("15_envelope", "no_final_newline", "1\n2 2\nTT\nTT", raw=True)
suite.add("15_envelope", "tabs_everywhere", "1\n2\t2\nT#\n#T\n")
suite.add("15_envelope", "crlf_max", document([["T#T", "T#T"]]).replace("\n", "\r\n"), raw=True)
suite.add_many("11_state", [
    document([["TT", "TT"], ["TT", "TT"]]),
    document([["###", "###"], ["TTT", "TTT"]]),
    document([["TTT", "TTT"], ["###", "###"]]),
    document([["T#", "TT"], ["T#", "TT"], ["T#", "TT"]]),
])
suite.add_many("12_numeric", [
    document([["T" * 200 for _ in range(200)], ["T" * 199 + "#" for _ in range(200)]]),
    document([["T" * 200 for _ in range(199)], ["T" * 200 for _ in range(199)]]),
])
suite.add("13_long_run", "ten_striped_boards",
         document([board(200, 200, lambda row, column: "T" if row % 2 == 0 else "#")
                   for _ in range(10)]))
suite.add("14_extreme", "ten_near_full_boards",
         document([["T" * 200 for _ in range(200)] for _ in range(9)]
                  + [["0" + "T" * 199 for _ in range(200)]]))
suite.skip("16_recursion", "the row DP is iterative, so no recursion depth is involved")
suite.skip("17_memory", "two 200-int row buffers hold the whole state, far below any limit")
suite.skip("18_precision", "all counts are exact integers bounded by 40000, with no rounding")
suite.skip("19_collision", "no hashing or keyed container is used anywhere in the row DP")
suite.add_many("20_heuristic_trap", [
    document([["TTT", "#T#", "TTT"]]),
    document([["TTTTT", "T####", "TTTTT", "####T", "TTTTT"]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
