#!/usr/bin/env python3
import itertools
import math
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

SAMPLE = """5
3 4
~~~~
~~~~
~~~~
3 3
#~~
##~
~~~
4 5
#~##~
#~~~#
~~~~#
####~
1 1
#
4 4
~~~~
##~~
~##~
##~~
"""

WALL = ord("#")
WATER = ord("~")


def component_sizes(grid, rows, cols):
    flat = bytearray("".join(grid), "ascii")
    sizes = []
    for start in range(rows * cols):
        if flat[start] != WALL:
            continue
        flat[start] = WATER
        stack = [start]
        size = 0
        while stack:
            cur = stack.pop()
            size += 1
            r = cur // cols
            c = cur - r * cols
            if r > 0:
                nxt = cur - cols
                if flat[nxt] == WALL:
                    flat[nxt] = WATER
                    stack.append(nxt)
            if r + 1 < rows:
                nxt = cur + cols
                if flat[nxt] == WALL:
                    flat[nxt] = WATER
                    stack.append(nxt)
            if c > 0:
                nxt = cur - 1
                if flat[nxt] == WALL:
                    flat[nxt] = WATER
                    stack.append(nxt)
            if c + 1 < cols:
                nxt = cur + 1
                if flat[nxt] == WALL:
                    flat[nxt] = WATER
                    stack.append(nxt)
        sizes.append(size)
    return sizes


def union_find_sizes(grid, rows, cols):
    parent = list(range(rows * cols))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                continue
            here = r * cols + c
            if r + 1 < rows and grid[r + 1][c] == "#":
                union(here, here + cols)
            if c + 1 < cols and grid[r][c + 1] == "#":
                union(here, here + 1)
    counts = {}
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "#":
                root = find(r * cols + c)
                counts[root] = counts.get(root, 0) + 1
    return sorted(counts.values())


for bits in itertools.product("#~", repeat=4):
    rows = ["".join(bits[0:2]), "".join(bits[2:4])]
    first = sorted(component_sizes(rows, 2, 2))
    second = union_find_sizes(rows, 2, 2)
    assert first == second, (rows, first, second)

