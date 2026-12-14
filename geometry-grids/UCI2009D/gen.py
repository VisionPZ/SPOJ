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

SAMPLE = "2\n3\nXXX\nX.X\nXXX\n3\nXXX\nXXX\nXXX\n"
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))


def octave_count(grid):
    n = len(grid)
    cells = [(r, c) for r in range(n) for c in range(n) if grid[r][c] == "X"]
    index = {cell: i for i, cell in enumerate(cells)}
    neighbours = []
    for (r, c) in cells:
        near = []
        for dr, dc in MOVES:
            other = index.get((r + dr, c + dc))
            if other is not None:
                near.append(other)
        neighbours.append(near)
    found = set()
    states = set()

    def search(current, mask, depth):
        if depth == 8:
            found.add(mask)
            return
        key = (current, mask)
        if key in states:
            return
        states.add(key)
        for nxt in neighbours[current]:
            if (mask >> nxt) & 1:
                continue
            search(nxt, mask | (1 << nxt), depth + 1)

    for start in range(len(cells)):
        search(start, 1 << start, 1)
    return len(found)


def brute(grid):
    n = len(grid)
    cells = [(r, c) for r in range(n) for c in range(n) if grid[r][c] == "X"]
    total = 0
    for subset in itertools.combinations(range(len(cells)), 8):
        points = [cells[i] for i in subset]
        adjacent = [
            [j for j in range(8)
             if abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]) == 1]
            for i in range(8)
        ]
        reachable = [[False] * 8 for _ in range(1 << 8)]
        for i in range(8):
            reachable[1 << i][i] = True
        for mask in range(1 << 8):
            for last in range(8):
                if not reachable[mask][last]:
                    continue
                for nxt in adjacent[last]:
                    if not (mask >> nxt) & 1:
                        reachable[mask | (1 << nxt)][nxt] = True
        if any(reachable[(1 << 8) - 1]):
            total += 1
    return total


