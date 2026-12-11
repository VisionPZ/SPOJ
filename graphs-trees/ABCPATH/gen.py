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

SAMPLE = "4 3\nABE\nCFG\nBDH\nABC\n0 0\n"


def best_length(grid):
    height = len(grid)
    width = len(grid[0])
    best = [[0] * width for _ in range(height)]
    positions = {}
    for i in range(height):
        for j in range(width):
            positions.setdefault(grid[i][j], []).append((i, j))
    for code in range(ord("Z"), ord("A") - 1, -1):
        letter = chr(code)
        for i, j in positions.get(letter, []):
            value = 1
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if di == 0 and dj == 0:
                        continue
                    ni = i + di
                    nj = j + dj
                    if 0 <= ni < height and 0 <= nj < width and grid[ni][nj] == chr(code + 1):
                        value = max(value, 1 + best[ni][nj])
            best[i][j] = value
    return max((best[i][j] for i, j in positions.get("A", [])), default=0)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    case = 0
    while position < len(tokens):
        height = int(tokens[position])
        width = int(tokens[position + 1])
        position += 2
        if height == 0 and width == 0:
            break
        grid = tokens[position:position + height]
        position += height
        case += 1
        lines.append(f"Case {case}: {best_length(grid)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 4\n"


def document(grids):
    text = ""
    for grid in grids:
        text += f"{len(grid)} {len(grid[0])}\n"
        text += "\n".join(grid) + "\n"
    return text + "0 0\n"


def random_grid(rng, height, width, alphabet):
    return ["".join(rng.choice(alphabet) for _ in range(width)) for _ in range(height)]


def snake(height, width):
    rows = []
    for i in range(height):
        row = []
        for j in range(width):
            index = i * width + (j if i % 2 == 0 else width - 1 - j)
            row.append(chr(ord("A") + index % 26))
        rows.append("".join(row))
    return rows


generator = random.Random(20261215)
MAX_GRIDS = [random_grid(generator, 50, 50, "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
             for _ in range(100)]
MAX_INPUT = document(MAX_GRIDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_GRIDS = [["ABCDEFGHIJKLMNOPQRSTUVWXYZ"] for _ in range(2000)]
MAX_OUTPUT = document(MAX_OUTPUT_GRIDS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ABCPATH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["A"]]),
    document([["B"]]),
    document([["AB"], ["BA"]]),
    document([["A", "B"]]),
])
suite.add_many("03_boundary", [
    document([["A" * 50]]),
    document([["A"] * 50]),
    document([["Z" * 50] * 50]),
    document([["A" * 50] * 50]),
])
suite.add_many("04_structured", [
    document([["ABCDEFGHIJKLMNOPQRSTUVWXYZ"]]),
    document([["ZYXWVUTSRQPONMLKJIHGFEDCBA"]]),
    document([["AB"] * 25] * 25 * 1),
    document([snake(50, 50)]),
])
suite.add_many("05_adversarial", [
    document([["A" + "B" * 49] * 50]),
    document([["A" + "Z" * 49]]),
    document([["AB" * 25]] * 50),
])
suite.random_cases(lambda rng, count: document(
    [random_grid(rng, rng.randint(1, min(50, count)), rng.randint(1, min(50, count)),
                 "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
     for _ in range(rng.randint(1, 3))]),
    seeds=32, per_seed=50)


def exhaustive_blocks():
    grids = []
    for first in "ABC":
        for second in "ABC":
            grids.append([first + second])
    for a in "AB":
        for b in "AB":
            grids.append([a + b, b + a])
    for index in range(0, len(grids), 10):
        yield f"g{index:03d}", document(grids[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_thousand_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  2 \n AB \n 0  0 \n",
    "1 2\r\nAB\r\n0 0\r\n",
    "1\t2\n\tAB\n0\t0\n",
])
suite.add_many("11_state", [
    document([["ABC"], ["ABC"]]),
    document([["ABC"], ["CBA"]]),
])
suite.add("12_numeric", "thin_grids", document([["A" * 50], ["A"] * 50, ["B" * 50]]))
suite.add("13_long_run", "full_snake", document([snake(50, 50)] * 5))
suite.add("14_extreme", "combined_maxima",
          document([snake(50, 50)] + [["A" * 50] * 50] * 9))
suite.add("15_envelope", "no_final_newline", "1 1\nA\n0 0", raw=True)
suite.add("16_recursion", "alphabet_chain", document([["ABCDEFGHIJKLMNOPQRSTUVWXYZ"] * 50]))
suite.add("17_memory", "max_grid", document([["A" * 50] * 49 + ["B" * 50]]))
suite.skip("18_precision", "letters are compared by character, with no arithmetic")
suite.skip("19_collision", "the dynamic table is indexed by grid position only")
suite.add("20_heuristic_trap", "first_neighbor_dead_end",
          document([["BZ", "AB", "ZC"]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