assert component_sizes(["#~~", "##~", "~~~"], 3, 3) == [3]
assert component_sizes(["#~", "~#"], 2, 2) == [1, 1]
assert component_sizes(["##", "##"], 2, 2) == [4]


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        rows = int(tokens[position])
        cols = int(tokens[position + 1])
        position += 2
        grid = tokens[position:position + rows]
        position += rows
        numerator = sum(size * size for size in component_sizes(grid, rows, cols))
        denominator = rows * cols
        divisor = math.gcd(numerator, denominator)
        p = numerator // divisor
        q = denominator // divisor
        lines.append(str(p) if q == 1 else f"{p} / {q}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n1\n7 / 5\n1\n9 / 4\n"


def document(grids):
    text = f"{len(grids)}\n"
    for grid in grids:
        text += f"{len(grid)} {len(grid[0])}\n" + "\n".join(grid) + "\n"
    return text


def fill(rows, cols, ch):
    return [ch * cols for _ in range(rows)]


def checkerboard(rows, cols):
    return ["".join("#" if (r + c) % 2 == 0 else "~" for c in range(cols))
            for r in range(rows)]


def snake(rows, cols):
    grid = []
    for r in range(rows):
        if r % 2 == 0:
            grid.append("#" * cols)
        else:
            line = ["~"] * cols
            line[cols - 1 if ((r - 1) // 2) % 2 == 0 else 0] = "#"
            grid.append("".join(line))
    return grid


def corridor(rows, cols):
    grid = [["~"] * cols for _ in range(rows)]
    for r in range(0, rows, 2):
        grid[r] = ["#"] * cols
        if r + 1 < rows:
            grid[r + 1][cols - 1 if (r // 2) % 2 == 0 else 0] = "#"
    return ["".join(row) for row in grid]


def comb(rows, cols):
    grid = [["~"] * cols for _ in range(rows)]
    for r in range(0, rows, 2):
        grid[r] = ["#"] * cols
    for r in range(rows):
        grid[r][0] = "#"
    return ["".join(row) for row in grid]


def ladder(rows, cols):
    grid = [["~"] * cols for _ in range(rows)]
    for c in range(0, cols, 2):
        for r in range(rows):
            grid[r][c] = "#"
        if c + 1 < cols:
            grid[rows - 1 if (c // 2) % 2 == 0 else 0][c + 1] = "#"
    return ["".join(row) for row in grid]


def ring(rows, cols):
    return ["".join("#" if r in (0, rows - 1) or c in (0, cols - 1) else "~"
                    for c in range(cols)) for r in range(rows)]


def block(rows, cols, height, width):
    return ["#" * width + "~" * (cols - width) if r < height else "~" * cols
            for r in range(rows)]


def one_big(rows, cols, size):
    grid = []
    remaining = size
    for r in range(rows):
        take = min(cols, remaining)
        grid.append("#" * take + "~" * (cols - take))
        remaining -= take
    assert remaining == 0
    return grid


generator = random.Random(20261213)
MAX_GRIDS = [
    fill(1000, 1000, "#"),
    fill(1000, 1000, "~"),
    checkerboard(1000, 1000),
    snake(1000, 1000),
    ["".join("#" if generator.randrange(100) < 65 else "~" for _ in range(1000))
     for _ in range(1000)],
]
MAX_INPUT = document(MAX_GRIDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_GRIDS = [block(100, 1000, 99, 1000) for _ in range(10)]
MAX_OUTPUT_GRIDS = [grid[:-1] + ["#" * 999 + "~"] for grid in MAX_OUTPUT_GRIDS]
MAX_OUTPUT = document(MAX_OUTPUT_GRIDS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADASEA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["#"]]),
    document([["~"]]),
    document([["#~"]]),
    document([["#"], ["~"]]),
    document([["##", "##"]]),
    document([["#~", "~#"]]),
    document([["~~", "~~"]]),
])
suite.add_many("03_boundary", [
    document([fill(1000, 1000, "~")]),
    document([fill(1, 1000, "#")]),
    document([fill(1000, 1, "#")]),
    document([["##", "~~"]]),
])
suite.add_many("04_structured", [
    document([["#~#~#~#~"]]),
    document([["#"], ["~"], ["#"], ["~"]]),
    document([checkerboard(40, 40)]),
    document([ring(50, 50)]),
    document([corridor(30, 30)]),
    document([fill(7, 9, "#")]),
])
suite.add_many("05_adversarial", [
    document([comb(1000, 1000)]),
    document([["".join("#" if (r + c) % 3 == 0 else "~" for c in range(500))
               for r in range(500)]]),
    document([["#" * 500 if r % 2 == 0 else "~" * 500 for r in range(500)]]),
])

def random_block(rng, count):
    grids = []
    for _ in range(count):
        rows = rng.randint(1, 25)
        cols = rng.randint(1, 25)
        density = rng.choice([10, 30, 50, 70, 90])
        grids.append(["".join("#" if rng.randrange(100) < density else "~"
                              for _ in range(cols)) for _ in range(rows)])
    return document(grids)


suite.random_cases(random_block, seeds=32, per_seed=6)


def exhaustive_blocks():
    squares = ["".join(bits) for bits in itertools.product("#~", repeat=4)]
    for index in range(0, 16, 4):
        yield f"sq{index:02d}", document(
            [[squares[k][0:2], squares[k][2:4]] for k in range(index, index + 4)])
    triples = ["".join(bits) for bits in itertools.product("#~", repeat=3)]
    yield "row", document([[triple] for triple in triples])
    yield "col", document([[ch[0], ch[1], ch[2]] for ch in triples])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_full_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_long_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3   4 \n~~~~\n~~~~\n~~~~\n",
    "2\n\n2 2\n##\n##\n\n1 1\n#\n",
    "1\n2 2\n #~ \n ~~ \n",
])
suite.add_many("11_state", [
    document([["##", "~~"], ["##", "~~"]]),
    document([["##", "~~"], ["~~", "##"]]),
])
suite.add_many("12_numeric", [
    document([fill(1000, 1000, "#")]),
    document([fill(1000, 999, "#")]),
    document([block(1000, 1000, 500, 1000)]),
])
suite.add("13_long_run", "serpentine", document([snake(1000, 1000)]))
suite.add("14_extreme", "two_full_grids", document([corridor(1000, 1000),
                                                   checkerboard(999, 1000)]))
suite.add_many("15_envelope", [
    ("crlf", "1\r\n2 3\r\n#~~\r\n##~\r\n", ""),
    ("tabs", "1\n2\t3\n#~~\n##~\n", ""),
])
suite.add("15_envelope", "no_final_newline", "1\n2 2\n#~\n~#", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n2 2\n#~  \n~~  \n")
suite.add("16_recursion", "ladder_depth", document([ladder(1000, 1000)]))
suite.add("17_memory", "checkerboard_many", document([checkerboard(1000, 1000)]))
suite.add_many("18_precision", [
    document([one_big(999, 1000, 998983)]),
    document([one_big(1000, 1000, 999984)]),
    document([block(1000, 1000, 250, 1000)]),
    document([block(1000, 1000, 125, 1000)]),
])
suite.add_many("20_heuristic_trap", [
    document([["##", ".#"]]),
    document([["#~#", "~~~", "#~#"]]),
    document([ring(10, 10)]),
])
suite.skip("19_collision", "the solution uses no hashing or keyed containers at all")

largest_input = max(len(case["text"].encode("utf-8")) for case in suite.cases)
largest_output = max(len(case["expected"].encode("utf-8")) for case in suite.cases)
assert largest_input == len(MAX_INPUT.encode("ascii")), (largest_input, len(MAX_INPUT))
assert largest_output == len(MAX_OUTPUT_EXPECTED.encode("ascii")), (
    largest_output, len(MAX_OUTPUT_EXPECTED))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