verifier = random.Random(2718)
for _ in range(200):
    n = verifier.choice([2, 3, 4])
    density = verifier.random()
    grid = ["".join("X" if verifier.random() < density else "." for _ in range(n))
            for _ in range(n)]
    assert octave_count(grid) == brute(grid), grid


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        n = int(tokens[position])
        position += 1
        grid = tokens[position:position + n]
        position += n
        lines.append(str(octave_count(grid)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n5\n"


def document(grids):
    text = f"{len(grids)}\n"
    for grid in grids:
        text += f"{len(grid)}\n" + "".join(row + "\n" for row in grid)
    return text


def full(n):
    return ["X" * n for _ in range(n)]


def empty(n):
    return ["." * n for _ in range(n)]


def one_dot(n, row, column):
    grid = full(n)
    grid[row] = grid[row][:column] + "." + grid[row][column + 1:]
    return grid


def stripes(vertical):
    grid = []
    for r in range(8):
        row = []
        for c in range(8):
            on = (c % 2 == 0) if vertical else (r % 2 == 0)
            row.append("X" if on else ".")
        grid.append("".join(row))
    return grid


checkerboard = ["".join("X" if (r + c) % 2 == 0 else "." for c in range(8)) for r in range(8)]
diagonal = ["".join("X" if r == c else "." for c in range(8)) for r in range(8)]
ring = ["".join("X" if r in (0, 7) or c in (0, 7) else "." for c in range(8)) for r in range(8)]
corridor = [
    "XXXXXXXX",
    ".......X",
    "XXXXXXXX",
    "X.......",
    "XXXXXXXX",
    ".......X",
    "XXXXXXXX",
    "X.......",
]
assert octave_count(corridor) == 29

ring3 = ["XXX", "X.X", "XXX"]
full3 = ["XXX", "XXX", "XXX"]
trap_imbalance = ["X.X", "XXX", "XXX"]
minus_corner = [".XX", "XXX", "XXX"]
minus_center = ["XXX", "X.X", "XXX"]
assert octave_count(trap_imbalance) == 0
assert octave_count(minus_corner) == 1
assert octave_count(minus_center) == 1

full8 = full(8)
MAX_INPUT = document([full8] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([one_dot(8, r, c) for r in range(4) for c in range(5)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT) <= len(MAX_INPUT)
assert len(MAX_OUTPUT_EXPECTED) == len(MAX_INPUT_EXPECTED)
assert all(len(line) == 5 for line in MAX_OUTPUT_EXPECTED.splitlines())

suite = Suite("UCI2009D", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["X"]]),
    document([["."]]),
    document([["XX", "XX"]]),
    document([["X.", ".X"]]),
    document([["XX", "X."]]),
])
suite.add_many("03_boundary", [
    document([empty(8)]),
    document([["X" + "." * 7] + ["." * 8] * 7]),
    document([full(7)]),
    document([["X" * 8] + ["." * 8] * 7]),
])
suite.add_many("04_structured", [
    document([stripes(True)]),
    document([stripes(False)]),
    document([checkerboard]),
    document([diagonal]),
    document([ring]),
    document([corridor]),
    document([full3]),
])
suite.add_many("05_adversarial", [
    document([full8, full8]),
    document([full8, one_dot(8, 0, 0)]),
    document([full(7), full(7)]),
])


def random_grid(rng):
    n = rng.randint(1, 8)
    density = rng.random()
    return ["".join("X" if rng.random() < density else "." for _ in range(n))
            for _ in range(n)]


suite.random_cases(lambda rng, count: document([random_grid(rng) for _ in range(count)]),
                   seeds=32, per_seed=20)


def from_bits(bits, n):
    chars = "".join("X" if ch == "1" else "." for ch in bits)
    return [chars[r * n:(r + 1) * n] for r in range(n)]


def exhaustive_blocks():
    grids2 = [from_bits(format(bits, "04b"), 2) for bits in range(16)]
    for index in range(0, len(grids2), 8):
        yield f"n2_{index:03d}", document(grids2[index:index + 8])
    grids3 = [from_bits(format(bits, "09b"), 3) for bits in range(512)]
    for index in range(0, len(grids3), 16):
        yield f"n3_{index:03d}", document(grids3[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_full_maps", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_near_full_maps", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  2 \n 3\nXXX\nX.X\nXXX\n3\nXXX\nXXX\nXXX\n",
    SAMPLE.replace("\n", "\r\n"),
    "\n\n1\n\n3\nXXX\tX.X\tXXX\n\n",
    "01\n03\nXXX\nX.X\nXXX\n",
    "1\n3\nXXX \nX.X \nXXX \n",
])
suite.add_many("11_state", [
    document([ring3, ring3]),
    document([full3, ring3]),
    document([full3, full3, full3]),
])
suite.add_many("12_numeric", [
    document([one_dot(8, 0, 0)]),
    document([one_dot(8, 3, 3)]),
])
suite.add("13_long_run", "twenty_near_full_maps", document([one_dot(8, 0, 0)] * 20))
suite.add("14_extreme", "combined_maxima", document([full8] * 19 + [one_dot(8, 0, 0)]))
suite.add("15_envelope", "no_final_newline", "1\n3\nXXX\nX.X\nXXX", raw=True)
suite.add_many("15_envelope", [
    "1\t3\tXXX\tX.X\tXXX\n",
    "1\r\n3\r\nXXX\r\nX.X\r\nXXX\r\n",
    "1  \n3  \nXXX  \nX.X  \nXXX  \n",
])
suite.add("16_recursion", "full_map", document([full8]))
suite.add("17_memory", "five_full_maps", document([full8] * 5))
suite.add_many("20_heuristic_trap", [
    document([trap_imbalance]),
    document([minus_corner]),
    document([minus_center]),
])
suite.skip("18_precision", "every count is an exact integer of cells with no rounding at all")
suite.skip("19_collision", "the set is keyed by a bijective 64-bit cell mask, so no hash collision exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
